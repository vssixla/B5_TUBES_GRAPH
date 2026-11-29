import pytest
from cases.scenario_loader import load_scenario
from config.settings import DEFAULT_SCENARIO


@pytest.fixture(scope="session")
def graph():
    return load_scenario(DEFAULT_SCENARIO)
