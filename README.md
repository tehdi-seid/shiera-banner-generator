# Hackathon Participant Poster Generator

A working MVP with:
- React + TypeScript + Vite frontend
- Django + Django REST Framework backend
- Pillow poster generation (3 templates)
- Token-based invitation links
- Email invitation (console by default; SMTP via environment variables)
- SQLite by default; PostgreSQL configuration supported

## Requirements
- Python 3.11+
- Node.js 20+
- pnpm (recommended) or npm

## 1. Backend setup (Windows PowerShell)

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
py manage.py migrate
py manage.py createsuperuser
py manage.py runserver
```

Backend: http://127.0.0.1:8000  
Admin: http://127.0.0.1:8000/admin/

For Linux/macOS activate with:
`source .venv/bin/activate`

## 2. Create participant invitation

In another terminal:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
py manage.py create_invitation --name "Participant Name" --email "person@example.com"
```

By default, Django prints the invitation email to the terminal. Copy the link and open it in the frontend.
You can also create an invitation in Django Admin.

## 3. Frontend setup

```powershell
cd frontend
pnpm install
Copy-Item .env.example .env
pnpm dev
```

Open the URL printed by Vite (usually http://localhost:5173).

The participant URL looks like:
`http://localhost:5173/participant/YOUR_INVITATION_TOKEN`

## 4. Configure real email (optional)

Edit `backend/.env`:

```env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-address@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=Hackathon Team <your-address@gmail.com>
FRONTEND_URL=http://localhost:5173
```

Use an email-provider app password or API-based provider credentials. Do not commit `.env`.

## 5. Configure PostgreSQL (optional)

Install a PostgreSQL driver:
`pip install "psycopg[binary]>=3.2"`

Then set in `backend/.env`:
```env
DB_ENGINE=postgres
DB_NAME=hackathon_posters
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=127.0.0.1
DB_PORT=5432
```

Create the database first, then run migrations.

## 6. Production checklist
- Set `DEBUG=False`, a strong `DJANGO_SECRET_KEY`, and `ALLOWED_HOSTS`.
- Configure HTTPS and secure cookies.
- Use managed PostgreSQL and object storage (S3/Cloudinary) instead of local media.
- Configure a real transactional email provider.
- Add rate limiting, upload scanning, monitoring, backups, and privacy/retention policies.
- Set `CORS_ALLOWED_ORIGINS` to your deployed frontend URL.
- Do not expose invitation tokens publicly; they grant access to the participant flow.

## API
- `GET /api/invitations/<token>/` — validate invitation and return event/template details.
- `POST /api/invitations/<token>/generate/` — multipart form fields `name`, `photo`, `template`; returns generated poster URL.
- `GET /api/health/` — health check.

## Change event details
Edit `EVENT_NAME`, `EVENT_DATE`, `EVENT_LOCATION`, `EVENT_TAGLINE`, and `FRONTEND_URL` in `backend/.env`.
