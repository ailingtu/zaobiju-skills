---
name: inventory
description: 造币局库存管理。通过 lingtuzaowu.com/api/v1 调用造币局 OpenAPI；当用户要求验证 API Key、查询库存产品、查询库存矩阵、批量普通产品入库，或批量普通/组合产品出库时使用。库存流水、库存预测仍属于待后端补齐能力。
version: 0.2.0
user-invocable: true
allowed-tools: Bash, Read, Write
---

# 造币局 库存管理

## Overview

Use this skill when you need to call inventory-related Zaobiju API endpoints at `https://lingtuzaowu.com/api/v1`.

Current implemented capabilities:

- Validate the current user's API key with `GET /me`.
- Query inventory products with `GET /inventory/products`.
- Query the full stock matrix with `GET /inventory/stock`.
- Batch inbound simple products with `POST /inventory/inbound`.
- Batch outbound simple or bundle products with `POST /inventory/outbound`.

Planned but not currently implemented in the app API:

- Inventory movements: `GET /inventory/movements`.
- Inventory forecast/risk: `GET /inventory/forecast`.
- Inventory locations: `GET /inventory/locations`.

Read `references/api.md` before changing endpoint paths, scopes, response fields, or command behavior. Use `scripts/inventory.py` for deterministic API calls.

认证配置和 API 通用约定见仓库根目录 `CLAUDE.md`。

## Workflow

1. Classify the request.
   - Identity/API-key validation: call `me`.
   - Inventory product lookup: call `products`.
   - Inventory stock lookup: call `stock`.
   - Batch simple-product inbound: prepare an items JSON file, confirm the items with the user, then call `inbound --items-file`.
   - Batch simple/bundle outbound: prepare an items JSON file, confirm the items with the user, then call `outbound --items-file`.
2. Treat inbound and outbound as destructive inventory writes. Before calling either write command, summarize product IDs, location IDs, quantities, business refs, and remarks, then wait for explicit user confirmation.
3. Do not perform transfer, adjustment, product creation, or product deletion. These are not supported by this skill.
4. If an endpoint returns `404` or `insufficient_scope`, surface that directly and mention the likely missing app API endpoint or API-key scope mismatch.
5. Return concise results with the command and query/body source used, so the data source is clear.

## Script Usage

Validate API key:

```bash
python3 scripts/inventory.py me
python3 scripts/inventory.py me --channel feishu --user-id <open_id>
```

Inventory:

```bash
python3 scripts/inventory.py products --search "笔" --category "成品"
python3 scripts/inventory.py stock
python3 scripts/inventory.py stock --channel feishu --user-id <open_id>
```

Batch inbound and outbound use JSON files. The file may be either `{"items": [...]}` or a raw item array.

Inbound example:

```json
{
  "items": [
    {
      "productId": "prod_123",
      "toLocationId": "loc_sz",
      "quantity": 50,
      "unitCost": "12.30",
      "supplierId": "supplier_001",
      "businessRef": "PO-20260621-001",
      "remark": "OpenAPI 入库"
    }
  ]
}
```

```bash
python3 scripts/inventory.py inbound --items-file /tmp/zaobiju-inbound.json
python3 scripts/inventory.py inbound --items-file /tmp/zaobiju-inbound.json --channel feishu --user-id <open_id>
```

Outbound example:

```json
{
  "items": [
    {
      "productId": "prod_123",
      "fromLocationId": "loc_sz",
      "quantity": 5,
      "businessRef": "SO-20260621-008",
      "remark": "OpenAPI 出库"
    }
  ]
}
```

```bash
python3 scripts/inventory.py outbound --items-file /tmp/zaobiju-outbound.json
python3 scripts/inventory.py outbound --items-file /tmp/zaobiju-outbound.json --channel feishu --user-id <open_id>
```

Planned commands that require app API support before production use:

```bash
python3 scripts/inventory.py movements --from 2026-06-01 --to 2026-06-21
python3 scripts/inventory.py forecast --days 30
```

## Current API Status

已实现：

- `GET /api/v1/me`
- `GET /api/v1/inventory/products`
- `GET /api/v1/inventory/stock`
- `POST /api/v1/inventory/inbound`
- `POST /api/v1/inventory/outbound`

后端待补齐：

- `GET /api/v1/inventory/movements`
- `GET /api/v1/inventory/forecast`
- `GET /api/v1/inventory/locations`
