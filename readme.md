# HKUST Photobooth

An interactive photobooth built for HKUST that combines:

- A Flask web app for the on‑screen UI (camera preview, filters, gallery, QR/email share)
- An RDK‑based capture pipeline (external camera controlled via GPIO buttons and LEDs)
- OpenCV filters (black & white, vintage) and simple face analysis
- Physical buttons and LEDs using `Hobot.GPIO`

## Features

- Live camera preview in the browser (for posing; real capture is done by the RDK script)
- Physical **capture** button:
  - Triggers the external camera via `capture_photos.py`
  - Runs face analysis (`analyze_photo.py`)
  - Lights a capture LED while processing
- Physical **filter** button:
  - Short press (0–5 s): apply **black & white** filter (`bw_filter.py`)
  - Long press (5–10 s): apply **vintage** filter (`vintage_filter.py`)
  - LEDs indicate which filter ran
- Web flow:
  - Welcome → camera preview → buffer/game → preview → filters → compare
  - Final page shows original, filtered, and style‑transfer images
  - Gallery groups photos by detected number of people (e.g. `1 People`, `2 People`)
  - QR / download page and optional email share with attachments

## Project structure (key files)

- `app.py` – Flask app and page flow (routes, templates, email share)
- `capture_photos.py` – talks to the RDK camera and saves original images to `photos/`
- `bw_filter.py` – converts the latest image to grayscale and saves to `photos_bw/`
- `vintage_filter.py` – applies a sepia‑style matrix and saves to `photos_vintage/`
- `analyze_photo.py` – runs face detection/analysis and writes JSON metadata
- `style_filter.py` (optional) – style‑transfer script; output goes to `photos_style/`
- `main_buttons.py` (or similar) – GPIO loop:
  - Listens for capture/filter button presses
  - Controls LEDs
  - Calls the filter and analysis scripts
- `templates/` – HTML templates:
  - `welcome.html`, `camera_live.html`, `buffer.html`, `preview.html`,
    `filters.html`, `compare.html`, `finalize.html`, `qr.html`, `gallery.html`,
    `email_share.html`
- `static/` – logos, icons, CSS, and UI images
- `photos/`, `photos_bw/`, `photos_vintage/`, `photos_style/` – image outputs
- `session_photos.json`, `style_latest.json` – small JSON files used by the web app

## Requirements

- Python 3.x
- Flask
- OpenCV (`opencv-python`)
- NumPy
- Hobot GPIO library (`Hobot.GPIO`) for the RDK board
- An SMTP account to send photobooth emails (configured in `email_helper.py`)

Example installation (simplify as needed):

