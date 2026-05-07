# Microscope Specimen Size Calculator - Render Ready

## Deploy to Render.com (Free Tier)

### Step 1: Push this folder to GitHub

Make sure these files are at the ROOT of your repo (not inside any subfolder):
```
app.py
requirements.txt
runtime.txt
Procfile
static/
templates/
```

Commands:
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git push -u origin main
```

### Step 2: Create Web Service on Render

1. Go to https://dashboard.render.com
2. Click **New +** → **Web Service**
3. Connect your GitHub repo
4. Fill in these EXACT values:

| Setting | Value |
|---------|-------|
| Name | microscope-calculator |
| Region | Oregon (US West) |
| Branch | main |
| Runtime | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn app:app` |
| Plan | Free |

5. Click **Create Web Service**

Render will auto-detect Python 3.11 from `runtime.txt` and skip Poetry.

### Expected Build Logs

```
==> Running build command 'pip install -r requirements.txt'...
Collecting Flask
  Downloading Flask-3.x.x-py3-none-any.whl
Collecting gunicorn
  Downloading gunicorn-21.x.x-py3-none-any.whl
...
==> Running 'gunicorn app:app'
[2024-...] [INFO] Starting gunicorn 21.x.x
[2024-...] [INFO] Listening at: http://0.0.0.0:10000
```

Your app will be live at `https://microscope-calculator-xxx.onrender.com`

### Important Notes

- **Free tier sleeps after 15 min idle** — first request after idle takes ~30 sec to wake up
- **SQLite persists** on Render free tier (unlike Vercel)
- **Image uploads persist** too
- If build fails, check that `runtime.txt` contains exactly: `python-3.11.6`
