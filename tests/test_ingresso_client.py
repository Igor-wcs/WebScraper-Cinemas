import json
from unittest.mock import MagicMock

import pytest

from src.features.ingresso_client import IngressoClient


@pytest.fixture
def mock_client():
    return IngressoClient(partnership="site")


@pytest.fixture
def sample_sessions_data():
    with open("tests/mock_sessions.json", encoding="utf-8") as f:
        return json.load(f)


def test_get_sessions_parsing(mock_client, sample_sessions_data):
    # Mock the _get method to return our sample data
    mock_client._get = MagicMock(return_value=sample_sessions_data)

    sessions = mock_client.get_sessions("1", "413")

    assert len(sessions) == 1
    session = sessions[0]
    assert session.api_id == "TEST-123"
    assert session.date == "2026-05-08"
    assert session.day_of_week == "Sexta-feira"
    assert session.movie_title == "Test Movie"
    assert session.time == "14:00"

    # Validation for the new Ticket structure (Inferred by the client)
    assert len(session.tickets) == 2

    inteira = next(t for t in session.tickets if t.type == "Inteira")
    meia = next(t for t in session.tickets if t.type == "Meia")

    assert inteira.price == 30.0
    assert meia.price == 15.0

    # Technology flags check
    assert session.is_dubbed is True
    assert session.is_3d is True


def test_list_cities_empty_on_error(mock_client):
    # Mock _get to raise an exception
    mock_client._get = MagicMock(side_effect=Exception("API Down"))

    cities = mock_client.list_cities()
    assert cities == []
