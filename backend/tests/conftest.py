"""
Shared pytest fixtures for backend test suites.

KEY DESIGN DECISIONS:
- A SINGLE module-level TestClient is used to avoid re-triggering the async
  lifespan (DB migrations) on each test. Multiple TestClient context managers
  cause `asyncpg` connection cancellation warnings and inter-test state
  corruption.
- Dependency overrides are managed per-fixture (set on entry, cleared on exit).
"""
import pytest
from fastapi.testclient import TestClient
from main import app
from Utils import dependencies as deps

# ---------------------------------------------------------------------------
# Single shared client — lifespan triggers once at module import
# ---------------------------------------------------------------------------
_shared_client = TestClient(app)


# ---------------------------------------------------------------------------
# Dependency override functions
# ---------------------------------------------------------------------------

async def _tenant_override():
    return {"id": 1, "name": "Study World College", "subdomain": "studyworld", "is_active": True}


async def _superuser_override():
    return {
        "id": 1,
        "email": "admin@studyworld.edu",
        "full_name": "Super Admin",
        "is_active": True,
        "tenant_id": 1,
        "is_superuser": True,
    }


async def _active_user_override():
    return {
        "id": 2,
        "email": "staff@studyworld.edu",
        "full_name": "Staff User",
        "is_active": True,
        "tenant_id": 1,
        "is_superuser": False,
    }


async def _no_tenant_override():
    return None


# ---------------------------------------------------------------------------
# Fixtures — each manages only overrides, never the TestClient lifecycle
# ---------------------------------------------------------------------------

@pytest.fixture()
def client():
    """Unauthenticated client with no overrides."""
    app.dependency_overrides.clear()
    yield _shared_client
    app.dependency_overrides.clear()


@pytest.fixture()
def admin_client():
    """Client authenticated as superuser with an active tenant."""
    app.dependency_overrides[deps.get_current_tenant] = _tenant_override
    app.dependency_overrides[deps.get_current_superuser] = _superuser_override
    app.dependency_overrides[deps.get_current_user] = _superuser_override
    app.dependency_overrides[deps.get_current_active_user] = _superuser_override
    yield _shared_client
    app.dependency_overrides.clear()


@pytest.fixture()
def staff_client():
    """Client authenticated as an active (non-super) tenant staff user."""
    app.dependency_overrides[deps.get_current_tenant] = _tenant_override
    app.dependency_overrides[deps.get_current_user] = _active_user_override
    app.dependency_overrides[deps.get_current_active_user] = _active_user_override
    yield _shared_client
    app.dependency_overrides.clear()


@pytest.fixture()
def tenant_client():
    """Public client that has a valid tenant header resolved, no user auth."""
    app.dependency_overrides[deps.get_current_tenant] = _tenant_override
    yield _shared_client
    app.dependency_overrides.clear()


@pytest.fixture()
def no_tenant_client():
    """Public client with NO resolved tenant (simulates missing X-Tenant header)."""
    app.dependency_overrides[deps.get_current_tenant] = _no_tenant_override
    yield _shared_client
    app.dependency_overrides.clear()
