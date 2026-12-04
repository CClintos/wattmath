# WattMath — Portable Power Station Calculator Site + Automated YouTube Video Pipeline

## What's Inside
- `site/` — 100% static HTML/CSS/JS interactive calculator web app (ready for free **Cloudflare Pages** deploy, zero build step):
  1. **Multi-Appliance Runtime Calculator** (with AC ~85% vs DC ~92% efficiency & idle inverter overhead)
  2. **Solar Recharge Time & MPPT Clipping Calculator**
  3. **Starlink + 12V Fridge Off-Grid Sizer**
  4. **CPAP Overnight Battery Sizer**
  5. **Official Specs & Editable Cost-per-Wh Matrix**
- `site/data/stations.json` — Single source of truth for verified manufacturer specs, editable AU/US street prices, and affiliate URLs.
- `video_pipeline/` — Python + Matplotlib + Pillow + FFmpeg automated video factory that turns any JSON scenario into a **1080p MP4**, **720p thumbnail**, and **ready-to-paste YouTube title/description**.

## One-Off Human Launch Checklist (~2 Hours)
1. **Deploy `site/` to Cloudflare Pages (A$0/mo):**
   - Register a `.com` domain on Cloudflare Registrar (~A$16/yr).
   - Drag-and-drop `site/` (or connect GitHub) to Cloudflare Pages, attach your domain, and add GA4 tracking (starts the 4-month Mediavine Journey clock).
   - Replace `YOURDOMAIN.com` in `site/robots.txt`, `site/sitemap.xml`, and `video_pipeline/scenarios/*.json`.
2. **Add Affiliate Links (in `site/data/stations.json`):**
   - Apply to **Commission Factory (AU)** (EcoFlow 8%, Anker SOLIX, Bluetti) and **Impact / CJ** (Jackery, Bluetti, EcoFlow US), plus **Amazon Associates AU & US** (complete W-8BEN with Australian TFN for 0% US withholding + Wise USD account).
   - Paste your affiliate URLs into `affiliate_au` and `affiliate_us` in `site/data/stations.json` and redeploy.
3. **Generate Videos Autonomously:**
   ```powershell
   cd video_pipeline
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   python generate_video.py scenarios/01_1000wh_showdown.json --tts edge
   ```
   *For commercial YouTube monetisation, use `--tts elevenlabs` with your `ELEVENLABS_API_KEY` env var (ElevenLabs Starter US$6/mo includes commercial rights) or swap in Apache-2.0 Kokoro-82M locally.*
