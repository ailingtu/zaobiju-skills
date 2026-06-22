# Zaobiju Inventory API Reference

Base URL 及认证约定见仓库根目录 `CLAUDE.md`。

请求头：

```http
x-api-key: ltzj_xxx
Accept: application/json
```

## Implemented Inventory Endpoints

### GET /inventory/products

Query parameters:

- `search`: optional product name, SKU, or keyword search term.
- `category`: optional category.
- `kind`: optional `SIMPLE` or `BUNDLE`.

Example:

```bash
curl --location --request GET "https://lingtuzaowu.com/api/v1/inventory/products?search=杯&kind=SIMPLE" \
  --header "x-api-key: ltzj_xxx"
```

Response shape:

```json
{
  "ok": true,
  "data": {
    "products": [
      {
        "id": "prod_123",
        "spuId": "spu_001",
        "spu": {
          "id": "spu_001",
          "spuCode": "CUP",
          "name": "随行杯"
        },
        "sku": "CUP-BLACK-001",
        "name": "黑色随行杯",
        "category": "成品",
        "unit": "个",
        "referencePrice": "39.90",
        "kind": "SIMPLE",
        "status": "ON_SALE",
        "color": "黑色",
        "specification": "500ml",
        "remark": null,
        "totalQuantity": 120,
        "bundleSellable": null,
        "stocks": [
          {
            "id": "stock_001",
            "locationId": "loc_sz",
            "locationName": "深圳仓",
            "quantity": 120
          }
        ],
        "components": [],
        "createdAt": "2026-06-21T08:30:00.000Z",
        "updatedAt": "2026-06-21T08:30:00.000Z"
      }
    ],
    "count": 1
  },
  "meta": {
    "generatedAt": "2026-06-21T08:30:00.000Z"
  }
}
```

### GET /inventory/stock

Query parameters:

None currently supported.

Example:

```bash
curl --location --request GET "https://lingtuzaowu.com/api/v1/inventory/stock" \
  --header "x-api-key: ltzj_xxx"
```

Response shape:

```json
{
  "ok": true,
  "data": {
    "locations": [
      {
        "id": "loc_sz",
        "name": "深圳仓"
      }
    ],
    "simpleProducts": [
      {
        "productId": "prod_123",
        "sku": "CUP-BLACK-001",
        "name": "黑色随行杯",
        "unit": "个",
        "category": "成品",
        "kind": "SIMPLE",
        "totalQuantity": 120,
        "stocks": [
          {
            "locationId": "loc_sz",
            "locationName": "深圳仓",
            "quantity": 120
          }
        ]
      }
    ],
    "bundleProducts": [
      {
        "productId": "bundle_001",
        "sku": "GIFT-001",
        "name": "礼盒套装",
        "unit": "套",
        "category": "成品",
        "kind": "BUNDLE",
        "totalSellable": 20,
        "perLocationSellable": [
          {
            "locationId": "loc_sz",
            "locationName": "深圳仓",
            "sellable": 20
          }
        ],
        "components": [
          {
            "componentProductId": "prod_123",
            "componentSku": "CUP-BLACK-001",
            "componentName": "黑色随行杯",
            "componentUnit": "个",
            "quantityPerBundle": 1,
            "stocks": [
              {
                "locationId": "loc_sz",
                "locationName": "深圳仓",
                "quantity": 120
              }
            ]
          }
        ]
      }
    ]
  },
  "meta": {
    "generatedAt": "2026-06-21T08:30:00.000Z"
  }
}
```

### POST /inventory/inbound

Batch inbound simple products. One request supports 1 to 50 items and runs in one transaction.

Request body:

- `items`: required array.
- `items[].productId`: required simple product id.
- `items[].toLocationId`: required target location id.
- `items[].quantity`: required positive integer, 1 to 1000000.
- `items[].unitCost`: required decimal string or number, at most two decimal places.
- `items[].supplierId`: optional supplier id.
- `items[].businessRef`: optional external business reference, max 128 chars.
- `items[].remark`: optional remark, max 500 chars.

Example:

```bash
curl --location --request POST "https://lingtuzaowu.com/api/v1/inventory/inbound" \
  --header "content-type: application/json" \
  --header "x-api-key: ltzj_xxx" \
  --data-raw '{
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
  }'
```

Response shape:

```json
{
  "ok": true,
  "data": {
    "itemCount": 1,
    "totalQuantity": 50,
    "movements": [
      {
        "index": 0,
        "movementId": "mov_123",
        "productId": "prod_123",
        "quantity": 50,
        "businessRef": "PO-20260621-001",
        "occurredAt": "2026-06-21T08:30:00.000Z"
      }
    ]
  },
  "meta": {
    "generatedAt": "2026-06-21T08:30:00.000Z"
  }
}
```

### POST /inventory/outbound

Batch outbound simple or bundle products. One request supports 1 to 50 items and runs in one transaction. Bundle outbound deducts component product stock from the requested location.

Request body:

- `items`: required array.
- `items[].productId`: required simple or bundle product id.
- `items[].fromLocationId`: required source location id.
- `items[].quantity`: required positive integer, 1 to 1000000.
- `items[].businessRef`: optional external business reference, max 128 chars.
- `items[].remark`: optional remark, max 500 chars.

Example:

```bash
curl --location --request POST "https://lingtuzaowu.com/api/v1/inventory/outbound" \
  --header "content-type: application/json" \
  --header "x-api-key: ltzj_xxx" \
  --data-raw '{
    "items": [
      {
        "productId": "prod_123",
        "fromLocationId": "loc_sz",
        "quantity": 5,
        "businessRef": "SO-20260621-008"
      },
      {
        "productId": "bundle_001",
        "fromLocationId": "loc_sz",
        "quantity": 2,
        "businessRef": "SO-20260621-009",
        "remark": "OpenAPI 组合出库"
      }
    ]
  }'
```

Response shape:

```json
{
  "ok": true,
  "data": {
    "itemCount": 2,
    "totalQuantity": 7,
    "results": [
      {
        "index": 0,
        "productKind": "SIMPLE",
        "productId": "prod_123",
        "movementId": "mov_201",
        "quantity": 5,
        "businessRef": "SO-20260621-008",
        "occurredAt": "2026-06-21T08:30:00.000Z"
      },
      {
        "index": 1,
        "productKind": "BUNDLE",
        "bundleProductId": "bundle_001",
        "movements": [
          {
            "movementId": "mov_202",
            "componentProductId": "prod_456",
            "quantity": 2,
            "businessRef": "SO-20260621-009",
            "occurredAt": "2026-06-21T08:30:00.000Z"
          }
        ]
      }
    ]
  },
  "meta": {
    "generatedAt": "2026-06-21T08:30:00.000Z"
  }
}
```

## Planned Inventory Endpoints

These commands exist in the skill script for forward compatibility, but the app API route is not currently present.

Recommended future scope:

```text
inventory:read
```

### GET /inventory/movements

Query parameters:

- `productId`: optional product id.
- `action`: optional `INBOUND`, `OUTBOUND`, `TRANSFER`, or `ADJUST`.
- `from`: optional ISO date, inclusive.
- `to`: optional ISO date, inclusive.
- `limit`: optional result limit.

Return movement rows with product, action, quantity, locations, supplier, operator, remark, and occurredAt.

### GET /inventory/forecast

Query parameters:

- `days`: optional forecast window, default 30.
- `productId`: optional product id.
- `category`: optional category.

Recommended response should include current stock, recent outbound average, estimated days of cover, reorder suggestion, and data window used.

## Error Handling

通用错误码见仓库根目录 `CLAUDE.md`。库存域特有错误：

- `404 product_not_found` — 产品不存在或已删除
- `404 supplier_not_found` — 供应商不存在
- `400 unsupported_product_kind` — 入库请求了组合产品
- `400 bundle_has_no_components` — 组合产品缺少组件定义
- `409 insufficient_stock` — 出库库存不足
- `409 insufficient_component_stock` — 组合产品组件库存不足
