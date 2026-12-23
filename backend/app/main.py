from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, SessionLocal, engine
from app.frontend import mount_frontend
from app.routers import (
    admin,
    alerts,
    applications,
    auth,
    contact,
    enquiries,
    favourites,
    maintenance,
    mortgage,
    notifications,
    partner,
    properties,
    saved_searches,
    tenancies,
    testimonials,
    valuations,
    viewings,
)
from app.seed import seed_database

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.SITE_NAME, version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(properties.router)
app.include_router(valuations.router)
app.include_router(alerts.router)
app.include_router(mortgage.router)
app.include_router(testimonials.router)
app.include_router(contact.router)
app.include_router(admin.router)
app.include_router(favourites.router)
app.include_router(saved_searches.router)
app.include_router(enquiries.router)
app.include_router(viewings.router)
app.include_router(applications.router)
app.include_router(tenancies.router)
app.include_router(maintenance.router)
app.include_router(partner.router)
app.include_router(notifications.router)


@app.on_event("startup")
def on_startup():
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()


@app.get("/api/health")
def health():
    return {"status": "ok", "site": settings.SITE_NAME}


mount_frontend(app)
