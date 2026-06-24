#!/usr/bin/env python3
# AUTO-GENERATED — vendored copy of shared/scripts/zaobiju_client.py.
# Do not edit here. Edit the shared source, then run:
#     python3 shared/scripts/sync_vendored.py
"""Shared HTTP client for Zaobiju API."""
import json
import os
import secrets
import stat
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone


CONFIG_DIR = os.path.join(os.path.expanduser("~"), ".zaobiju-skills")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")
HANDOVER_TTL_SECONDS = 300


def _now_iso():
    return datetime.now(timezone.utc).isoformat()


def _now():
    return datetime.now(timezone.utc)


def _parse_iso(value):
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed


def user_key_id(channel, user_id):
    if not channel or not user_id:
        raise SystemExit("Both channel and user ID are required for multi-user binding.")
    return f"{channel}:{user_id}"


def normalize_site_url(site_url):
    if not site_url:
        raise SystemExit("Missing site URL.")
    parsed = urllib.parse.urlparse(site_url.strip())
    if not parsed.scheme:
        parsed = urllib.parse.urlparse(f"https://{site_url.strip()}")
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise SystemExit(f"Invalid site URL: {site_url}")
    return f"{parsed.scheme}://{parsed.netloc}".rstrip("/")


def load_config():
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError:
        return {"users": {}}
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid config file {CONFIG_FILE}: {exc}") from exc
    if not isinstance(data, dict):
        return {"users": {}}
    data.setdefault("users", {})
    data.setdefault("pending", {})
    return data


def save_config(config):
    os.makedirs(CONFIG_DIR, exist_ok=True)
    tmp_path = f"{CONFIG_FILE}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as handle:
        json.dump(config, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")
    os.chmod(tmp_path, stat.S_IRUSR | stat.S_IWUSR)
    os.replace(tmp_path, CONFIG_FILE)


def config_path():
    return CONFIG_FILE


def get_site_url(required=True):
    explicit = os.environ.get("ZAOBIJU_SITE_URL") or os.environ.get("NEXT_PUBLIC_PUBLIC_SITE_URL")
    if explicit:
        return normalize_site_url(explicit)
    site_url = load_config().get("siteUrl")
    if site_url:
        return normalize_site_url(site_url)
    if required:
        raise SystemExit(
            "No Zaobiju site URL configured. Ask the user for their backend login URL, then run:\n"
            "  python3 shared/scripts/user_keys.py site set --site-url https://example.com"
        )
    return None


def set_site_url(site_url):
    config = load_config()
    config["siteUrl"] = normalize_site_url(site_url)
    save_config(config)
    return config["siteUrl"]


def get_stored_user_key(channel, user_id):
    user = load_config().get("users", {}).get(user_key_id(channel, user_id))
    if isinstance(user, dict):
        return user.get("apiKey")
    return None


def store_user_key(channel, user_id, api_key_value):
    config = load_config()
    users = config.setdefault("users", {})
    users[user_key_id(channel, user_id)] = {
        "apiKey": api_key_value,
        "boundAt": _now_iso(),
    }
    save_config(config)


def delete_user_key(channel, user_id):
    config = load_config()
    users = config.setdefault("users", {})
    removed = users.pop(user_key_id(channel, user_id), None) is not None
    save_config(config)
    return removed


def create_handover_token(channel, user_id, ttl_seconds=HANDOVER_TTL_SECONDS):
    config = load_config()
    pending = config.setdefault("pending", {})
    token = secrets.token_urlsafe(32)
    pending[user_key_id(channel, user_id)] = {
        "handoverToken": token,
        "expiresAt": (_now() + timedelta(seconds=ttl_seconds)).isoformat(),
    }
    save_config(config)
    return token


def get_pending_handover_token(channel, user_id):
    config = load_config()
    pending = config.setdefault("pending", {})
    key = user_key_id(channel, user_id)
    item = pending.get(key)
    if not isinstance(item, dict):
        return None
    expires_at = _parse_iso(item.get("expiresAt"))
    if not expires_at or expires_at <= _now():
        pending.pop(key, None)
        save_config(config)
        return None
    return item.get("handoverToken")


def delete_pending_handover_token(channel, user_id):
    config = load_config()
    pending = config.setdefault("pending", {})
    removed = pending.pop(user_key_id(channel, user_id), None) is not None
    save_config(config)
    return removed


def fetch_handover_key(channel, user_id):
    handover_token = get_pending_handover_token(channel, user_id)
    if not handover_token:
        return None
    resp = request_json(
        "GET",
        "/user-keys",
        params={"channel": channel, "userId": user_id, "handoverToken": handover_token},
        api_key_override="",
        base_url_override=f"{get_site_url()}/api/v1",
    )
    data = resp.get("data")
    if data and isinstance(data, dict) and data.get("apiKey"):
        store_user_key(channel, user_id, data["apiKey"])
        delete_pending_handover_token(channel, user_id)
        return data["apiKey"]
    return None


def api_key(for_channel=None, for_user_id=None):
    if for_channel and for_user_id:
        key = get_stored_user_key(for_channel, for_user_id)
        if key:
            return key
        key = fetch_handover_key(for_channel, for_user_id)
        if key:
            return key
        raise SystemExit(
            f"No binding found for {for_channel}:{for_user_id}. "
            "Ask the user to send 「绑定灵途造币局」 and complete the bind link first."
        )
    key = os.environ.get("ZAOBIJU_API_KEY")
    if not key:
        raise SystemExit("Missing ZAOBIJU_API_KEY. Set it to the user's ltzj_xxx API key.")
    return key


def base_url(for_channel=None, for_user_id=None):
    explicit = os.environ.get("ZAOBIJU_BASE_URL")
    if explicit:
        return explicit.rstrip("/")
    site_url = get_site_url(required=False)
    if site_url:
        return f"{site_url}/api/v1"
    raise SystemExit(
        "No Zaobiju API base URL configured. Set ZAOBIJU_BASE_URL, or ask the user for "
        "their backend login URL and run:\n"
        "  python3 shared/scripts/user_keys.py site set --site-url https://example.com"
    )


def clean_params(params):
    return {
        key: value
        for key, value in params.items()
        if value is not None and value != ""
    }


def request_json(method, path, params=None, payload=None, api_key_override=None,
                 for_channel=None, for_user_id=None, base_url_override=None):
    query = urllib.parse.urlencode(clean_params(params or {}))
    data = None
    headers = {
        "Accept": "application/json",
        "User-Agent": "zaobiju-skill/0.2.0",
    }
    if api_key_override is not None:
        if api_key_override:
            headers["x-api-key"] = api_key_override
    else:
        headers["x-api-key"] = api_key(for_channel, for_user_id)

    url = f"{base_url_override or base_url(for_channel, for_user_id)}{path}"
    if query:
        url = f"{url}?{query}"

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
        if exc.code == 401 and api_key_override is None and for_channel and for_user_id:
            delete_user_key(for_channel, for_user_id)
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
