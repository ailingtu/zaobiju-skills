# 造币局 Skills

造币局（Zaobiju）OpenAPI 的 Claude Code / Codex skill 集合仓库，对接 `https://lingtuzaowu.com/api/v1`。

## Skills

| 目录 | 负责域 |
|---|---|
| `inventory/` | 库存管理：产品查询、库存矩阵、出入库 |
| `customers/` | 客户管理：客户搜索、详情、跟进记录（后端未实现） |

## 认证

所有 API 调用通过 `x-api-key` 头认证。API Key 由用户在 lingtuzaowu.com 个人设置页生成，格式为 `ltzj_xxx`。

```bash
export ZAOBIJU_API_KEY="ltzj_xxx"
```

可选覆盖 Base URL（如本地调试）：

```bash
export ZAOBIJU_BASE_URL="https://lingtuzaowu.com/api/v1"
```

**禁止在任何 skill 目录、脚本或配置文件中硬编码 API Key。禁止提交 API Key 到版本控制。**

## API 通用约定

- **Base URL**: `https://lingtuzaowu.com/api/v1`（可由 `ZAOBIJU_BASE_URL` 覆盖）
- **请求头**: `x-api-key`, `Accept: application/json`，写操作加 `Content-Type: application/json`
- **响应信封**: 所有成功响应为 `{ "ok": true, "data": { ... }, "meta": { "generatedAt": "..." } }`
- **错误码**:
  - `401` — `missing_api_key` / `invalid_api_key` / `revoked_api_key` / `expired_api_key`
  - `403` — `user_disabled` / `insufficient_scope`
  - `404` — 端点未实现或资源不存在
  - `400` / `409` — 业务校验失败（如库存不足、产品类型不支持）
- **错误处理**: 把错误信息直接呈现给用户，不要自动重试

## 脚本规范

- 所有 Python 脚本通过 `shared/scripts/zaobiju_client.py` 发起 HTTP 调用，不要在子 skill 中重复实现 HTTP 逻辑
- 子 skill 脚本通过相对路径引入共享模块：`sys.path.insert(0, <repo_root>/shared/scripts)`
- 脚本从仓库根目录执行：`python3 <skill>/scripts/<script>.py <command>`

## Skill 目录规范

新增业务域 skill 时，按以下结构创建：

```
<skill-name>/
├── SKILL.md           # 必须：skill 元数据（name, description）和工作流
├── agents/
│   └── openai.yaml    # 必须：Codex agent 接口定义
├── references/
│   └── api.md         # 必须：本域涉及的 API 参考
└── scripts/
    └── <name>.py      # 可选：CLI 脚本
```

- SKILL.md 中不再重复认证配置和通用约定，引用本文件即可
- 如果用不到脚本（纯查询型 skill），可省略 `scripts/`
- `shared/` 目录放跨 skill 共用的客户端、工具函数
