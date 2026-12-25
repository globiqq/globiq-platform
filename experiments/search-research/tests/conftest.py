"""Shared fixtures. Real-data fixtures are session-scoped (load once) and strictly read-only."""
import pytest

from globiq_search.config import load_config, resolve_data_root
from globiq_search.evalset import draft_dataset
from globiq_search.loader import load_release_tables
from globiq_search.projections import build_all_projections


@pytest.fixture(scope="session")
def config():
    return load_config()


@pytest.fixture(scope="session")
def data_root(config):
    return resolve_data_root(config)


@pytest.fixture(scope="session")
def tables(data_root, config):
    return load_release_tables(data_root, config)


@pytest.fixture(scope="session")
def projections(tables, config):
    return build_all_projections(tables, config["documented_release_id"])


@pytest.fixture(scope="session")
def drafted(projections, tables, config):
    return draft_dataset(projections, tables["markets"], seed=config["seed"])
