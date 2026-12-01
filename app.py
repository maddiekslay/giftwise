import os

import streamlit as st

from giftcore import Retriever, find_gifts, load_catalog, shop_link

st.set_page_config(page_title="GiftWise – AI Gift Finder", page_icon="🎁", layout="centered")


# ---------- config: API key comes from Streamlit secrets (viewers never log in) ----------
def get_secret(name):
    try:
        return st.secrets.get(name) or os.getenv(name)
    except Exception:
        return os.getenv(name)


if get_secret("GEMINI_API_KEY"):
    PROVIDER, API_KEY = "gemini", get_secret("GEMINI_API_KEY")
elif get_secret("OPENAI_API_KEY"):
    PROVIDER, API_KEY = "openai", get_secret("OPENAI_API_KEY")
else:
    PROVIDER, API_KEY = None, None
MODEL = get_secret("MODEL")  # optional override


@st.cache_resource
def get_retriever():
    return Retriever(load_catalog())


retriever = get_retriever()
catalog = retriever.df.set_index("id")

EXAMPLES = [
    "My dad just retired. He loves fly fishing but already has all the gear. Budget about $75.",
    "Secret Santa for a coworker I barely know. She drinks a lot of coffee and has plants on her desk. $25 max.",
    "10-year anniversary for my wife. She loves pottery, cooking, and anything we can do together. Up to $250.",
    "My 12-year-old nephew is into robots and Minecraft. Around $60.",
]


def set_example(text):
    st.session_state.request = text
    st.session_state.run = True


# ---------- header ----------
st.title("🎁 GiftWise")
st.markdown(
    "**Describe the person like you'd describe them to a friend.** "
    "GiftWise understands the details, searches our curated gift catalog, and explains why each idea fits."
)

if "pending_request" in st.session_state:
    st.session_state.request = st.session_state.pop("pending_request")

st.text_area(
    "Who are you shopping for?",
    key="request",
    height=110,
    placeholder="e.g. My sister just moved to Denver, loves hiking and true-crime podcasts, hates clutter. Under $50.",
)
col1, col2 = st.columns([1, 3])
go = col1.button("Find gifts", type="primary", use_container_width=True)
col2.caption("Tip: mention interests, what they already have, the occasion, and a budget.")

with st.expander("Try an example"):
    for i, ex in enumerate(EXAMPLES):
        st.button(ex, key=f"ex{i}", on_click=set_example, args=(ex,), use_container_width=True)

run = go or st.session_state.pop("run", False)

# ---------- results ----------
if run and st.session_state.get("request", "").strip():
    with st.spinner("Understanding your request and searching the catalog..."):
        st.session_state.result = find_gifts(
            st.session_state.request.strip(), retriever, PROVIDER, API_KEY, MODEL
        )
        st.session_state.last_request = st.session_state.request.strip()
elif run:
    st.warning("Type a description first, or pick an example.")

res = st.session_state.get("result")
if res:
    p = res["profile"]
    if res["mode"] == "fallback":
        st.info("AI step unavailable right now, so these are basic keyword matches from the catalog.")
        with st.expander("Technical details"):
            st.code(res.get("error") or "unknown")

    # Step 1: show what the AI understood (transparency)
    with st.container(border=True):
        st.markdown("##### 🧠 What I understood")
        c1, c2, c3 = st.columns(3)
        c1.markdown(f"**For:** {p.get('recipient') or '—'}")
        c2.markdown(f"**Occasion:** {p.get('occasion') or '—'}")
        bmax = p.get("budget_max")
        c3.markdown(f"**Budget:** {'up to $' + format(bmax, '.0f') if bmax else 'not set'}")
        if p.get("interests"):
            st.markdown("**Interests:** " + ", ".join(p["interests"]))
        skip = list(dict.fromkeys(p.get("already_owns", []) + p.get("avoid", [])))  # no repeats
        if skip:
            st.markdown("**Avoiding:** " + ", ".join(skip))

    # Step 2: the recommendations
    st.markdown("### Top picks")
    if res.get("summary"):
        st.caption(res["summary"])
    for pick in res["picks"]:
        item = catalog.loc[pick["id"]]
        with st.container(border=True):
            top_l, top_r = st.columns([3, 1])
            top_l.markdown(f"#### {item['name']}")
            top_r.markdown(f"**${item['price_low']}–${item['price_high']}**")
            st.markdown(f"_{item['description']}_")
            st.markdown(f"**Why it fits:** {pick.get('why', '')}")
            if pick.get("personal_touch"):
                st.markdown(f"✨ **Make it personal:** {pick['personal_touch']}")
            st.link_button("Shop this idea", shop_link(item["name"]))

    if p.get("missing_info"):
        st.markdown(f"💬 **To sharpen results:** {p['missing_info']}")

    # Step 3: refine without retyping
    with st.form("refine", clear_on_submit=True):
        tweak = st.text_input("Refine these results", placeholder="e.g. cheaper, more sentimental, something we can do together")
        if st.form_submit_button("Update picks") and tweak.strip():
            # can't edit a widget's value after it's drawn, so stage it for the next run
            st.session_state.pending_request = f"{st.session_state.last_request}\nUpdate: {tweak.strip()}"
            st.session_state.run = True
            st.rerun()

    with st.expander(f"How this works: {len(res['candidates'])} catalog items were considered"):
        st.markdown(
            "1. **Understand** – AI turns your description into a gift profile (budget, interests, things to avoid).\n"
            "2. **Retrieve** – we search our curated catalog of "
            f"{len(catalog)} gift ideas and filter by budget and recipient.\n"
            "3. **Recommend** – AI chooses only from those catalog items and explains each pick. "
            "Anything not in the catalog is rejected, so it can't make up products."
        )
        st.dataframe(
            res["candidates"][["name", "price_low", "price_high", "gift_type"]].rename(
                columns={"price_low": "from $", "price_high": "to $", "gift_type": "type"}
            ),
            hide_index=True,
            use_container_width=True,
        )

st.divider()
st.caption("GiftWise pilot · Prices are typical ranges, not live store prices.")
