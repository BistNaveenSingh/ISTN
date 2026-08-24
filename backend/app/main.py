from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routers import auth, shipments, trucks, bookings, matches

# Initialize DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="India Shared Transport Network (ISTN) API",
    description="Coordination and matching platform for empty-return freight capacity across India.",
    version="1.0.0"
)

# Allow CORS for local dev and frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Routers
app.include_router(auth.router)
app.include_router(shipments.router)
app.include_router(trucks.router)
app.include_router(bookings.router)
app.include_router(matches.router)

@app.get("/", tags=["System"])
def root():
    return {
        "name": "India Shared Transport Network (ISTN)",
        "status": "online",
        "docs": "/docs",
        "description": "Matching empty-return trucks with pending cargo across India."
    }

@app.get("/api/health", tags=["System"])
def health():
    return {"status": "healthy"}
