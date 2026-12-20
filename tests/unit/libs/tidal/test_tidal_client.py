

from unittest.mock import patch

import pytest

from tidal.tidal_client import TidalClient


@pytest.fixture
def tidal_artist_search_response():
    return {
        "data": [
            {
                "id": "query_id",
                "type": "searchResults",
                "attributes": {"query": "The Best Band"},
                "relationships": {
                    "artists": {
                        "data": [
                            {"id": "1345", "type": "artists"},
                            {"id": "6789", "type": "artists"},
                            {"id": "1011", "type": "artists"},
                            {"id": "1213", "type": "artists"},
                        ]
                    }
                },
            }
        ],
        "included": [
            {"id": "1234", "type": "artists", "attributes": {"name": "A Related Band"}},
            {"id": "6789", "type": "artists", "attributes": {"name": "The Best Band"}},
            {"id": "1011", "type": "artists", "attributes": {"name": "The Bestband"}},
            {"id": "1213", "type": "artists", "attributes": {"name": "The Best Band Tribute"}},
        ],
    } 

def test_get_artist_id_extracts_correct_artist_id_from_tidal_response(tidal_artist_search_response):
    client = TidalClient(api_key="test-api-key")

    with patch("tidal.tidal_client.requests.get") as mock_get:
        mock_get.return_value.json.return_value = tidal_artist_search_response

        artist_id = client.get_artist_id("The Best Band")

    assert artist_id == "6789"
    mock_get.assert_called_once_with(
        "https://openapi.tidal.com/v2/searchResults",
        params={"filter[query]": "The Best Band", "include": ["artists"]},
        headers={"Authorization": "Bearer test-api-key"},
    )