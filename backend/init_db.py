import asyncio
from sqlalchemy import text
from core.database import engine, Base
# Import models to register them on Base.metadata
from models import tenant, user, domain, knowledge_document, knowledge_chunk, chat_session, chat_message, retrieval_log, failed_query, chat_feedback, student_lead, support_ticket, visitor, conversation_insight

async def init_db():
    print("Creating database tables...")
    async with engine.begin() as conn:
        print("Enabling pgvector extension in PostgreSQL...")
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
        print("Creating table definitions...")
        await conn.run_sync(Base.metadata.create_all)
    print("Database tables created successfully.")

if __name__ == "__main__":
    asyncio.run(init_db())
