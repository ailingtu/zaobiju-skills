# 造币局 Skills

造币局（Zaobiju）OpenAPI 的 Claude Code / OpenClaw / Codex skill 集合仓库，对接用户配置的造币局后台 API。

## Skills

| 目录 | 负责域 |
|---|---|
| `inventory/` | 库存管理：产品查询、库存矩阵、出入库 |
| `customers/` | 客户管理：客户搜索、详情、跟进记录（后端未实现） |

## 认证

所有业务 API 调用通过 `x-api-key` 头认证。API Key 格式为 `ltzj_xxx`。

单用户直连模式可用环境变量：

```bash
export ZAOBIJU_API_KEY="ltzj_xxx"
export ZAOBIJU_BASE_URL="https://your-zaobiju.example.com/api/v1"  # 可选，本地调试用
```

多用户 bot 模式不使用 service key。绑定时 skills 生成不可猜的 `handoverToken` 并放入绑定链接；用户网页登录确认后，主站开放 5 分钟的一次性 key 取回窗口，取回时必须同时提交 `channel`、`userId` 和 `handoverToken`。skills 取回后把用户 key 保存到本机 `~/.zaobiju-skills/config.json`，后续业务请求直接用该用户 key。

**禁止把 API Key 写入 skill 目录、脚本或提交到版本控制。**

## 多用户认证

### 工作流（每次收到用户消息时必须执行）

收到飞书或微信用户的消息时，按以下流程处理：

**1. 识别用户身份**

从消息上下文中获取发送者 ID：
- 飞书：取消息的 `open_id`（sender_id）
- 微信：取消息的 `FromUserName`

**2. 确认后台地址**

一个 skill 实例只绑定一个后台地址。第一次没有地址时，询问用户：

> 请发送你的造币局后台登录链接，例如 https://your-zaobiju.example.com

拿到链接后保存：

```bash
python3 shared/scripts/user_keys.py site set --site-url https://your-zaobiju.example.com
```

**3. 检查是否已绑定**

```bash
python3 shared/scripts/user_keys.py get --channel feishu --user-id <open_id>
```

- 返回了 API Key → 已绑定，本地已保存，用这个 key 继续业务操作。
- 返回 `binding_not_found` / `binding_window_expired` / `No binding found` → 未绑定或取回窗口过期，引导用户发送「绑定灵途造币局」。

**4. 处理绑定请求**

仅当用户发送的消息**精确等于**「绑定灵途造币局」时触发绑定。不要对「绑定」「帮我绑一下」「换 key」等模糊或近似表述做绑定动作；遇到这类消息，引导用户发送准确指令「绑定灵途造币局」。

执行时把用户**原始消息**通过 `--message` 传入，脚本会做精确相等的硬校验，不匹配则拒绝（退出码 2）：

```bash
python3 shared/scripts/user_keys.py bind --channel feishu --user-id <open_id> --remark "<备注>" --message "<用户原始消息>"
```

命令输出绑定链接，格式为已 URL 编码的完整链接：

```text
{siteUrl}/binduser?platform=feishu&userid=<open_id>&handoverToken=<随机token>&remark=<URL编码后的备注>
```

直接回复用户时必须遵守：

- 原样使用命令输出的链接，不要解码、重排、缩短或改写 query 参数。
- 不要使用 Markdown 链接格式 `[文本](URL)`，避免聊天客户端截断中文 query。
- 把完整链接放进 `text` 代码块，方便用户复制到浏览器打开。

回复格式：

````markdown
请复制下面完整链接到浏览器打开，登录后台后确认绑定。确认后 5 分钟内回到聊天窗口继续操作：

```text
{命令输出的链接}
```
````

**绝不在聊天中让用户发送 API Key。Key 只通过主站登录态和后端一次性取回接口流转。**

**5. 处理解绑请求**

仅当用户发送的消息**精确等于**「解绑灵途造币局」时触发解绑。不要对「解绑」「取消绑定」「换 key」等模糊或近似表述做解绑动作；遇到这类消息，引导用户发送准确指令「解绑灵途造币局」。

```bash
python3 shared/scripts/user_keys.py unbind --channel feishu --user-id <open_id> --message "<用户原始消息>"
```

这只删除本地保存的用户 key。回复："已解绑。如需重新绑定，请发「绑定灵途造币局」。"

### 命令参考

```bash
python3 shared/scripts/user_keys.py site set --site-url https://your-zaobiju.example.com
python3 shared/scripts/user_keys.py site get
python3 shared/scripts/user_keys.py bind   --channel feishu --user-id <id> --remark "<备注>"
python3 shared/scripts/user_keys.py get    --channel feishu --user-id <id>
python3 shared/scripts/user_keys.py unbind --channel feishu --user-id <id>
python3 shared/scripts/user_keys.py list
```

### API 接口

| 操作 | 接口 | 认证 |
|------|------|------|
| 网页绑定 | `GET /binduser?userid=&platform=&handoverToken=&remark=` | 主站登录态 |
| 一次性取回 key | `GET /api/v1/user-keys?channel=&userId=&handoverToken=` | 无 service key，5 分钟内取一次即失效 |
| 业务 API | 例如 `GET /api/v1/inventory/stock` | 用户自己的 `x-api-key` |

### 客户端集成

```python
from zaobiju_client import api_key, request_json

key = api_key(for_channel="feishu", for_user_id="ou_xxx")
```

不传参的 `api_key()` 直接读 `ZAOBIJU_API_KEY` 环境变量，行为与原来一致。

## API 通用约定

- **Base URL**: 由 `ZAOBIJU_BASE_URL` 或已配置的 `siteUrl + /api/v1` 决定。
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
