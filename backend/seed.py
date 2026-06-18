import asyncio
from sqlalchemy import text
from core.database import AsyncSessionLocal, engine, Base
from models import tenant, user, domain, knowledge_document, knowledge_chunk, chat_session, chat_message
from Utils.security import get_password_hash

async def seed_db():
    print("Initializing database schema...")
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        # Check if admin already exists
        result = await db.execute(text("SELECT id FROM users WHERE email = :email"), {"email": "Admin"})
        admin_exists = result.scalar() is not None

        if not admin_exists:
            print("Creating default admin tenant...")
            admin_tenant = tenant.Tenant(name="Global Admin Tenant", subdomain="admin")
            db.add(admin_tenant)
            await db.flush() # get the tenant id
            
            print("Creating admin user (Admin / Aura@123)...")
            admin_user = user.User(
                email="Admin",
                hashed_password=get_password_hash("Aura@123"),
                full_name="System Admin",
                is_superuser=True,
                tenant_id=admin_tenant.id
            )
            db.add(admin_user)
            await db.commit()
            print("Global Admin seeded successfully.")
        else:
            print("Global Admin already exists.")

        # Let's seed a sample college tenant (stanford) if it doesn't exist
        result = await db.execute(text("SELECT id FROM tenants WHERE subdomain = :subdomain"), {"subdomain": "stanford"})
        stanford_tenant_id = result.scalar()

        if not stanford_tenant_id:
            print("Creating sample college tenant (Stanford University / stanford)...")
            coll_tenant = tenant.Tenant(name="Stanford University", subdomain="stanford")
            db.add(coll_tenant)
            await db.flush()
            stanford_tenant_id = coll_tenant.id

            print("Creating college admin user (admin@stanford.edu / Aura@123)...")
            coll_user = user.User(
                email="admin@stanford.edu",
                hashed_password=get_password_hash("Aura@123"),
                full_name="Stanford Admin",
                is_superuser=False,
                tenant_id=stanford_tenant_id
            )
            db.add(coll_user)
            await db.commit()
            print("Sample college tenant and user seeded.")
        else:
            print("Sample college tenant (stanford) already exists.")

if __name__ == "__main__":
    asyncio.run(seed_db())
