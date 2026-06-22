#!/usr/bin/env python3
"""Customer management CLI for Zaobiju OpenAPI."""
import argparse
import os
import sys
import urllib.parse

# Import the vendored client from this skill's own scripts dir, so the skill is
# self-contained under any install model (symlink or per-skill copy).
# The canonical source is shared/scripts/zaobiju_client.py; keep copies in sync
# with: python3 shared/scripts/sync_vendored.py
_scripts_dir = os.path.dirname(os.path.realpath(__file__))
if _scripts_dir not in sys.path:
    sys.path.insert(0, _scripts_dir)

from zaobiju_client import emit, request_json


def cmd_list(args):
    emit(request_json("GET", "/customers", {
        "search": args.search,
        "managerId": args.manager_id,
        "followUp": args.follow_up,
        "membership": args.membership,
        "sort": args.sort,
        "limit": args.limit,
    }))


def cmd_detail(args):
    emit(request_json("GET", f"/customers/{urllib.parse.quote(args.customer_id)}"))


def cmd_activities(args):
    emit(request_json("GET", f"/customers/{urllib.parse.quote(args.customer_id)}/activities", {
        "from": args.from_date,
        "to": args.to_date,
        "limit": args.limit,
    }))


def build_parser():
    parser = argparse.ArgumentParser(description="Zaobiju customer management.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_cmd = subparsers.add_parser("list", help="List/search customers.")
    list_cmd.add_argument("--search")
    list_cmd.add_argument("--manager-id")
    list_cmd.add_argument("--follow-up")
    list_cmd.add_argument("--membership")
    list_cmd.add_argument("--sort")
    list_cmd.add_argument("--limit", type=int)
    list_cmd.set_defaults(func=cmd_list)

    detail = subparsers.add_parser("detail", help="Get a customer detail record.")
    detail.add_argument("--customer-id", required=True)
    detail.set_defaults(func=cmd_detail)

    activities = subparsers.add_parser("activities", help="Get customer follow-up activities.")
    activities.add_argument("--customer-id", required=True)
    activities.add_argument("--from", dest="from_date")
    activities.add_argument("--to", dest="to_date")
    activities.add_argument("--limit", type=int)
    activities.set_defaults(func=cmd_activities)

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
