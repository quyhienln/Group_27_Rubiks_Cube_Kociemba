import pytest
from hypothesis import HealthCheck, settings

settings.register_profile("project", deadline=None, print_blob=True,
                          suppress_health_check=[HealthCheck.function_scoped_fixture])
settings.load_profile("project")


@pytest.fixture(scope="session")
def tables():
    """Kociemba tables from the on-disk cache (built and checksum-verified on first use)."""
    from kociemba.tables import load_tables
    return load_tables()
