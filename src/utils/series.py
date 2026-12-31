"""Kalshi's list of market series, saved locally after the first download."""
import json
import os

from utils.paths import work_path


def load_series(get, api):
    """Return every series, downloading the list with get(url) if it is not saved yet."""
    path = work_path("kalshi_series_cache.json")
    if not os.path.exists(path):
        series = (get(api + '/series') or {}).get('series')
        if not series:
            raise SystemExit("Could not download the series list. Check that kalshi.com opens on this network.")
        with open(path, "w") as f:
            json.dump(series, f)
    with open(path) as f:
        return json.load(f)
