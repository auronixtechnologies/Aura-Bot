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
        
        # 1. Create visitors table
        await conn.execute(text("""
            CREATE TABLE IF NOT EXISTS visitors (
                id VARCHAR(255) PRIMARY KEY,
                tenant_id INTEGER NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
                lead_id INTEGER REFERENCES student_leads(id) ON DELETE SET NULL,
                status VARCHAR(50) NOT NULL DEFAULT 'ANONYMOUS',
                preferred_language VARCHAR(10),
                device_hash VARCHAR(255),
                created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                last_seen_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
            );
        """))

        # 2. Add nullable visitor columns and metrics to chat_sessions
        await conn.execute(text("ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS visitor_id VARCHAR(255) REFERENCES visitors(id) ON DELETE CASCADE;"))
        await conn.execute(text("ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS title VARCHAR(150);"))
        await conn.execute(text("ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS summary TEXT;"))
        await conn.execute(text("ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS status VARCHAR(50) NOT NULL DEFAULT 'ACTIVE';"))
        await conn.execute(text("ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS message_count INTEGER NOT NULL DEFAULT 0;"))
        await conn.execute(text("ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS estimated_token_count INTEGER NOT NULL DEFAULT 0;"))
        await conn.execute(text("ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS last_activity_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP;"))

        # 3. Create conversation_insights table
        await conn.execute(text("""
            CREATE TABLE IF NOT EXISTS conversation_insights (
                id SERIAL PRIMARY KEY,
                session_id VARCHAR(255) NOT NULL UNIQUE REFERENCES chat_sessions(id) ON DELETE CASCADE,
                interested_course VARCHAR(100),
                budget VARCHAR(100),
                hostel_requirement BOOLEAN,
                scholarship_interest BOOLEAN,
                marks VARCHAR(100),
                city VARCHAR(100),
                preferred_language VARCHAR(50),
                lead_score INTEGER DEFAULT 0,
                sentiment VARCHAR(50),
                intent VARCHAR(100),
                last_topic VARCHAR(150),
                created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
            );
        """))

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
