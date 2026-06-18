import asyncio
from sqlalchemy import text
from core.database import engine

async def migrate():
    print("Starting vector dimension migration...")
    try:
        async with engine.begin() as conn:
            print("1. Truncating table 'knowledge_chunks' to clean up incompatible 768-dimension vectors...")
            await conn.execute(text("TRUNCATE TABLE knowledge_chunks CASCADE;"))
            
            print("2. Resetting all knowledge documents status to 'failed'...")
            await conn.execute(text("UPDATE knowledge_documents SET upload_status = 'failed';"))
            
            print("3. Altering column 'embedding' type to vector(384)...")
            await conn.execute(text("ALTER TABLE knowledge_chunks ALTER COLUMN embedding TYPE vector(384);"))
            
        print("Migration completed successfully. Vector dimension is now 384.")
    finally:
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(migrate())
