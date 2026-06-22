# Zaobiju Customer API Reference

Base URL 及认证约定见仓库根目录 `CLAUDE.md`。

请求头：

```http
x-api-key: ltzj_xxx
Accept: application/json
```

所有接口后端尚未实现，建议预留 scope：`customers:read`

## Planned Customer Endpoints

All customer routes are planned but not currently implemented in the app API.

### GET /customers

Query parameters:

- `search`: optional customer name, phone, or company name search.
- `managerId`: optional manager id.
- `followUp`: optional app-supported follow-up filter.
- `membership`: optional app-supported membership filter.
- `sort`: optional app-supported sort option.
- `limit`: optional result limit.

Return customer rows with id, displayName, phone, manager, companies, benefit summary, activity count, createdAt, and updatedAt.

### GET /customers/{customerId}

Return customer detail with companies, manager, notes, createdBy, createdAt, and updatedAt.

### GET /customers/{customerId}/activities

Query parameters:

- `from`: optional ISO date, inclusive.
- `to`: optional ISO date, inclusive.
- `limit`: optional result limit.

Return follow-up activity rows with id, type, title, content, occurredAt, createdBy, attachment metadata, and benefitResult.

## Error Handling

通用错误码见仓库根目录 `CLAUDE.md`。
