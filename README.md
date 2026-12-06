# Quillora — Digital Notes Management System

**Quillora** is a clean, responsive Django web application for organizing study notes as digital subject books filled with structured Questions & Answers and code snippets.

---

## Key Features

- **Subject Library (`/`)**
  - View all subject books in a responsive card grid (3-column desktop, 1-column mobile).
  - Real-time library summary showing **Total Subject Books** and **Total Saved Q&As**.
  - Dynamic search across subject names, subtitles, and descriptions.
  - Full Subject CRUD (Create, Read, Update, Delete) with CSRF-protected forms and flash notifications.

- **Digital Book Q&A Reader (`/subjects/<id>/`)**
  - **Two-Page Book Spread** on desktop (Chapter Questions index on the left page, Answer & Code Example view on the right page) and a stacked reader layout on mobile.
  - Filter questions within the active subject by title, category, or answer content.
  - Select any question to inspect its category badge, formatted answer, and syntax-ready code example block.
  - Full Question CRUD (Add, Update, Delete) with automatic selection handling.

- **Editorial 60 / 30 / 10 Color System**
  - **Clotted Cream (60%)**: `#FBF7EE` / `#F5EFE2` warm parchment surfaces
  - **Spruce Velvet (30%)**: `#1F4E3D` deep forest green branding and active states
  - **Heirloom Tomato (10%)**: `#EE4129` / `#FDECE8` primary CTAs, category pills, and badges
  - Includes a built-in Light / Dark theme toggle.

---

## Tech Stack

- **Backend**: Python, Django 5.2 (Function-Based Views, Django ORM, Django Messages)
- **Database**: SQLite (`db.sqlite3`, ignored in Git via `.gitignore`)
- **Frontend**: Django Templates (HTML5), Vanilla CSS3 (`static/css/body.css`), Vanilla JavaScript
- **Typography**: `Lora` (Serif Headings), `Inter` (UI Sans), `JetBrains Mono` (Code Blocks)

---

## Project Structure

```text
Notes management system/
├── mainfold/
│   ├── settings.py           # Project settings, templates & static configuration
│   └── urls.py               # Root URL routing (includes notes.urls at '/')
├── notes/
│   ├── admin.py              # Admin registration for Subject & Question
│   ├── models.py             # Subject and Question database models
│   ├── tests.py              # Unit tests for Subject & Question CRUD views
│   ├── urls.py               # App URL patterns for Subjects and Q&As
│   └── views.py              # Function-Based Views for CRUD & search
├── static/
│   └── css/
│       └── body.css          # Complete Clotted Cream / Spruce Velvet / Tomato theme
├── templates/
│   ├── base.html             # Shared layout, messages, theme toggle, footer
│   ├── subjects_library.html # Subject Library dashboard & modals
│   └── subject_reader.html   # Two-page Q&A reader & modals
├── .gitattributes            # GitHub Linguist & line-ending configuration
├── .gitignore                # Excludes SQLite DBs, venv, pycache, media, OS files
├── learning.txt              # Personal Django architecture & syntax study guide
├── manage.py
├── README.md
└── requirements.txt          # Python dependencies
```

---

## Database Models

### `Subject`
| Field | Type | Notes |
| --- | --- | --- |
| `name` | `CharField(max_length=100)` | Unique, required |
| `subtitle` | `CharField(max_length=150)` | Optional |
| `description` | `TextField` | Optional |
| `icon` | `CharField(max_length=100)` | Optional |

### `Question`
| Field | Type | Notes |
| --- | --- | --- |
| `subject` | `ForeignKey(Subject)` | `CASCADE`, `related_name='questions'` |
| `category` | `CharField(max_length=100)` | Required |
| `question` | `CharField(max_length=255)` | Required |
| `answer` | `TextField` | Required |
| `code_example` | `TextField` | Optional |
| `code_language` | `CharField(max_length=50)` | Optional |

---

## URL Routes

| URL | View | Description |
| --- | --- | --- |
| `/` | `subjects_library` | Home page — list & search all subject books |
| `/subjects/add/` | `add_subject` | Create a new subject (`POST`) |
| `/subjects/<id>/` | `subject_reader` | Open a subject book & view Q&As |
| `/subjects/<id>/update/` | `update_subject` | Update a subject (`POST`) |
| `/subjects/<id>/delete/` | `delete_subject` | Delete a subject (`POST`) |
| `/subjects/<id>/questions/add/` | `add_question` | Add a Q&A note (`POST`) |
| `/subjects/<id>/questions/<qid>/update/` | `update_question` | Update a Q&A note (`POST`) |
| `/subjects/<id>/questions/<qid>/delete/` | `delete_question` | Delete a Q&A note (`POST`) |

---

## Local Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/SMNpuneeth/Quillora.git
   cd "Notes management system"
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   # Windows (PowerShell):
   .\venv\Scripts\Activate.ps1
   # macOS / Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply database migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Run tests**
   ```bash
   python manage.py test
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```
   Open `http://127.0.0.1:8000/` in your browser.
