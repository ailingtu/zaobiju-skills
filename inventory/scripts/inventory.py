#!/usr/bin/env python3
"""Inventory management CLI for Zaobiju OpenAPI."""
import argparse
import os
import sys

# Import the vendored client from this skill's own scripts dir, so the skill is
# self-contained under any install model (symlink or per-skill copy).
# The canonical source is shared/scripts/zaobiju_client.py; keep copies in sync
# with: python3 shared/scripts/sync_vendored.py
_scripts_dir = os.path.dirname(os.path.realpath(__file__))
if _scripts_dir not in sys.path:
    sys.path.insert(0, _scripts_dir)

from zaobiju_client import emit, load_items_payload, request_json


def identity_kwargs(args):
    if bool(args.channel) != bool(args.user_id):
        raise SystemExit("--channel and --user-id must be provided together.")
    return {"for_channel": args.channel, "for_user_id": args.user_id}


def cmd_me(args):
    emit(request_json("GET", "/me", **identity_kwargs(args)))


def cmd_products(args):
    emit(request_json("GET", "/inventory/products", {
        "search": args.search,
        "category": args.category,
        "kind": args.kind,
        "limit": args.limit,
    }, **identity_kwargs(args)))


def cmd_stock(args):
    emit(request_json("GET", "/inventory/stock", **identity_kwargs(args)))


def cmd_movements(args):
    emit(request_json("GET", "/inventory/movements", {
        "productId": args.product_id,
        "action": args.action,
        "from": args.from_date,
        "to": args.to_date,
        "limit": args.limit,
    }, **identity_kwargs(args)))


def cmd_forecast(args):
    emit(request_json("GET", "/inventory/forecast", {
        "productId": args.product_id,
        "category": args.category,
        "days": args.days,
    }, **identity_kwargs(args)))


def cmd_inbound(args):
    payload = load_items_payload(args.items_file)
    emit(request_json("POST", "/inventory/inbound", payload=payload, **identity_kwargs(args)))


def cmd_outbound(args):
    payload = load_items_payload(args.items_file)
    emit(request_json("POST", "/inventory/outbound", payload=payload, **identity_kwargs(args)))


def add_identity_args(command):
    command.add_argument("--channel", choices=["feishu", "wechat"], help="External platform for multi-user binding.")
    command.add_argument("--user-id", help="External user ID for multi-user binding.")


def build_parser():
    parser = argparse.ArgumentParser(description="Zaobiju inventory management.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    me = subparsers.add_parser("me", help="Validate the API key and show the current user.")
    add_identity_args(me)
    me.set_defaults(func=cmd_me)

    products = subparsers.add_parser("products", help="List/search products.")
    add_identity_args(products)
    products.add_argument("--search")
    products.add_argument("--category")
    products.add_argument("--kind", choices=["SIMPLE", "BUNDLE"])
    products.add_argument("--limit", type=int)
    products.set_defaults(func=cmd_products)

    stock = subparsers.add_parser("stock", help="Query stock matrix.")
    add_identity_args(stock)
    stock.set_defaults(func=cmd_stock)

    movements = subparsers.add_parser("movements", help="Query inventory movement history. Planned; requires app API support.")
    add_identity_args(movements)
    movements.add_argument("--product-id")
    movements.add_argument("--action", choices=["INBOUND", "OUTBOUND", "TRANSFER", "ADJUST"])
    movements.add_argument("--from", dest="from_date")
    movements.add_argument("--to", dest="to_date")
    movements.add_argument("--limit", type=int)
    movements.set_defaults(func=cmd_movements)

    forecast = subparsers.add_parser("forecast", help="Query inventory forecast data. Planned; requires app API support.")
    add_identity_args(forecast)
    forecast.add_argument("--product-id")
    forecast.add_argument("--category")
    forecast.add_argument("--days", type=int, default=30)
    forecast.set_defaults(func=cmd_forecast)

    inbound = subparsers.add_parser("inbound", help="Batch inbound simple products from an items JSON file.")
    add_identity_args(inbound)
    inbound.add_argument("--items-file", required=True, help="JSON object with items array, or a raw items array.")
    inbound.set_defaults(func=cmd_inbound)

    outbound = subparsers.add_parser("outbound", help="Batch outbound simple or bundle products from an items JSON file.")
    add_identity_args(outbound)
    outbound.add_argument("--items-file", required=True, help="JSON object with items array, or a raw items array.")
    outbound.set_defaults(func=cmd_outbound)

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
