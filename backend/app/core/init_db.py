"""
Database Initialization
Seeds initial system data (categories, etc.)
"""

import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import AsyncSessionLocal, init_db as create_tables
from app.core.constants import SYSTEM_CATEGORIES
from app.models import Category, Email, Classification, Sender, Feedback, Pattern  # Import all models for registration


async def seed_categories(db: AsyncSession):
    """Seed system categories if they don't exist"""
    print("🌱 Seeding system categories...")

    for cat_data in SYSTEM_CATEGORIES:
        # Check if category exists
        result = await db.execute(
            select(Category).where(Category.id == cat_data["id"])
        )
        existing = result.scalar_one_or_none()

        if not existing:
            category = Category(
                id=cat_data["id"],
                name=cat_data["name"],
                description=cat_data["description"],
                color=cat_data["color"],
                icon=cat_data["icon"],
                parent_id=None,
                auto_apply_rule=None,
                email_count=0,
            )
            db.add(category)
            print(f"  ✅ Created category: {cat_data['name']} ({cat_data['id']})")
        else:
            print(f"  ⏭️  Category exists: {cat_data['name']} ({cat_data['id']})")

    await db.commit()
    print("✅ Categories seeded")


async def initialize_database():
    """Initialize database with schema and seed data"""
    print("🔧 Initializing database...")

    # Create tables
    await create_tables()
    print("✅ Database tables created")

    # Seed data
    async with AsyncSessionLocal() as db:
        await seed_categories(db)

    print("✅ Database initialization complete")


if __name__ == "__main__":
    # Run initialization
    asyncio.run(initialize_database())
