# Investment Agency Platform (Backend Prototype)

Backend-only prototype built with Django + Django REST Framework.

## Stack
- Django
- Django REST Framework
- SimpleJWT authentication
- SQLite for local prototype

## Quick start
1. Install dependencies:
   - `pip install -r requirements.txt`
2. Run migrations:
   - `python manage.py migrate`
3. Create admin user:
   - `python manage.py createsuperuser`
4. Start server:
   - `python manage.py runserver`

## API base URL
- `http://127.0.0.1:8000/api/`

## Auth endpoints
- `POST /api/auth/register/`
- `POST /api/auth/token/`
- `POST /api/auth/token/refresh/`

## Core endpoints (prototype)
- `listings/`
- `investor-profiles/`
- `review-logs/`
- `documents/`
- `document-requests/`
- `investor-groups/`
- `interests/`
- `group-votes/`
- `founder-updates/`
- `pledges/`
- `sector-tags/`

## Prototype behavior included
- Founder listing creation with BDT/USD auto-calculation if one currency is missing.
- Admin-only review stage update action:
  - `POST /api/listings/{id}/set_review_status/`
  - body example: `{ "status": "under_review", "note": "Initial check done." }`
- Investor onboarding via `investor-profiles/`.
- Community pledge requires non-binding disclaimer acknowledgment.

## Notes
- This is a backend prototype focused on data model + API workflows.
- Real-time messaging, notifications, and production-grade permission granularity can be added in phase 2.

## Minimal static frontend prototype
The project now includes a simple non-React frontend in `frontend/`:
- `frontend/index.html` (JWT login)
- `frontend/dashboard.html` (listings view + filters)
- `frontend/submit-listing.html` (founder submission form)
- `frontend/review-board.html` (admin review status board)

Run it with any static server, for example:
1. Open a new terminal
2. `cd frontend`
3. `python -m http.server 5500`
4. Open `http://127.0.0.1:5500`

Keep Django running on `http://127.0.0.1:8000` in another terminal.

### Frontend demo flows
- Founder flow:
  1. Login with `founder_rahim` / `Pass@1234`
  2. Open `submit-listing.html` to add a listing
  3. Open `dashboard.html` to view/filter listings
- Admin review flow:
  1. Login using your Django superuser account
  2. Open `review-board.html`
  3. Update listing status with note (calls `/api/listings/{id}/set_review_status/`)

If a non-admin tries to update review status, backend returns permission denied by design.
# Investment-Bridge
