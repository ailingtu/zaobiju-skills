#!/usr/bin/env python3
"""Multi-user API key management for Zaobiju. All operations go through the server."""
import argparse
import os
import sys

_script_dir = os.path.dirname(os.path.abspath(__file__))

if _script_dir not in sys.path:
    sys.path.insert(0, _script_dir)

from zaobiju_client import request_json, service_key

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
    resp = request_json("POST", "/bind-sessions",
                       payload={"channel": args.channel, "userId": args.user_id},
                       api_key_override=service_key())
    print(resp["data"]["url"])


def cmd_unbind(args):
    _check_trigger(args.message, UNBIND_TRIGGER)
    request_json("DELETE", "/user-keys",
                params={"channel": args.channel, "userId": args.user_id},
                api_key_override=service_key())
    print(f"Unbound API key for {args.channel}:{args.user_id}.")


def cmd_list(_args):
    resp = request_json("GET", "/user-keys", api_key_override=service_key())
    bindings = resp.get("data", {}).get("bindings", [])
    if not bindings:
        print("(no user bindings)")
        return
    for b in bindings:
        print(f"{b['channel']}:{b['userId']}  {b.get('apiKey', '?')}  bound {b.get('boundAt', '?')}")


def cmd_get(args):
    resp = request_json("GET", "/user-keys",
                       params={"channel": args.channel, "userId": args.user_id},
                       api_key_override=service_key())
    data = resp.get("data")
    if data and isinstance(data, dict) and data.get("apiKey"):
        print(data["apiKey"])
    else:
        print(f"No binding found for {args.channel}:{args.user_id}.", file=sys.stderr)
        sys.exit(1)


def build_parser():
    parser = argparse.ArgumentParser(description="Zaobiju user API-key bindings.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    bind_cmd = subparsers.add_parser("bind", help="Create a bind session and return the web URL.")
    bind_cmd.add_argument("--channel", required=True, choices=["feishu", "wechat"])
    bind_cmd.add_argument("--user-id", required=True, help="User ID (feishu open_id or wechat openid).")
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
    get_cmd.set_defaults(func=cmd_get)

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
