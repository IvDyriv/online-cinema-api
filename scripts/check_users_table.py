import asyncio
from sqlalchemy import text

from app.db.session import async_session_factory

async def main():
    async with async_session_factory() as session:
        res = await session.execute(text("SELECT to_regclass('public.users');"))
        print(res.scalar())

if __name__ == "__main__":
    asyncio.run(main())
