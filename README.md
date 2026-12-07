# GiftWise – AI Gift Finder (pilot)

Describe a person in plain words → GiftWise understands the details, searches a curated gift catalog, and explains why each gift fits.

## What's in this folder

| File | What it does |
|---|---|
| `app.py` | The web app (Streamlit) |
| `giftcore.py` | The AI logic: understand → search catalog → recommend |
| `gifts.csv` | The knowledge base: 446 gift ideas with tags, recipients, price ranges |
| `build_catalog.py` | Edit gift ideas here, then run `python build_catalog.py` to rebuild `gifts.csv` |
| `requirements.txt` | Packages Streamlit Cloud installs |

## Get it online (about 20 minutes, all free)

**1. Get a free Gemini API key**
- Go to Google AI Studio (aistudio.google.com) → sign in → **Get API key** → **Create API key**. Copy it.
- (Have an OpenAI key instead? That works too. See step 4.)

**2. Put the code on GitHub**
- Create a free GitHub account → **New repository** → name it `giftwise` → **Public** → Create.
- Click **uploading an existing file** and drag in everything from this folder (including the `.streamlit` folder) → **Commit**.
- Never upload your API key to GitHub.

**3. Deploy on Streamlit Community Cloud**
- Go to share.streamlit.io → sign in with GitHub → **Create app** → pick the `giftwise` repo, branch `main`, file `app.py`.
- Under **Advanced settings → Secrets**, paste:
  ```
  GEMINI_API_KEY = "paste-your-key-here"
  ```
  (or `OPENAI_API_KEY = "..."` for OpenAI)
- Click **Deploy**. You'll get a link like `https://giftwise.streamlit.app`.

**4. Make sure the link works without a login**
- In the app's settings → **Sharing**, set it to **Public / anyone with the link**.
- Open the link in an **incognito window**. It must load and return gifts.

**Important:** free Streamlit apps go to sleep after a few days without visits. Open the link the morning of class (and again right before) so it's awake.

## How it works (for your slides / Q&A)

1. **Understand.** The AI turns a messy description into a profile: who, occasion, interests, budget, what they already own.
2. **Retrieve (RAG).** The app searches its own catalog, keeps only strong matches, and removes anything whose price range goes over the budget. This is the grounding step.
3. **Recommend.** The AI may only pick from those catalog items and writes a personal reason for each. If it names anything not in the catalog, the code throws it out, so it can't invent products.
4. **Safety net.** If the AI service is down, the app still shows keyword matches so the demo doesn't crash.

**Why GenAI and not filters?** Filters can't read "loves fly fishing **but already has all the gear**." GiftWise understands the "but" and skips more gear in favor of things like a fly-tying kit or a river map print. It also explains *why*, which a filter list can't do.
