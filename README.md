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
git clone https://github.com/<your-org>/zaobiju-skills.git

# 安装到 Claude Code（符号链接方式）
./setup.sh

# 或手动安装
mkdir -p ~/.claude/skills
ln -s "$(pwd)/zaobiju-skills/inventory" ~/.claude/skills/inventory
ln -s "$(pwd)/zaobiju-skills/customers" ~/.claude/skills/customers
```

### OpenClaw

```bash
# 通过 outclaw CLI
outclaw install github:<your-org>/zaobiju-skills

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
├── inventory/             # 库存管理 skill
│   ├── SKILL.md           # Skill 定义（触发规则、工作流）
│   ├── agents/            # Codex agent 接口
│   ├── references/        # API 参考文档
│   └── scripts/           # CLI 脚本
├── customers/             # 客户管理 skill
│   ├── SKILL.md
│   ├── agents/
│   ├── references/
│   └── scripts/
├── shared/                # 跨 skill 共享模块
│   └── scripts/
│       └── zaobiju_client.py   # HTTP 客户端
├── setup.sh               # 安装脚本
└── CLAUDE.md              # 项目约定（认证、API 规范）
```

## 开发

新增业务域 skill 时参考 `CLAUDE.md` 中的「Skill 目录规范」章节。

## License

MIT
