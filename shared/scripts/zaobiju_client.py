#!/usr/bin/env python3
"""Shared HTTP client for Zaobiju lingtuzaowu.com API."""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request


DEFAULT_BASE_URL = "https://lingtuzaowu.com/api/v1"


def api_key():
    key = os.environ.get("ZAOBIJU_API_KEY") or os.environ.get("LINGTUZAOWU_API_KEY")
    if not key:
        raise SystemExit("Missing ZAOBIJU_API_KEY. Set it to the user's ltzj_xxx API key.")
    return key


def base_url():
    return os.environ.get("ZAOBIJU_BASE_URL", DEFAULT_BASE_URL).rstrip("/")


def clean_params(params):
    return {
        key: value
        for key, value in params.items()
        if value is not None and value != ""
    }


def request_json(method, path, params=None, payload=None):
    query = urllib.parse.urlencode(clean_params(params or {}))
    url = f"{base_url()}{path}"
    if query:
        url = f"{url}?{query}"

    data = None
    headers = {
        "x-api-key": api_key(),
        "Accept": "application/json",
        "User-Agent": "zaobiju-skill/0.1",
    }
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(
        url,
        data=data,
        headers=headers,
        method=method,
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read().decode("utf-8")
            status = resp.status
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"HTTP {exc.code} from {url}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise SystemExit(f"Request failed for {url}: {exc.reason}") from exc

    if not body:
        return {"ok": True, "status": status, "data": None}

    try:
        return json.loads(body)
    except json.JSONDecodeError:
        return {"ok": True, "status": status, "text": body}


def emit(data):
    print(json.dumps(data, ensure_ascii=False, indent=2, default=str))


def load_json_file(path):
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except FileNotFoundError as exc:
        raise SystemExit(f"JSON file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON in {path}: {exc}") from exc


def load_items_payload(path):
    payload = load_json_file(path)
    if isinstance(payload, list):
        payload = {"items": payload}
    if not isinstance(payload, dict) or not isinstance(payload.get("items"), list):
        raise SystemExit("Items file must be a JSON object with an items array, or a raw JSON array.")
    if not payload["items"]:
        raise SystemExit("Items file must contain at least one item.")
    return payload
