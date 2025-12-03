# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Thinkr is a mobile-first application designed to help users quickly capture and organize their thoughts. Users can record both text-based notes and audio notes, which the backend receives, stores, and later processes. The app’s goal is to make thought-recording effortless, fast, and always available—whether the user is speaking into their phone or typing a quick idea.

The long-term vision of Thinkr is still evolving, but it will eventually include features such as:
• Categorization of thoughts
• AI-powered analysis
• Summaries, tags, and insights generated from user entries
• Cross-device syncing
• A personal timeline or feed of thoughts
• Search and retrieval tools
• Optional reminders, journaling workflows, or reflective prompts

For now, the backend is focused on providing a clean foundation for:
• Storing user-submitted text notes
• Accepting audio uploads for transcription
• Handling JSON-based API requests
• Keeping a scalable architecture as more modules are added

Thinkr’s backend is built with Django 4.2 and structured to support clean growth as the app expands—using a clear separation between API endpoints, services (business logic), and models.

The project follows standard Django conventions with a project configuration package (`project`) and an app package (`thinkr`).

## Project Structure

```
backend/
├── manage.py              # Django management script
├── project/               # Main Django project configuration
│   ├── settings.py        # Django settings (SECRET_KEY, DATABASES, etc.)
│   ├── urls.py            # Root URL configuration
│   ├── wsgi.py            # WSGI application entry point
│   └── asgi.py            # ASGI application entry point
├── thinkr/                # Main Django app (currently not registered)
│   ├── models.py          # Database models
│   ├── views.py           # View functions/classes
│   ├── admin.py           # Django admin configuration
│   ├── apps.py            # App configuration
│   ├── tests.py           # Tests
│   ├── migrations/        # Database migrations
│   ├── api/                     # API layer (JSON endpoints)
│   │   ├── urls.py              # Root API router (can include submodules)
│   │   └── thoughts/            # Thoughts module (domain-specific API)
│   │       ├── views.py         # API views for thoughts
│   │       ├── urls.py          # Routes for thoughts endpoints
│   │       ├── serializers.py   # Output formatting helpers
│   │       ├── validators.py    # Request payload validation
│   │       └── __init__.py
│   │
│   ├── services/                # Business logic layer
│   │   └── ...                  # Example: thought_service.py
│   │
│   └── utils/                   # Utility and helper functions
│       └── ...
│
├── db.sqlite3             # SQLite database file
├── requirements.txt       # Python dependencies
└── venv/                  # Python virtual environment
```

## Development Setup

### Virtual Environment

The project uses a Python virtual environment located at `backend/venv/`.

Activate the virtual environment:

```bash
source backend/venv/bin/activate
```

Install dependencies:

```bash
cd backend
pip install -r requirements.txt
```

### Running the Development Server

```bash
cd backend
python manage.py runserver
```

The server will start at `http://127.0.0.1:8000/` by default.

### Database Management

Run migrations:

```bash
cd backend
python manage.py migrate
```

Create new migrations after model changes:

```bash
cd backend
python manage.py makemigrations
```

Create a superuser for admin access:

```bash
cd backend
python manage.py createsuperuser
```

### Django Shell

Access the Django interactive shell:

```bash
cd backend
python manage.py shell
```

### Testing

Run tests:

```bash
cd backend
python manage.py test
```

Run tests for a specific app:

```bash
cd backend
python manage.py test thinkr
```

## Key Configuration Details

- **Django Version**: 4.2.27
- **Database**: SQLite3 (configured in `project/settings.py`)
- **Secret Key**: Currently using development key (change for production)
- **Debug Mode**: Enabled (DEBUG=True)
- **Settings Module**: `project.settings`
- **Custom User Model**: `thinkr.User` (configured via `AUTH_USER_MODEL` in settings)
  - Uses email as the primary identifier (USERNAME_FIELD)
  - Required fields: email (unique)
  - Optional fields: display_name, profile_pic, about, expo_token, last_active
  - Includes is_active and is_staff for Django admin compatibility

## Coding Conventions

### Views

- **Prefer functional views** over class-based views
- Use `JsonResponse` from `django.http` for API responses
- Use `@csrf_exempt` from `django.views.decorators.csrf` for API endpoints that will be called externally (e.g., from frontend apps, bots, or agents)

Example:

```python
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def my_view(request):
    data = {'message': 'Hello, world'}
    return JsonResponse(data)
```

## API Design Conventions

Thinkr follows a ViewSet‑like routing pattern inspired by Django REST Framework.  
All future API modules must follow this structure for consistency, clarity, and predictable behavior.

### Collection Endpoint (no ID in the URL)

Used for operations on multiple objects:

- **GET** → `list()`
- **POST** → `create()`

Example:

```
/api/thoughts/
```

Each module should expose a wrapper view named `{resource}_collection(request)` that internally calls the appropriate function based on the HTTP method.

### Detail Endpoint (with `<id>` in the URL)

Used for operations on a single object:

- **GET** → `retrieve()`
- **PUT** → `update()`
- **DELETE** → `destroy()`

Example:

```
/api/thoughts/<id>/
```

Each module should expose a wrapper view named `{resource}_detail(request, resource_id)` which routes HTTP methods to the correct implementation.

### Purpose of This Convention

This two‑endpoint pattern ensures:

- Clean and predictable URL structure
- Centralized routing logic per module
- Separation of HTTP routing (wrappers) from business logic (create/list/retrieve/update/delete functions)
- Consistency across all future features (audio notes, categories, timelines, tags, insights, etc.)

All new resource modules (e.g., audio uploads, categories, summaries, AI-analysis results) must follow this pattern by default.

## Important Notes

## Updated TDD Flow (Human‑Defined Tests → Claude Implementation)

Thinkr uses an improved and clearly defined Test‑Driven Development process in which **the user (with AI) always writes the tests first**, and **Claude Code implements the functionality based strictly on those tests**. This workflow ensures correctness, clarity, and full human control over the system’s behavior.

### 1. User + AI Write the Tests First

This includes:

- Designing test files for API, models, serializers, and validators
- Defining expected behavior, response formats, validation rules, and status codes
- Creating tests in the appropriate folder:
  ```
  thinkr/tests/<module_name>/
  ```
- Ensuring the entire specification is captured **in tests only** (not in separate text)

Tests become the authoritative contract.

### 2. User Provides Tests to Claude Code as the Only Specification

Claude Code must:

- Treat the tests as the _sole source of truth_
- Not invent behavior or modify the test spec
- Only implement the code needed for the tests to pass
- Respect all existing conventions (API design, serializers, routing, etc.)

### 3. Claude Implements the Code and Runs Tests

Claude Code writes:

- Models
- Views and routing
- Serializers
- Validators
- Services
- Any necessary boilerplate

Claude runs tests until all pass.

### 4. User Reviews Test Output

The user:

- Reviews passing/failing test results
- Confirms correctness of behavior
- Approves or refines test expectations if needed

Claude cannot change tests unless explicitly instructed.

### 5. Claude Fixes Issues Until Tests Are Green

Claude:

- Iterates on the implementation
- Fixes failures precisely
- Ensures test suite stability

### 6. Refactor Safely (Optional)

After all tests pass:

- Claude may refactor code for clarity, DRYness, or structure
- Behavior must remain unchanged
- Tests ensure safety

---

This updated workflow guarantees that:

- All features begin with a human‑defined spec (tests)
- Claude Code produces predictable, test‑verified behavior
- No AI‑generated feature deviates from the user’s intentions
- The system remains consistent and maintainable as Thinkr grows

- The project uses SQLite for development. The database file is `backend/db.sqlite3`.
- Static files are configured to be served from `static/` URL path.
- All Django management commands should be run from the `backend/` directory.
- When creating or modifying the User model, remember to run `makemigrations` and `migrate` before testing.
