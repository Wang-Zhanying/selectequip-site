# SelectEquip Electrical — Deploy to Netlify (free subdomain)

This folder is a ready static site (no build step). Get a free `*.netlify.app`
subdomain in ~2 minutes.

## Option A — Drag & drop (easiest, no install)
1. Go to https://app.netlify.com/drop
2. Log in with a **free** Netlify account (GitHub / Google / email).
3. Drag this whole `selectequip` folder into the drop zone.
4. Done — Netlify gives you a random subdomain like
   `selectequip-xxxx.netlify.app` instantly.
5. (Optional) Site settings → **Domain management** → rename the subdomain
   to something like `selectequip.netlify.app`.

## Option B — Connect a Git repo
1. Push this folder to a GitHub/GitLab repo.
2. In Netlify: **Add new site → Import from Git**.
3. Build command: leave empty. Publish directory: `.` (root).
4. Deploy → free subdomain generated automatically.

## Option C — Netlify CLI (if you have a token)
```bash
npm i -g netlify-cli
netlify login
netlify deploy --prod --dir=.
```

## Files
- `index.html` — the single-page site
- `assets/logo.svg` — brand logo (navy #13294b + orange #f0883e)
- `netlify.toml` — tells Netlify to serve this folder as-is

Brand: SelectEquip Electrical — procurement team of senior electrical engineers (10+ yrs).
WhatsApp: +86 150 0026 6287
# selectequip-site
