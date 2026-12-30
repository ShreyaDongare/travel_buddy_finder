# ✈️ Travel Buddy Finder

**Preference-based matching for solo travelers.** Users register, create a travel profile (destination, dates, budget, travel style, interests...) and are matched with compatible travel buddies using an 8-factor scoring algorithm. AI features (travel tips, budget guide, itinerary builder, profile bio, buddy-request intros) are powered by **LLaMA 3.3 via the free Groq API**.

## Tech stack

| Layer     | Technology                              |
|-----------|-----------------------------------------|
| Frontend  | HTML5, CSS3, vanilla JavaScript (Jinja2 templates) |
| Backend   | Python 3, Flask                         |
| Database  | MySQL 8 (13 tables, 3NF)                |
| AI        | Groq API - `llama-3.3-70b-versatile`    |
| Security  | SHA-256 password hashing, parameterised SQL, session auth |

## Project structure

```
travel-buddy-finder/
├── backend/
│   ├── app.py              # Flask routes (entry point)
│   ├── config.py           # Settings loaded from .env
│   ├── db.py               # MySQL connection + query helper
│   ├── matching.py         # 8-factor matching algorithm
│   ├── ai_service.py       # Groq API client
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── templates/          # base, index, login, register, profile_setup,
│   │                       # dashboard, view_profile, requests, buddies
│   └── static/
│       ├── css/style.css
│       └── js/main.js
├── database/
│   ├── schema.sql          # 13-table schema
│   └── sample_data.sql     # 8 demo travelers (password: password123)
├── docs/                   # put report / PPT / diagrams here
├── .env.example            # copy to .env and fill in
├── .gitignore
└── README.md
```

## Setup

### 1. Clone and create a virtual environment
```bash
git clone https://github.com/<your-username>/travel-buddy-finder.git
cd travel-buddy-finder
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r backend/requirements.txt
```

### 2. Create the database
```bash
mysql -u root -p < database/schema.sql
mysql -u root -p < database/sample_data.sql    # optional demo data
```

### 3. Configure environment variables
```bash
cp .env.example .env            # Windows: copy .env.example .env
```
Edit `.env` and set `DB_PASSWORD`, `SECRET_KEY` and `GROQ_API_KEY`
(free key: https://console.groq.com/ → API Keys).

### 4. Run
```bash
cd backend
python app.py
```
Open **http://127.0.0.1:5000**. Demo login: `alex@example.com` / `password123`.

With `FLASK_DEBUG=1` you can check your setup at `/api/test-db` and `/api/test-ai`.

## Matching algorithm (score 0-100)

| Factor              | Points | Rule                                   |
|---------------------|--------|----------------------------------------|
| Destination         | 30     | same city 30, same country 15          |
| Date overlap        | 0-20   | `min(end) - max(start)` days ≥ 0       |
| Budget              | 0-15   | mid-range difference ≤20% → 15, ≤40% → 8 |
| Shared interests    | 0-15   | set intersection × 3                   |
| Travel style        | 10     | exact match                            |
| Pace                | 5      | exact match                            |
| Accommodation       | 5      | exact match                            |
| Experience level    | 5      | exact match                            |

## Features
- Registration / login with session authentication
- Travel profile with 20+ preference fields and 24 interest tags
- Ranked top-12 matches with score badge and match reasons
- Buddy requests with AI-written intro messages; accept / decline
- AI assistant: travel tips, budget guide, safety tips, custom Q&A, itinerary builder, profile bio
- Reviews, notifications, saved profiles, block/report tables ready in the schema

## Security notes
- Secrets live only in `.env` (git-ignored). Never commit it.
- If an API key or DB password was ever pasted into chat, code or a public repo, **revoke and regenerate it**.
- Passwords are SHA-256 hashed (as documented in the project report). For production, switch to a salted hash such as `werkzeug.security.generate_password_hash`.

## Future scope
Real-time chat (Flask-SocketIO), mobile app, Google Maps integration, email notifications, profile photos, embedding-based matching, expense splitting, group trips.
