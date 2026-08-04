# AI Query Assistant

A full-stack AI-powered web app. Users type a question into a chat UI; a Flask
REST API backend forwards it to the Google Gemini API and returns a structured
JSON response. The frontend is plain HTML/CSS/JavaScript using the Fetch API,
with session-based chat history, error handling, and CORS support.

**Live Demo:** https://sanikapatil30.github.io/ai-query-assistant/
**Backend API:** https://ai-query-assistant-pds4.onrender.com/api/health

```
ai-query-assistant/
├── backend/
│   ├── app.py            # Flask REST API
│   ├── requirements.txt  # Python dependencies
│   └── .env.example      # Template for environment variables
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── .gitignore
└── README.md
```

---

## 1. Prerequisites

- Python 3.9+ installed (`python --version`)
- A free [OpenAI account](https://platform.openai.com/) with an API key
  - Note: OpenAI API usage costs money after the free trial credit runs out.
    A few hundred test queries with `gpt-4o-mini` will cost only cents, but
    you must add a payment method to get an API key that works.
- A [GitHub account](https://github.com)
- Git installed locally (`git --version`)

---

## 2. Run it locally

### Backend

```bash
cd ai-query-assistant/backend
python -m venv venv

# Activate the virtual environment
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows

pip install -r requirements.txt

# Set up your environment variables
cp .env.example .env
# Now open .env and paste in your real OPENAI_API_KEY

python app.py
```

You should see the Flask server start on `http://127.0.0.1:5000`.
Test it's alive: open `http://127.0.0.1:5000/api/health` in your browser —
you should see `{"status": "ok", ...}`.

### Frontend

The frontend is static files, no build step needed. Just open
`frontend/index.html` in your browser (double-click it, or use VS Code's
"Live Server" extension for auto-reload).

Make sure `API_BASE_URL` at the top of `script.js` points to your backend
(`http://127.0.0.1:5000` while testing locally).

Try typing a question in the chat box. If everything is wired correctly,
you'll get a real AI response.

---

## 3. Push it to GitHub

```bash
cd ai-query-assistant
git init
git add .
git commit -m "Initial commit: AI Query Assistant"

# Create a new empty repo on github.com first (no README/license), then:
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ai-query-assistant.git
git push -u origin main
```

**Double-check `.env` is NOT in the commit** — `git status` should never
show it (the `.gitignore` already excludes it). If you accidentally commit
a real API key, revoke it immediately on the OpenAI dashboard and generate
a new one.

---

## 4. Deploy it live (so the resume link actually works)

You need two deployments: the backend (Flask API) and the frontend (static
files). Both have solid free tiers.

### Backend → Render.com (free tier)

1. Go to [render.com](https://render.com) → sign up with GitHub.
2. **New +** → **Web Service** → connect your `ai-query-assistant` repo.
3. Settings:
   - **Root Directory:** `backend`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
4. Under **Environment**, add:
   - `OPENAI_API_KEY` = your real key
   - `FLASK_SECRET_KEY` = a random string
   - `FRONTEND_ORIGIN` = your frontend URL (you'll get this in the next step —
     you can update it after deploying the frontend)
   - `FLASK_DEBUG` = `false`
5. Click **Create Web Service**. Render will give you a URL like
   `https://ai-query-assistant.onrender.com`.
6. Visit `https://your-backend-url.onrender.com/api/health` to confirm it's live.

> Free-tier note: Render's free web services "sleep" after inactivity, so the
> first request after idling can take ~30–50 seconds to wake up. This is normal
> and fine for a portfolio project — you can mention it if asked.

### Frontend → GitHub Pages (free)

1. In `frontend/script.js`, change `API_BASE_URL` to your live Render backend
   URL from above.
2. Commit and push that change.
3. On GitHub: repo → **Settings** → **Pages** → **Source**: deploy from branch
   → branch `main`, folder `/frontend` (or move frontend files into a `docs/`
   folder if Pages doesn't let you pick `/frontend`) → **Save**.
4. GitHub gives you a URL like `https://your-username.github.io/ai-query-assistant/`.
5. Go back to Render, update the `FRONTEND_ORIGIN` environment variable to this
   exact URL, and redeploy the backend so CORS allows it.

Now you have a real, working, publicly accessible AI app — that's the link
you put on your resume and GitHub profile.

---

## 5. What to put on your resume / GitHub

- **Live demo:** `https://your-username.github.io/ai-query-assistant/`
- **Source code:** `https://github.com/YOUR_USERNAME/ai-query-assistant`
- Add a screenshot or short GIF of the chat UI to the top of this README —
  recruiters skim, they don't clone repos.

---

## 6. Common issues

| Problem | Likely cause |
|---|---|
| Frontend shows "Something went wrong" | Backend not running, or wrong `API_BASE_URL` |
| CORS error in browser console | `FRONTEND_ORIGIN` on backend doesn't match your actual frontend URL exactly |
| `401` from OpenAI | Bad/missing `OPENAI_API_KEY`, or no billing set up on OpenAI account |
| Render backend "sleeping" / slow first load | Normal on free tier — first request wakes it up |
| Session/history not persisting | Make sure `credentials: "include"` is in the fetch call and CORS `supports_credentials=True` is set (already done in this code) |
