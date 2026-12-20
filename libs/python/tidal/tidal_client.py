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
        
