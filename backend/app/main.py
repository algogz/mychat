from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import chat, translate, email, knowledge
from app.database import create_tables

app = FastAPI(title="MyChat Backend", version="1.0.0")

# Configure CORS first
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    create_tables()

# Include API routers
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(translate.router, prefix="/api/translate", tags=["translate"])
app.include_router(email.router, prefix="/api/email", tags=["email"])
app.include_router(knowledge.router, prefix="/api/knowledge", tags=["knowledge"])

@app.get("/")
async def root():
    return {"message": "MyChat Backend API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
