import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.routes import api_router
from core.database import engine, Base
from sqlalchemy import text

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup migrations
    print("[Startup] Running database migrations...")
    import models  # noqa
    async with engine.begin() as conn:
        # Ensure pgvector extension is enabled
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
        # Add intent column to chat_messages if it doesn't exist
        await conn.execute(text("ALTER TABLE chat_messages ADD COLUMN IF NOT EXISTS intent VARCHAR(50);"))
        # Add lead_state column to chat_sessions if it doesn't exist
        await conn.execute(text("ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS lead_state JSON;"))
        # Create full text search index on knowledge_chunks.chunk_text
        await conn.execute(text("CREATE INDEX IF NOT EXISTS knowledge_chunks_fts_idx ON knowledge_chunks USING gin(to_tsvector('english', chunk_text));"))
        # Run create_all to create new tables if they don't exist
        await conn.run_sync(Base.metadata.create_all)
    print("[Startup] Migrations completed.")
    yield

app = FastAPI(title="College AI Chatbot API", version="1.0.0", lifespan=lifespan)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")

@app.get("/health")
def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
