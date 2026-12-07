"""Core logic for the AI Gift Finder (no UI here, so it can be tested on its own).

Pipeline:
  1. UNDERSTAND  - the LLM turns a messy, free-text request into a structured gift profile.
  2. RETRIEVE    - we search our own gift catalog (gifts.csv) for candidates that fit
                   the budget, recipient, and interests (this is the RAG / grounding step).
  3. RECOMMEND   - the LLM may ONLY choose from those retrieved candidates, and writes a
                   personal "why this fits" for each. Any ID not in the candidate list is thrown out,
                   so the app cannot invent products.
If the AI call fails, a simple keyword fallback still returns results so a live demo never dies.
"""
import json
import os
import re
import time
import urllib.parse

import pandas as pd
import requests
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- catalog / retrieval

def load_catalog(path=os.path.join(HERE, "gifts.csv")):
    df = pd.read_csv(path)
    df["search_text"] = (
        df["name"] + ". " + df["description"] + " Tags: " + df["tags"]
        + ". For: " + df["recipients"] + ". Type: " + df["gift_type"]
    ).str.lower()
    return df


class Retriever:
    def __init__(self, df):
        self.df = df.reset_index(drop=True)
        self.vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        self.matrix = self.vec.fit_transform(self.df["search_text"])

    # Strong-match cutoff: an item must score at least MIN_SCORE and at least
    # REL_SCORE x the best item's score. Weak matches never reach the AI.
    MIN_SCORE = 0.09
    REL_SCORE = 0.25

    def search(self, profile, k=15):
        df = self.df.copy()
        interests = [i.lower() for i in profile.get("interests", [])]
        query = " ".join(
            [profile.get("search_query", "")] + interests * 2  # weight interests double
            + [profile.get("occasion", ""), profile.get("recipient", ""), profile.get("gift_style", "")]
        ).lower()
        sims = cosine_similarity(self.vec.transform([query]), self.matrix).ravel()
        df["score"] = sims
        cutoff = max(self.MIN_SCORE, self.REL_SCORE * sims.max())
        df["strong"] = df["score"] >= cutoff

        # Budget filter: the WHOLE price range must fit, so no pick can run over budget.
        # Gift cards / donations ("flexible") pass if their smallest amount fits.
        bmax = profile.get("budget_max")
        bmin = profile.get("budget_min")
        flexible = df["flexible"].eq("yes") if "flexible" in df else False
        if isinstance(bmax, (int, float)) and bmax > 0:
            df = df[(df["price_high"] <= bmax) | (flexible & (df["price_low"] <= bmax))]
        if isinstance(bmin, (int, float)) and bmin > 0:
            df = df[df["price_high"] >= bmin]

        # Recipient-type nudge (kid gifts for kids, etc.)
        rtype = (profile.get("recipient_type") or "").lower()
        if rtype:
            match = df["recipients"].str.contains(rtype, case=False) | df["recipients"].str.contains("any")
            df.loc[match, "score"] += 0.05
            if rtype == "kid":
                df = df[match]

        # Remove things they already own / want to avoid (but never their interests)
        keep = set(interests)
        for bad in profile.get("avoid", []) + profile.get("already_owns", []):
            if bad.lower().strip() in keep:
                continue
            bad = bad.lower().strip()
            if len(bad) > 2:
                df = df[~df["name"].str.lower().str.contains(re.escape(bad))]

        df = df.sort_values("score", ascending=False)
        strong = df[df["strong"]].head(k)
        if not strong.empty:
            return strong  # may be fewer than k: only strong matches go to the AI
        # Nothing relevant at all (very niche request): send the 5 closest, flagged as weak.
        return df[df["score"] > 0].head(5)


def shop_link(name):
    return "https://www.google.com/search?tbm=shop&q=" + urllib.parse.quote_plus(name)

# ---------------------------------------------------------------- LLM calls

_MODEL_CACHE = set()
_MODEL_ORDER = []


def gemini_models(api_key):
    """Ask Google which models this key can use, and return Flash models, best first."""
    if _MODEL_ORDER and _MODEL_CACHE:
        return [m for m in _MODEL_ORDER if m in _MODEL_CACHE]
    names = []
    try:
        r = requests.get("https://generativelanguage.googleapis.com/v1beta/models",
                         headers={"x-goog-api-key": api_key}, params={"pageSize": 200}, timeout=20)
        for m in r.json().get("models", []):
            n = m.get("name", "").removeprefix("models/")
            if ("flash" in n and "generateContent" in m.get("supportedGenerationMethods", [])
                    and not any(x in n for x in ("image", "tts", "audio", "live", "thinking", "exp"))):
                names.append(n)
    except Exception:
        pass

    def rank(n):  # prefer stable "-latest" aliases, fast "lite" first, then newer versions
        ver = re.findall(r"(\d+(?:\.\d+)?)", n)
        return ("latest" not in n, "lite" not in n, "preview" in n, -(float(ver[0]) if ver else 0), n)

    names = sorted(set(names), key=rank)[:5] or ["gemini-flash-lite-latest", "gemini-flash-latest"]
    _MODEL_ORDER[:] = names
    _MODEL_CACHE.update(names)
    return names


def call_llm(prompt, provider, api_key, model=None, temperature=0.4):
    """Returns parsed JSON from the model. Supports Gemini (free tier) and OpenAI."""
    if provider == "gemini":
        body = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": temperature, "responseMimeType": "application/json",
                                 "maxOutputTokens": 4096},
        }
        # Try the chosen model, then whatever Flash models Google currently offers.
        models = ([model] if model else []) + gemini_models(api_key)
        errors, text = [], None
        deadline = time.time() + 40  # never make the audience wait longer than this
        for attempt in range(2):  # second pass waits a moment, for "high demand" errors
            for m in models:
                left = deadline - time.time()
                if left < 3:
                    break
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"
                try:
                    r = requests.post(url, headers={"x-goog-api-key": api_key}, json=body,
                                      timeout=(5, min(18, left)))
                except requests.RequestException as e:  # slow/stuck model -> try the next one
                    errors.append(f"{m}: {type(e).__name__}")
                    continue
                if r.ok:
                    try:
                        parts = r.json()["candidates"][0]["content"]["parts"]
                        raw = "".join(p.get("text", "") for p in parts if not p.get("thought"))
                        return parse_json(raw)
                    except Exception as e:  # bad/cut-off JSON -> try the next model
                        errors.append(f"{m}: unreadable reply ({e})")
                        continue
                errors.append(f"{m}: HTTP {r.status_code} {r.text[:150]}")
                if r.status_code == 404:
                    _MODEL_CACHE.discard(m)
            if text is not None:
                break
            time.sleep(2)
        if text is None:
            raise RuntimeError(" | ".join(errors[-6:]))
    elif provider == "openai":
        model = model or "gpt-4o-mini"
        r = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={"model": model, "temperature": temperature,
                  "response_format": {"type": "json_object"},
                  "messages": [{"role": "user", "content": prompt}]},
            timeout=45,
        )
        r.raise_for_status()
        text = r.json()["choices"][0]["message"]["content"]
    else:
        raise ValueError("No AI provider configured")
    return parse_json(text)


def parse_json(text):
    """Pull the JSON object out of a model reply, tolerating code fences or extra words."""
    text = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start == -1 or end <= start:
            raise
        return json.loads(text[start:end + 1])


UNDERSTAND_PROMPT = """You are the intake step of a gift recommendation app.
Read the shopper's request and extract a gift profile. Infer sensibly, but do not invent facts.
If the request has "Update:" lines, they are follow-up changes and override earlier details.

Shopper request:
\"\"\"{request}\"\"\"

Return ONLY JSON with these keys:
- "recipient": short description, e.g. "dad, just retired"
- "recipient_type": one of "kid","teen","adult","senior","partner","parent","coworker","friend"
- "occasion": e.g. "retirement", "birthday", "" if unknown
- "interests": list of 2-6 short lowercase interest keywords (include related hobbies, e.g. fly fishing -> "fishing","outdoors")
- "already_owns": specific items the shopper says the person already has (short nouns, e.g. "gear"), [] if none.
  Liking or using something is an INTEREST, not something they own (e.g. "drinks coffee" -> interest "coffee").
- "avoid": only things the shopper explicitly says to avoid or the person dislikes, [] if none. Never put interests here.
- "budget_min": number or null
- "budget_max": number or null (if a single budget like "$75" is given, use it as budget_max)
- "gift_style": one of "practical","experience","sentimental","fun","luxury","consumable","" if unclear
- "search_query": one sentence describing the ideal gift, used to search a catalog
- "missing_info": one short follow-up question that would most improve results, or "" if none
"""

RECOMMEND_PROMPT = """You are a thoughtful personal gift advisor.
Shopper request: \"\"\"{request}\"\"\"
Gift profile: {profile}

You may ONLY recommend items from this candidate list (from our gift catalog). Never invent items.
{candidates}

Pick the best 3 (only fewer if fewer than 3 candidates fit the budget). Rules:
- Respect the budget. Skip anything that duplicates what they already own or should avoid.
- Prefer variety (e.g. not three items of the same kind).
- The "why" must reference specific details from the shopper's request, in 1-2 warm, plain sentences.

Return ONLY JSON:
{{"picks": [{{"id": "G001", "why": "...", "personal_touch": "a short idea to make it more personal"}}],
  "summary": "one sentence summarizing the overall approach"}}
"""


def understand(request, provider, api_key, model=None):
    p = call_llm(UNDERSTAND_PROMPT.format(request=request), provider, api_key, model, temperature=0.2)
    for key in ("interests", "already_owns", "avoid"):
        if not isinstance(p.get(key), list):
            p[key] = []
    for key in ("budget_min", "budget_max"):
        try:
            p[key] = float(p[key]) if p.get(key) not in (None, "") else None
        except (TypeError, ValueError):
            p[key] = None
    return p


def recommend(request, profile, candidates, provider, api_key, model=None):
    lines = "\n".join(
        f'- {r.id} | {r.name} | {r.description} | ${r.price_low}-${r.price_high} | tags: {r.tags}'
        for r in candidates.itertuples()
    )
    shown_profile = {k: v for k, v in profile.items() if k != "missing_info"}
    out = call_llm(
        RECOMMEND_PROMPT.format(request=request, profile=json.dumps(shown_profile), candidates=lines),
        provider, api_key, model,
    )
    valid_ids = set(candidates["id"])
    picks = [p for p in out.get("picks", []) if p.get("id") in valid_ids]  # anti-hallucination guard
    return picks[:3], out.get("summary", "")

# ---------------------------------------------------------------- fallback (no AI)

STOP = set("a an the for my his her their is just and or but with who to of in on at loves likes he she they has have all gear budget around about under".split())

def fallback_profile(request):
    budget = re.findall(r"\$\s?(\d+)", request)
    words = [w for w in re.findall(r"[a-z]+", request.lower()) if w not in STOP and len(w) > 2]
    return {"recipient": "", "recipient_type": "", "occasion": "", "interests": words[:6],
            "already_owns": [], "avoid": [], "budget_min": None,
            "budget_max": float(budget[-1]) if budget else None, "gift_style": "",
            "search_query": request, "missing_info": ""}


def find_gifts(request, retriever, provider=None, api_key=None, model=None):
    """Full pipeline. Returns dict with profile, candidates, picks, summary, mode, error."""
    result = {"mode": "ai", "error": None}
    try:
        if not api_key:
            raise RuntimeError("No API key set")
        profile = understand(request, provider, api_key, model)
        candidates = retriever.search(profile)
        if candidates.empty:  # budget too tight etc. -> relax filters
            relaxed = dict(profile, budget_min=None, recipient_type="")
            candidates = retriever.search(relaxed)
        picks, summary = recommend(request, profile, candidates, provider, api_key, model)
        if not picks:
            raise RuntimeError("Model returned no valid catalog picks")
    except Exception as e:  # keep the demo alive
        msg = str(e)
        if api_key:
            msg = msg.replace(api_key, "[key hidden]")  # never show the key on screen
        result.update(mode="fallback", error=msg[:600])
        profile = fallback_profile(request)
        candidates = retriever.search(profile)
        picks = [{"id": i, "why": "Matched on keywords from your request.", "personal_touch": ""}
                 for i in candidates["id"].head(3)]
        summary = "Basic keyword matching (AI step unavailable)."
    result.update(profile=profile, candidates=candidates, picks=picks, summary=summary)
    return result
