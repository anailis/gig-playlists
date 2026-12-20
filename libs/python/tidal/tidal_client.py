from typing import Any

import requests


class TidalClient:
    def __init__(self, api_key: str, tidal_base_url: str = "https://openapi.tidal.com/v2"):
        self.api_key = api_key
        self.tidal_base_url = tidal_base_url

    def get_artist_id(self, search_term: str) -> str | None:
        response = requests.get(
            f"{self.tidal_base_url}/searchResults",
            params={"filter[query]": search_term, "include": ["artists"]},
            headers={"Authorization": f"Bearer {self.api_key}"},
        )
        response.raise_for_status()
        body = response.json()

        # artist IDs in relevance order
        ranked_ids = [r["id"] for r in body["data"][0]["relationships"]["artists"].get("data", [])]
        artists = {r["id"]: r for r in body.get("included", []) if r["type"] == "artists"}

        # prefer an exact (case-insensitive) name match, else the top-ranked artist
        for artist_id in ranked_ids:
            name = artists.get(artist_id, {}).get("attributes", {}).get("name", "")
            if name.casefold() == search_term.casefold():
                return artist_id
        return ranked_ids[0] if ranked_ids else None

    def get_ten_tracks_for_artist(self, artist_id: str) -> list[str]:
        response = requests.get(
            f"{self.tidal_base_url}/artists/{artist_id}/relationships/tracks",
            params={"include": ["tracks"], "collapseBy": "FINGERPRINT"},
            headers={"Authorization": f"Bearer {self.api_key}"},
        )
        response.raise_for_status()
        body = response.json()

        # order of results is arbitary 
        # in future efforts could be made to sort by popularity
        track_ids = [r["id"] for r in body.get("data", [])][0:10]

        return track_ids

    def add_tracks_to_playlist(self, playlist_id: str, track_ids: list[str]) -> Any:
        tracks = [{"id": track_id, "type": "tracks"} for track_id in track_ids]
        response = requests.post(
            f"{self.tidal_base_url}/playlists/{playlist_id}/relationships/items",
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/vnd.api+json"},
            json={"data": tracks, "meta": {"onDuplicates": "SKIP"}},
        )
        response.raise_for_status()
        return response.json()
        
