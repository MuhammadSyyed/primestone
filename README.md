# Estate Agency — UK Property Portal

Full-stack UK-focused property marketplace and property-management platform (Phases 1–3 of the product feature plan). Built on a navy & gold estate-agency theme with FastAPI + React.

## Scope shipped (Phases 1–3)

| Phase                              | Included                                                                                                                                                                         |
| ---------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **1 — Property portal**     | Buy/Rent search, postcode + radius, advanced UK filters, map pins, gallery detail pages, favourites, saved searches, alerts, enquiries, viewing requests, admin listing approval |
| **2 — Partner marketplace** | Partner registration/verification, partner dashboard, submit → pending review → approve/reject, leads/viewings, commission deals & statements, partner analytics               |
| **3 — Rental management**   | Rental applications, tenancy records, tenant maintenance reporting, landlord/admin maintenance workflow, tenant + landlord dashboards                                            |

**Deferred (Phase 4 / later):** premium subscriptions, lead-fee billing products, draw-on-map search, SMTP email delivery, Right-to-Rent third-party integration, contractor role, video/360 tours.

See `documents/UK_Real_Estate_Management_Website_Feature_Plan.pdf` for the full roadmap.

## Stack

- **Backend:** FastAPI + SQLAlchemy + SQLite + JWT
- **Frontend:** React (Vite) + React Router
- **Theme:** Navy & gold, responsive CSS (existing visual language preserved)

## Project structure

```
estate-agency/
  backend/          FastAPI API + static UI host
  frontend/         React app (built into frontend/dist)
  documents/        Feature plan PDF
  README.md
  run.bat / run.sh  One command to start the whole app
```

## Branding / constants

| File                               | Purpose                                                |
| ---------------------------------- | ------------------------------------------------------ |
| `frontend/src/constants/site.js` | Site name, palette, UK enums, sample accounts, API URL |
| `backend/app/config.py`          | Server-side site settings (`/api/auth/site`)         |
| `backend/app/frontend.py`        | Serves the built React UI from FastAPI               |

## Sample accounts

Seeded on first API startup (users, UK properties with coords, documents, enquiry/viewing/application/tenancy/maintenance/commission samples).

| Role             | Email                    | Password         |
| ---------------- | ------------------------ | ---------------- |
| Admin            | `admin@example.com`    | `Admin123!`    |
| Agent            | `agent@example.com`    | `Agent123!`    |
| Buyer / customer | `buyer@example.com`    | `Buyer123!`    |
| Landlord         | `landlord@example.com` | `Landlord123!` |
| Partner          | `partner@example.com`  | `Partner123!`  |

Partners start **verified** in seed data so you can submit listings immediately. New partner registrations start as `pending` until an admin verifies them.

## SQLite schema reset

There is no Alembic migration layer. After pulling model changes, delete the database so tables recreate and seed runs:

```bash
# from backend/
del estate.db          # Windows
# rm -f estate.db      # macOS / Linux
```

Then start the API again.

## Run everything

From the project root, one command builds the UI and starts a single FastAPI server that hosts both the React app and the API:

```bat
run.bat
```

```bash
./run.sh
```

App: http://127.0.0.1:8000  
API docs: http://127.0.0.1:8000/docs

The SQLite file stays at `backend/estate.db`. Copy `backend/.env.example` → `backend/.env` if you need custom settings.

Requires **Python 3.12+** and **Node.js** (used to build the UI on startup).

## Run — manual

```bash
cd frontend
npm install
npm run build

cd ../backend
py -3.12 -m venv .venv

# Windows
.\.venv\Scripts\activate
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Optional UI-only development with hot reload (API still on port 8000):

```bash
cd frontend
npm run dev
```

Vite proxies `/api` to the FastAPI server. Leave `VITE_API_BASE` empty so the UI talks to the same host.

## Main features

### Public / customer

- Buy/Rent selector with postcode, radius, town and advanced UK filters (tenure, EPC-related listing fields, furnishing, features, rental flags)
- Property cards with badges (new / featured / reduced), favourites, map overview
- Detail pages: gallery, UK key facts, documents, map, enquire, request viewing, apply to rent, share, mortgage calculator (sales)
- Customer dashboard: saved properties, saved searches, viewings, enquiry pipeline, applications, tenancy + maintenance, notifications, profile

### Partner

- Verified partners submit listings for admin approval
- Dashboard: listings by status, enquiries/viewings, performance stats, commission table

### Landlord / agent / admin

- Landlord: owned properties, tenancies, applications, maintenance workflow, rent summary
- Agent: listings, enquiry & viewing queues, valuations/mortgage queues
- Admin: analytics strip, approve/reject partner listings, partner verification, featured toggle, full enquiry/viewing/application/maintenance queues, property CRUD

### UK property data model

Postcode, town/county/borough, lat/lng, council tax band, EPC, tenure/lease/ground rent/service charge, floor area, furnishing, heating, broadband, availability, feature flags, approval workflow, gallery images and visibility-controlled documents.
