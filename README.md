# AI Blog Generator

AI Blog Generator turns a YouTube video into a publication-ready blog post. Paste in a YouTube link, and the app pulls the video's transcript, sends it to Google Gemini, and returns a structured, Markdown-formatted article with a title, headings, and a summary.

## Features

- Paste a YouTube URL and generate a full blog post from its transcript
- Automatic YouTube video title fetching via the oEmbed API
- Falls back across multiple transcript languages if English isn't available
- User accounts: signup, login, logout
- Blog listing page and individual blog detail pages
- Generated posts are saved to the database and tied to the user who created them

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Django |
| AI | Google Gemini API (`google-generativeai`) |
| Transcripts | `youtube-transcript-api` |
| Database | SQLite |
| Frontend | HTML, Tailwind CSS (CDN) |

## Project Structure

```
├── BACKEND/
│   └── ai_blog_app/
│       ├── ai_blog_app/           
│       │   ├── settings.py
│       │   ├── urls.py
│       │   └── wsgi.py
│       ├── blog_generator/        
│       │   ├── models.py          
│       │   ├── views.py           
│       │   ├── forms.py           
│       │   ├── urls.py
│       │   └── migrations/
│       ├── templates/             
│       ├── static/
│       └── manage.py
└── FRONTEND/                      
```

## How It Works

1. User submits a YouTube link to `/generate-blog/`
2. The backend extracts the video ID and fetches its transcript with `youtube-transcript-api`
3. The transcript is sent to Gemini (`gemini-2.5-flash`) with a prompt instructing it to produce a titled, headed, Markdown-formatted blog post
4. The video's title is fetched separately via YouTube's oEmbed endpoint
5. The generated post is saved as a `BlogPost` and returned to the frontend

## Getting Started

**Prerequisites:** Python 3.12+

1. Navigate to the backend:
```bash
   cd BACKEND/ai_blog_app
```
2. Create and activate a virtual environment:
```bash
   python -m venv .venv
   source .venv/bin/activate
```
3. Install dependencies:
```bash
   pip install django google-generativeai youtube-transcript-api requests
```
4. Set your Gemini API key as an environment variable rather than hardcoding it:
```bash
   export GEMINI_API_KEY="your-key-here"
```
5. Run migrations:
```bash
   python manage.py migrate
```
6. Start the server:
```bash
   python manage.py runserver
```
7. Open `http://127.0.0.1:8000/` in your browser.

## API

**POST** `/generate-blog/`

Request body:
```json
{
  "youtube_link": "https://www.youtube.com/watch?v=VIDEO_ID"
}
```

Response:
```json
{
  "blog": "Generated Markdown blog content",
  "id": 1
}
```

## Security Note

This project currently has API keys committed directly in source files. Move these to environment variables and add `.env` to `.gitignore` before deploying or sharing this repo further.

## License

No license specified yet.
