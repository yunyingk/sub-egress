import httpx
import pytest
from app.api import SourceUpdate, admin_update_source, update_source
from app.models import Base, Source, User
from app.syncer import _fetch_remote_subscription, get_sync_interval_seconds
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine


def test_sync_interval_defaults_and_clamps(monkeypatch):
    monkeypatch.delenv("SYNC_INTERVAL_MINUTES", raising=False)
    assert get_sync_interval_seconds() == 7200

    monkeypatch.setenv("SYNC_INTERVAL_MINUTES", "2")
    assert get_sync_interval_seconds() == 300

    monkeypatch.setenv("SYNC_INTERVAL_MINUTES", "2000")
    assert get_sync_interval_seconds() == 86400

    monkeypatch.setenv("SYNC_INTERVAL_MINUTES", "not-a-number")
    assert get_sync_interval_seconds() == 7200


@pytest.mark.asyncio
async def test_fetch_remote_subscription_retries_transient_errors(monkeypatch):
    attempts = 0

    class FakeResponse:
        def __init__(self, status_code: int, text: str = "", headers: dict | None = None):
            self.status_code = status_code
            self.text = text
            self.headers = headers or {}

    class FakeClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def get(self, url, headers=None):
            nonlocal attempts
            attempts += 1
            if attempts == 1:
                raise httpx.ConnectTimeout("timed out")
            if attempts == 2:
                return FakeResponse(502)
            return FakeResponse(200, "proxies: []", {"subscription-userinfo": "upload=1; download=2; total=10"})

    monkeypatch.setattr("app.syncer.httpx.AsyncClient", FakeClient)
    text, userinfo = await _fetch_remote_subscription("https://sub.example.test", backoff_seconds=(0.0, 0.0))
    assert attempts == 3
    assert text == "proxies: []"
    assert userinfo == "upload=1; download=2; total=10"


@pytest.mark.asyncio
async def test_fetch_remote_subscription_does_not_retry_404(monkeypatch):
    attempts = 0

    class FakeResponse:
        status_code = 404
        text = "not found"
        headers = {}

    class FakeClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def get(self, url, headers=None):
            nonlocal attempts
            attempts += 1
            return FakeResponse()

    monkeypatch.setattr("app.syncer.httpx.AsyncClient", FakeClient)
    with pytest.raises(ValueError, match="HTTP Status 404"):
        await _fetch_remote_subscription("https://sub.example.test", backoff_seconds=(0.0, 0.0))
    assert attempts == 1


@pytest.mark.asyncio
async def test_metadata_only_source_updates_skip_remote_sync(monkeypatch):
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)

    synced_ids: list[int] = []

    async def fake_sync(source_id: int, db):
        synced_ids.append(source_id)
        return True

    monkeypatch.setattr("app.api.sync_single_source", fake_sync)

    async with factory() as db:
        admin = User(id=1, username="admin", role="admin", sub_hash_token="adm-tok", is_active=True)
        shared_src = Source(id=10, name="Shared", url="https://a.example.test/sub", is_shared=True, tier="standard")
        private_src = Source(id=11, name="Private", url="https://b.example.test/sub", is_shared=False, owner_user_id=1, tier="standard")
        db.add_all([admin, shared_src, private_src])
        await db.commit()

        await admin_update_source(10, SourceUpdate(name="Shared Renamed", tier="premium"), admin=admin, db=db)
        await update_source(11, SourceUpdate(name="Private Renamed", tier="premium"), user=admin, db=db)
        assert synced_ids == []

        # Passing unchanged URL also skips sync
        await update_source(11, SourceUpdate(url="https://b.example.test/sub"), user=admin, db=db)
        assert synced_ids == []

        # Changing URL triggers sync
        await admin_update_source(10, SourceUpdate(url="https://a2.example.test/sub"), admin=admin, db=db)
        await update_source(11, SourceUpdate(url="https://b2.example.test/sub"), user=admin, db=db)
        assert synced_ids == [10, 11]

    await engine.dispose()
