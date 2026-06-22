# 造币局 Skills

对接 [lingtuzaowu.com](https://lingtuzaowu.com) OpenAPI 的 Claude Code / OpenClaw / Codex 技能集合。

## 已包含的 Skills

| Skill | 用途 | 状态 |
|---|---|---|
| `inventory` | 库存管理：产品查询、库存矩阵、出入库 | 可用 |
| `customers` | 客户管理：搜索、详情、跟进记录 | 待后端补齐 |

## 前置条件

- **Python 3.9+**（脚本仅使用标准库，无需 pip 安装）
- **造币局 API Key**：在 [lingtuzaowu.com 个人设置](https://lingtuzaowu.com) 页生成，格式为 `ltzj_xxx`

## 快速安装

### Claude Code

```bash
# 克隆仓库
git clone git@github.com:ailingtu/zaobiju-skills.git

# 安装到 Claude Code（符号链接方式）
./setup.sh

# 或手动安装
mkdir -p ~/.claude/skills
ln -s "$(pwd)/zaobiju-skills/inventory" ~/.claude/skills/inventory
ln -s "$(pwd)/zaobiju-skills/customers" ~/.claude/skills/customers
```

### OpenClaw

OpenClaw 按「单个 skill 目录」安装，每个 skill 已自包含（vendored 了共享客户端），逐个安装即可：

```bash
# 克隆后从本地目录安装（--global 装入共享 skills 目录）
git clone git@github.com:ailingtu/zaobiju-skills.git
openclaw skills install ./zaobiju-skills/inventory --global
openclaw skills install ./zaobiju-skills/customers --global

# 或手动安装
cp -r inventory ~/.openclaw/skills/inventory
cp -r customers ~/.openclaw/skills/customers
```

### Codex

```bash
mkdir -p ~/.agents/skills
ln -s "$(pwd)/zaobiju-skills/inventory" ~/.agents/skills/inventory
ln -s "$(pwd)/zaobiju-skills/customers" ~/.agents/skills/customers
```

## 配置 API Key

```bash
# 在 shell 配置文件（~/.zshrc / ~/.bashrc）中添加：
export ZAOBIJU_API_KEY="ltzj_xxx"

# 可选：覆盖 Base URL（本地调试用）
export ZAOBIJU_BASE_URL="http://localhost:8080/api/v1"
```

API Key **禁止**写入任何 skill 目录、脚本或提交到版本控制。

## 多用户绑定（飞书 / 微信）

当 bot 通过飞书或微信接收用户消息时，使用 `shared/scripts/user_keys.py` 管理用户 API Key 绑定，无需让用户手动发送 Key。用户触发指令为精确匹配：绑定发「绑定灵途造币局」，解绑发「解绑灵途造币局」，不接受模糊或近似表述。

```bash
# 查询用户绑定
python3 shared/scripts/user_keys.py get --channel feishu --user-id <open_id>

# 生成绑定链接
python3 shared/scripts/user_keys.py bind --channel feishu --user-id <open_id>

# 解除绑定
python3 shared/scripts/user_keys.py unbind --channel feishu --user-id <open_id>
```

详细工作流见 `CLAUDE.md` 中的「多用户认证」章节。

## 验证安装

在 Claude Code 会话中输入 `/`，应能看到 `inventory` 和 `customers` 两个 skill。

或直接测试脚本：

```bash
cd zaobiju-skills
python3 inventory/scripts/inventory.py me
# 应返回当前用户信息
```

## 目录结构

```
zaobiju-skills/
├── inventory/             # 库存管理 skill（自包含）
│   ├── SKILL.md           # Skill 定义（触发规则、工作流）
│   ├── agents/            # Codex agent 接口
│   ├── references/        # API 参考文档
│   └── scripts/
│       ├── inventory.py        # CLI 脚本
│       └── zaobiju_client.py   # vendored，自动同步，请勿手改
├── customers/             # 客户管理 skill（自包含）
│   ├── SKILL.md
│   ├── agents/
│   ├── references/
│   └── scripts/
│       ├── customers.py
│       └── zaobiju_client.py   # vendored，自动同步，请勿手改
├── shared/                # 共享源 + bot 级工具
│   └── scripts/
│       ├── zaobiju_client.py   # HTTP 客户端唯一真源（vendored 拷贝的来源）
│       ├── user_keys.py        # 用户 API Key 绑定管理（bot 在仓库内直接运行）
│       └── sync_vendored.py    # 把 zaobiju_client.py 同步到各 skill
├── setup.sh               # 安装脚本（Claude Code / Codex）
└── CLAUDE.md              # 项目约定（认证、API 规范、多用户工作流）
```

## 开发

- 新增业务域 skill 时参考 `CLAUDE.md` 中的「Skill 目录规范」章节。
- 改动 `shared/scripts/zaobiju_client.py` 后，运行 `python3 shared/scripts/sync_vendored.py` 把更新同步到各 skill；CI 可用 `--check` 校验是否漂移。

## License

MIT
