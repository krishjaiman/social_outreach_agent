# AI Social Outreach Agent

An AI-powered social media automation tool that scrapes relevant posts, drafts insightful comments using Gemini, and allows you to approve and auto-post them via a Streamlit dashboard.

## 🚀 Features for Resume Showcase
*   **Dynamic Targeting:** Input keywords directly from the UI to target different niches on-demand.
*   **AI Drafting:** Uses Google Gemini 1.5 Flash to ensure comments are relevant and non-promotional.
*   **Human-in-the-Loop:** A Streamlit dashboard for reviewing, editing, and approving AI drafts before they go live.
*   **Performance Metrics:** Built-in ROI tracking showing approval rates and estimated time saved.

## 🛠️ Free Deployment Guide (Render)

Since this project requires Playwright (which needs browser binaries), the easiest and most reliable free deployment method is using **Render's Free Docker Tier**. (Vercel is not recommended for Playwright/Streamlit apps as it is built for serverless functions).

### Steps to Deploy on Render

1.  **Push to GitHub:** Push this entire repository to a public or private GitHub repository.
2.  **Sign up for Render:** Go to [Render.com](https://render.com/) and link your GitHub account.
3.  **Create a New Web Service:**
    *   Click "New +" and select "Web Service".
    *   Connect the GitHub repository you just created.
4.  **Configure the Service:**
    *   **Name:** `social-outreach-agent` (or whatever you prefer)
    *   **Region:** Choose the closest region.
    *   **Branch:** `main`
    *   **Environment:** Select **Docker** (Render will automatically detect the `Dockerfile` provided in the repo).
    *   **Instance Type:** Free (or Hobby if you need more RAM).
5.  **Set Environment Variables:** 
    Under "Environment Variables", click "Add Environment Variable" and add:
    *   `GEMINI_API_KEY`: Your Google Gemini API Key.
6.  **Deploy:** Click "Create Web Service". 
    *   *Note: The first build might take 5-10 minutes because it has to install Playwright browser dependencies via Docker.*

### Handling Authentication in Cloud
Because the bot needs to log into your LinkedIn/Twitter, you must upload your auth state files (`linkedin_state.json`, `twitter_state.json`) to your GitHub repo *privately* or mount them as a secret file in Render. 
**Security Warning:** If your GitHub repo is public, **DO NOT** push your `_state.json` files. Add them to `.gitignore`. Instead, in Render, use the "Secret Files" feature to upload your local `linkedin_state.json` directly to the `/app/` directory in the container.

## 🏃‍♂️ Running Locally

1. Install dependencies: `pip install -r requirements.txt`
2. Install Playwright: `playwright install chromium`
3. Run the auth setup: `python auth_setup.py` (Follow prompts to log in and save session state)
4. Start the dashboard: `streamlit run dashboard/app.py`
