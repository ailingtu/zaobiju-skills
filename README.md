# 造币局 Skills

[English](README.en.md)

造币局（Zaobiju）是灵途的产品库存与客户管理系统。本仓库提供对接其 OpenAPI 的 Claude Code / OpenClaw / Codex 技能集合，让你在 AI 编码助手中直接管理库存和客户。

| | |
|---|---|
| 官网 | [lingtuzaowu.com](https://lingtuzaowu.com) |
| 体验环境 | [demo.lingtuzaowu.com](https://demo.lingtuzaowu.com) |
| 本地部署 | 联系微信 yh8000m |

## Skills

| Skill | 用途 | 状态 |
|---|---|---|
| `inventory` | 产品查询、库存矩阵、出入库 | 可用 |
| `customers` | 客户搜索、详情、跟进记录 | 后端未实现 |

## 快速开始

### 1. 安装

```bash
git clone https://github.com/ailingtu/zaobiju-skills.git
cd zaobiju-skills
./setup.sh
```

`setup.sh` 自动检测已安装的平台（Claude Code / OpenClaw / Codex）并按正确方式安装。

### 2. 配置 API Key

**单用户模式**：在 `~/.zshrc` 或 `~/.bashrc` 中添加：

```bash
export ZAOBIJU_API_KEY="ltzj_xxx"
```

Key 在造币局后台「个人设置」页生成。

**多用户 bot 模式**（飞书 / 微信）：无需 service key，用户通过网页登录绑定。详见 [CLAUDE.md](CLAUDE.md) 的「多用户认证」章节。

> API Key **禁止**写入 skill 目录或提交到版本控制。

### 3. 验证

```bash
python3 inventory/scripts/inventory.py me
# 返回当前用户信息即表示配置成功
```

在 Claude Code 中输入 `/`，应能看到 `inventory` 和 `customers` 两个 skill。

## 使用示例

在 AI 助手中直接对话即可触发 skill：

- "帮我查一下库存里有哪些成品"
- "搜索客户名称包含「科技」的公司"
- "把 50 支签字笔入库到深圳仓，成本 12.3 元/支"

多用户模式下手动指定身份：

```bash
python3 inventory/scripts/inventory.py stock --channel feishu --user-id ou_xxx
```

## 目录结构

```
zaobiju-skills/
├── inventory/          # 库存管理 skill（自包含）
├── customers/          # 客户管理 skill（自包含）
├── shared/scripts/     # 共享源 + 同步工具
├── setup.sh            # 安装脚本
└── CLAUDE.md           # 项目约定（认证、API 规范、多用户工作流）
```

每个 skill 自包含——公共 HTTP 客户端通过 `sync_vendored.py` 同步到各 skill 的 `scripts/` 目录，适配 OpenClaw 等按单目录分发的安装模型。

## 开发

新增 skill 参考 [CLAUDE.md](CLAUDE.md) 的「Skill 目录规范」。改动 `shared/scripts/zaobiju_client.py` 后运行同步：

```bash
python3 shared/scripts/sync_vendored.py
```

脚本仅使用 Python 标准库，无需 pip 安装依赖。

## License

MIT
