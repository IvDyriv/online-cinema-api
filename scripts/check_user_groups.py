import asyncio
from sqlalchemy import text

from app.db.session import async_session_factory


async def main():
    async with async_session_factory() as session:
        result = await session.execute(text("SELECT * FROM user_groups"))
        rows = result.all()
        print(rows)


if __name__ == "__main__":
    asyncio.run(main())
