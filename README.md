# Sub2Voice

A Flask web app that extracts English subtitles from YouTube videos and translates them into Arabic using the Gemini AI API.

> ⚠️ **v1.0 — First release.** More features coming soon.

---

## Features

- 🎬 **Subtitle Extraction** — Fetches manual or auto-generated English subtitles from any YouTube video via `yt-dlp`
- 🌍 **Arabic Translation** — Translates subtitles to Arabic using Google Gemini AI, with smart chunking to handle long videos
- 🖥️ **Web Interface** — Clean multi-page Flask UI to paste a video URL, view subtitles, and read the Arabic translation side by side
- ⏱️ **Timestamp Parsing** — Parses SRT files and preserves timing data (start/end) for each subtitle segment

---

## Project Structure

```
Sub2Voice/
├── main.py                  # Flask app — routes and views
├── Sub2Voice/               # Core logic package
│   ├── Subtitle.py          # Downloads & extracts subtitles with yt-dlp
│   ├── Translate.py         # Translates subtitles to Arabic via Gemini
│   ├── SRT_file.py          # Parses .srt subtitle files
│   ├── SRT_timestamp.py     # Parses SRT timestamp format
│   └── format_time.py       # Jinja2 filter for time formatting
├── templates/               # HTML templates
│   ├── base.html
│   ├── homepage.html
│   ├── get_started.html
│   ├── show_sub.html        # Displays English subtitles
│   └── show_sub_ar.html     # Displays Arabic translation
├── static/                  # CSS and static assets
├── temp_subtitles/          # Temporary .srt files (auto-generated, gitignored)
└── .env                     # Environment variables (see setup below)
```

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/your-username/Sub2Voice.git
cd Sub2Voice
```

### 2. Create a virtual environment

```bash
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # macOS/Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
FLASK_SECRET_KEY=your_secret_key_here
GOOGLE_API_KEY=your_gemini_api_key_here
```

- Get a Gemini API key from [Google AI Studio](https://aistudio.google.com/)
- Use any random string as your Flask secret key

---

## Usage

```bash
python main.py
```

Then open your browser at `http://localhost:5001`.

1. **Home page** — Landing page introducing the app
2. **Get Started** — Paste a YouTube video URL
3. **Subtitles view** — Browse the extracted English subtitles with timestamps
4. **Arabic translation** — Click to translate and view the Arabic version

---

## How It Works

```
YouTube URL
    │
    ▼
yt-dlp downloads the .srt subtitle file
    │
    ▼
SRT parser extracts segments (sequence, start, end, text)
    │
    ▼
Gemini AI translates chunks of subtitle text to Arabic
    │
    ▼
Flask renders the result in the browser
```

---

## Tech Stack

| Layer       | Technology                  |
|-------------|-----------------------------|
| Backend     | Python, Flask               |
| Subtitles   | yt-dlp                      |
| Translation | Google Gemini AI (`google-generativeai`) |
| Frontend    | Jinja2 templates, CSS       |
| Config      | python-dotenv               |

---

## License

This project is open source. Feel free to use and modify it.