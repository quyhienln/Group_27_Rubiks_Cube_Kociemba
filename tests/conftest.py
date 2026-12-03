import pytest
from hypothesis import HealthCheck, settings

# Hypothesis deadlines measure speed, not correctness; cold starts on this machine tripped the
# default 200 ms deadline. Correctness assertions are unaffected. Function-scoped fixtures are
# only used for the read-only `tables` object.
settings.register_profile("project", deadline=None, print_blob=True,
                          suppress_health_check=[HealthCheck.function_scoped_fixture])
settings.load_profile("project")


@pytest.fixture(scope="session")
def tables():
    """Kociemba tables from the on-disk cache (built and checksum-verified on first use)."""
    from kociemba.tables import load_tables
    return load_tables()
