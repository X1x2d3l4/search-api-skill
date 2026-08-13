#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""OpenAlex query helper for the search-api skill.

Usage:
  python openalex_query.py <endpoint> [param=value ...]

Examples:
  python openalex_query.py works search="cyclic autocorrelation" per_page=5
  python openalex_query.py works filter="title.search:spread spectrum" sort=cited_by_count:desc per_page=5
  python openalex_query.py authors filter="display_name.search:Bao Dan" per_page=5
  python openalex_query.py works/https://doi.org/10.1109/78.277851
  python openalex_query.py autocomplete/works q=cyclic

Reads OPENALEX_API_KEY from the environment (optional; empty = polite pool).
"""

import json
import os
import sys
import time
import urllib.parse
import urllib.request

BASE = "https://api.openalex.org"


def fetch(endpoint, params):
    url = BASE + "/" + endpoint.lstrip("/")
    params = {k: v for k, v in params.items() if v is not None}
    api_key = os.environ.get("OPENALEX_API_KEY", "")
    if api_key:
        params["api_key"] = api_key
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "search-api-skill"})
    last_error = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:  # transient network errors: retry
            last_error = exc
            time.sleep(2 * (attempt + 1))
    raise last_error


def main(argv):
    if not argv:
        print(__doc__)
        return 1
    endpoint = argv[0]
    params = {}
    for item in argv[1:]:
        if "=" in item:
            key, value = item.split("=", 1)
            params[key] = value
    try:
        data = fetch(endpoint, params)
    except Exception as exc:
        print(f"OpenAlex request failed: {exc}", file=sys.stderr)
        return 1

    if endpoint.startswith("authors"):
        print("Total:", data.get("meta", {}).get("count"))
        for author in data.get("results", []):
            print(f"  {author.get('display_name')} ({author.get('works_count')} works) | ID: {author.get('id')}")
    elif endpoint.startswith("autocomplete"):
        print("Results:", len(data.get("results", [])))
        for item in data.get("results", []):
            print(f"  {item.get('display_name')} ({item.get('id')})")
    elif "results" in data:
        print("Total:", data.get("meta", {}).get("count"))
        for work in data.get("results", []):
            print(f"  [{work.get('publication_year')}, {work.get('cited_by_count')} cites] {work.get('title')}")
            print(f"    DOI: {work.get('doi')}")
    else:
        print("Title:", data.get("title"))
        print("Year:", data.get("publication_year"), "| Cited by:", data.get("cited_by_count"))
        print("OA status:", (data.get("open_access") or {}).get("oa_status"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
