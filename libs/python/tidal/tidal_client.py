import requests


class TidalClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.tidal_base_url = "https://openapi.tidal.com/v2"

    def search_for_artist(self, search_term: str):
        # TODO: test these locally
        response = requests.get(
            f"{self.tidal_base_url}/searchResults",
            params={"filter[query]": search_term, "include": "artists", "limit": 1},
            headers={"Authorization": f"Bearer {self.api_key}"},
        )
