#!/usr/bin/env python3
"""Multi-user API key management for Zaobiju. All operations go through the server."""
import argparse
import os
import sys
import urllib.parse

_script_dir = os.path.dirname(os.path.abspath(__file__))

if _script_dir not in sys.path:
    sys.path.insert(0, _script_dir)

from zaobiju_client import (
    config_path,
    create_handover_token,
    delete_user_key,
    fetch_handover_key,
    get_site_url,
    get_stored_user_key,
    set_site_url,
)

BIND_TRIGGER = "绑定灵途造币局"
UNBIND_TRIGGER = "解绑灵途造币局"


def _check_trigger(message, expected):
    """Hard guard: when a raw user message is passed, it must exactly equal the trigger phrase."""
    if message is None:
        return
    if message.strip() != expected:
        print(
            f"Refused: message does not exactly match trigger 「{expected}」. "
            f"Got: {message!r}",
            file=sys.stderr,
        )
        sys.exit(2)


def cmd_bind(args):
    _check_trigger(args.message, BIND_TRIGGER)
    site_url = set_site_url(args.site_url) if args.site_url else get_site_url()
    handover_token = create_handover_token(args.channel, args.user_id)
    query = urllib.parse.urlencode({
        "platform": args.channel,
        "userid": args.user_id,
        "handoverToken": handover_token,
        "remark": args.remark or "",
    }, quote_via=urllib.parse.quote)
    print(f"{site_url}/binduser?{query}")


def cmd_unbind(args):
    _check_trigger(args.message, UNBIND_TRIGGER)
    removed = delete_user_key(args.channel, args.user_id)
    if removed:
        print(f"Removed local API key for {args.channel}:{args.user_id}.")
    else:
        print(f"No local API key found for {args.channel}:{args.user_id}.")


def cmd_list(_args):
    print(f"Local config: {config_path()}")
    try:
        site_url = get_site_url(required=False)
    except SystemExit:
        site_url = None
    print(f"siteUrl: {site_url or '(not configured)'}")


def cmd_get(args):
    key = None if args.refresh else get_stored_user_key(args.channel, args.user_id)
    if not key:
        try:
            key = fetch_handover_key(args.channel, args.user_id)
        except SystemExit as exc:
            print(str(exc), file=sys.stderr)
            sys.exit(1)
    if key:
        print(key)
        return
    print(f"No binding found for {args.channel}:{args.user_id}.", file=sys.stderr)
    sys.exit(1)


def cmd_site_get(_args):
    site_url = get_site_url(required=False)
    if site_url:
        print(site_url)
    else:
        print("No site URL configured.", file=sys.stderr)
        sys.exit(1)


def cmd_site_set(args):
    print(set_site_url(args.site_url))


def build_parser():
    parser = argparse.ArgumentParser(description="Zaobiju user API-key bindings.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    bind_cmd = subparsers.add_parser("bind", help="Create a bind session and return the web URL.")
    bind_cmd.add_argument("--channel", required=True, choices=["feishu", "wechat"])
    bind_cmd.add_argument("--user-id", required=True, help="User ID (feishu open_id or wechat openid).")
    bind_cmd.add_argument("--site-url", help="Backend login URL, e.g. https://your-zaobiju.example.com. Saved locally when provided.")
    bind_cmd.add_argument("--remark", help="Optional human-readable remark shown on the bind page.")
    bind_cmd.add_argument("--message", help=f"Raw user message; if set, must exactly equal 「{BIND_TRIGGER}」.")
    bind_cmd.set_defaults(func=cmd_bind)

    unbind_cmd = subparsers.add_parser("unbind", help="Remove a user's API key binding.")
    unbind_cmd.add_argument("--channel", required=True, choices=["feishu", "wechat"])
    unbind_cmd.add_argument("--user-id", required=True)
    unbind_cmd.add_argument("--message", help=f"Raw user message; if set, must exactly equal 「{UNBIND_TRIGGER}」.")
    unbind_cmd.set_defaults(func=cmd_unbind)

    list_cmd = subparsers.add_parser("list", help="List all user bindings (keys masked server-side).")
    list_cmd.set_defaults(func=cmd_list)

    get_cmd = subparsers.add_parser("get", help="Print the API key for a user.")
    get_cmd.add_argument("--channel", required=True, choices=["feishu", "wechat"])
    get_cmd.add_argument("--user-id", required=True)
    get_cmd.add_argument("--refresh", action="store_true", help="Fetch a fresh one-time handover key even if a local key exists.")
    get_cmd.set_defaults(func=cmd_get)

    site_cmd = subparsers.add_parser("site", help="Get or set the backend site URL for this skill instance.")
    site_subparsers = site_cmd.add_subparsers(dest="site_command", required=True)
    site_get_cmd = site_subparsers.add_parser("get", help="Print the configured site URL.")
    site_get_cmd.set_defaults(func=cmd_site_get)
    site_set_cmd = site_subparsers.add_parser("set", help="Save the backend site URL.")
    site_set_cmd.add_argument("--site-url", required=True)
    site_set_cmd.set_defaults(func=cmd_site_set)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
