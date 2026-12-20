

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

@pytest.fixture
def tidal_artist_tracks_response():
    # 12 tracks, so the test can check only the first 10 are added
    return {
        "data": [{"id": f"track-{i}", "type": "tracks"} for i in range(1, 13)],
        "links": {"self": "/artists/6789/relationships/tracks"},
    }


def test_get_ten_tracks_for_artist_makes_correct_api_call_and_returns_10_items(tidal_artist_tracks_response):
    client = TidalClient(api_key="test-api-key")

    with (
        patch("tidal.tidal_client.requests.get") as mock_get,
    ):
        mock_get.return_value.json.return_value = tidal_artist_tracks_response

        track_ids = client.get_ten_tracks_for_artist(artist_id="6789")

    assert track_ids == [f"track-{i}" for i in range(1, 11)]
    mock_get.assert_called_once_with(
        "https://openapi.tidal.com/v2/artists/6789/relationships/tracks",
        params={"include": ["tracks"], "collapseBy": "FINGERPRINT"},
        headers={"Authorization": "Bearer test-api-key"},
    )


def test_add_tracks_to_playlist_makes_correct_api_call():
    client = TidalClient(api_key="test-api-key")

    with patch("tidal.tidal_client.requests.post") as mock_post:
        client.add_tracks_to_playlist(playlist_id="playlist-id", track_ids=["track-1", "track-2"])

    mock_post.assert_called_once_with(
        "https://openapi.tidal.com/v2/playlists/playlist-id/relationships/items",
        headers={
            "Authorization": "Bearer test-api-key",
            "Content-Type": "application/vnd.api+json",
        },
        json={
            "data": [
                {"id": "track-1", "type": "tracks"},
                {"id": "track-2", "type": "tracks"},
            ],
            "meta": {"onDuplicates": "SKIP"},
        },
    )