---
name: customers
description: 造币局客户管理。通过 lingtuzaowu.com/api/v1 查询和管理客户信息；当用户需要搜索客户、查看客户详情或跟进活动记录时使用。所有客户接口目前仍属于待后端补齐能力。
version: 0.2.0
user-invocable: true
allowed-tools: Bash, Read
---

# 造币局 客户管理

## Overview

Use this skill when you need to call customer-related Zaobiju API endpoints at `https://lingtuzaowu.com/api/v1`.

All customer endpoints are currently planned but not yet implemented in the app API:

- `GET /customers` — list/search customers.
- `GET /customers/{customerId}` — customer detail.
- `GET /customers/{customerId}/activities` — follow-up activity records.

Read `references/api.md` before changing endpoint paths, scopes, response fields, or command behavior. Use `scripts/customers.py` for deterministic API calls.

认证配置和 API 通用约定见仓库根目录 `CLAUDE.md`。

## Workflow

1. Classify the request.
   - Customer search: call `list --search "关键词"`.
   - Customer detail: call `detail --customer-id <id>`.
   - Activity history: call `activities --customer-id <id>`.
2. Since all customer endpoints are currently planned, expect `404` responses. Surface this directly to the user and note that the app API has not yet implemented these routes.
3. Return concise results with the command and query source used.

## Script Usage

Search customers:

```bash
python3 scripts/customers.py list --search "公司名"
python3 scripts/customers.py list --search "公司名" --channel feishu --user-id <open_id>
```

Customer detail:

```bash
python3 scripts/customers.py detail --customer-id "customer_id"
python3 scripts/customers.py detail --customer-id "customer_id" --channel feishu --user-id <open_id>
```

Activity history:

```bash
python3 scripts/customers.py activities --customer-id "customer_id" --from 2026-01-01 --to 2026-06-21
python3 scripts/customers.py activities --customer-id "customer_id" --channel feishu --user-id <open_id>
```

Filter options for `list`:

```bash
python3 scripts/customers.py list --search "公司名" --follow-up stale --membership vip --sort recent
```

## Current API Status

Customer endpoints are **not yet implemented** in `app.lingtuzaowu`. All commands will return `404` until the following routes are added:

- `GET /api/v1/customers`
- `GET /api/v1/customers/{customerId}`
- `GET /api/v1/customers/{customerId}/activities`

Recommended future scope:

```text
customers:read
```
