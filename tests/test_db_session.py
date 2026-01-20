import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db


@pytest.mark.asyncio
async def test_get_db_yields_session():
    agen = get_db()
    session = await agen.__anext__()
    assert isinstance(session, AsyncSession)
    await agen.aclose()
