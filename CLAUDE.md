# 造币局 Skills

造币局（Zaobiju）OpenAPI 的 Claude Code / OpenClaw / Codex skill 集合仓库，对接 `https://lingtuzaowu.com/api/v1`。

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

## 多用户认证

### 工作流（每次收到用户消息时必须执行）

收到飞书或微信用户的消息时，按以下流程处理：

**1. 识别用户身份**

从消息上下文中获取发送者 ID：
- 飞书：取消息的 `open_id`（sender_id）
- 微信：取消息的 `FromUserName`

**2. 检查是否已绑定**

```bash
python3 shared/scripts/user_keys.py get --channel feishu --user-id <open_id>
```

- 返回了 API Key → 已绑定，用这个 key 继续业务操作。
- 返回 `No binding found` → 未绑定，回复：

> 请先在 https://lingtuzaowu.com 登录并生成 API Key（个人设置页），然后发「绑定灵途造币局」给我。

**3. 处理绑定请求**

仅当用户发送的消息**精确等于**「绑定灵途造币局」时触发绑定。不要对「绑定」「帮我绑一下」「换 key」等模糊或近似表述做绑定动作；遇到这类消息，引导用户发送准确指令「绑定灵途造币局」。

执行时把用户**原始消息**通过 `--message` 传入，脚本会做精确相等的硬校验，不匹配则拒绝（退出码 2）：

```bash
python3 shared/scripts/user_keys.py bind --channel feishu --user-id <open_id> --message "<用户原始消息>"
```

命令输出绑定链接，直接回复用户：

> 请点击以下链接完成绑定（5 分钟内有效，请勿分享给他人）：  
> {命令输出的链接}

**绝不在聊天中让用户发送 API Key。Key 仅通过网页 HTTPS 传输。**

**4. 处理解绑请求**

仅当用户发送的消息**精确等于**「解绑灵途造币局」时触发解绑。不要对「解绑」「取消绑定」「换 key」等模糊或近似表述做解绑动作；遇到这类消息，引导用户发送准确指令「解绑灵途造币局」。

执行时把用户**原始消息**通过 `--message` 传入，脚本会做精确相等的硬校验，不匹配则拒绝（退出码 2）：

```bash
python3 shared/scripts/user_keys.py unbind --channel feishu --user-id <open_id> --message "<用户原始消息>"
```

回复："已解绑。如需重新绑定，请发「绑定灵途造币局」。"

### 命令参考

```bash
python3 shared/scripts/user_keys.py bind   --channel feishu --user-id <id>
python3 shared/scripts/user_keys.py unbind --channel feishu --user-id <id>
python3 shared/scripts/user_keys.py list
python3 shared/scripts/user_keys.py get    --channel feishu --user-id <id>
```

所有命令均通过后端 API 操作，绑定数据由服务端管理。

### API 接口

| 命令 | 对应接口 | 认证 |
|------|---------|------|
| `bind` | `POST /api/v1/bind-sessions` → 返回 token，生成链接 `{web}/bind?token=xxx` | service key |
| `get` | `GET /api/v1/user-keys?channel=&userId=` | service key |
| `unbind` | `DELETE /api/v1/user-keys?channel=&userId=` | service key |
| `list` | `GET /api/v1/user-keys` | service key |

### 客户端集成

```python
from zaobiju_client import api_key, service_key, request_json

# 按用户查找 key
key = api_key(for_channel="feishu", for_user_id="ou_xxx")

# Bot 自己的 service key（不走用户映射）
key = service_key()
```

不传参的 `api_key()` 直接读 `ZAOBIJU_API_KEY` 环境变量，行为与原来一致。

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

- HTTP 客户端唯一真源是 `shared/scripts/zaobiju_client.py`，不要在子 skill 中重复实现 HTTP 逻辑
- **每个 skill 必须自包含**：客户端以 vendored 拷贝形式放在各 skill 的 `scripts/zaobiju_client.py`。这是为了适配 OpenClaw 等「按单个 skill 目录复制」的安装模型（安装时不会带上 skill 目录之外的 `shared/`）
- 改完 `shared/scripts/zaobiju_client.py` 后，运行 `python3 shared/scripts/sync_vendored.py` 同步到各 skill；`--check` 用于 CI 校验漂移。vendored 拷贝带「请勿手改」横幅，不要直接编辑
- 子 skill 脚本用 `os.path.realpath(__file__)` 把自身 `scripts/` 目录加入 `sys.path`，再 `from zaobiju_client import ...`，因此仓库内、symlink、copy 三种方式执行都能正常 import
- `shared/scripts/user_keys.py` 负责多用户 API Key 绑定管理（bot 在仓库内直接运行 `python3 shared/scripts/user_keys.py`，不随 skill 分发）
- 推荐执行方式：`python3 <skill>/scripts/<script>.py <command>`

## Skill 目录规范

新增业务域 skill 时，按以下结构创建：

```
<skill-name>/
├── SKILL.md           # 必须：skill 元数据（name, description）和工作流
├── agents/
│   └── openai.yaml    # 必须：Codex agent 接口定义
├── references/
│   └── api.md         # 必须：本域涉及的 API 参考
└── scripts/           # 可选：CLI 脚本
    ├── <name>.py      # 业务脚本
    └── zaobiju_client.py   # vendored，由 sync_vendored.py 生成，请勿手改
```

- SKILL.md 中不再重复认证配置和通用约定，引用本文件即可
- 如果用不到脚本（纯查询型 skill），可省略 `scripts/`
- 新 skill 若需调用 API：把名字加入 `shared/scripts/sync_vendored.py` 的 `_SKILLS`，再运行同步生成 vendored 客户端
- `shared/` 目录放唯一真源客户端、同步脚本与 bot 级工具
