# search-api skill（GitHub + OpenAlex 检索）

统一搜索 GitHub（仓库/代码/文件）和 OpenAlex（学术论文/DOI/作者）的 AI 技能，Codex 与 Claude Code 共用。

> 基于 [Fablepot-1010/claude-skill-search-api](https://github.com/Fablepot-1010/claude-skill-search-api) 修改：OpenAlex 调用改用 `scripts/openalex_query.py`（curl + Python），解决 Windows PowerShell 5.1 解析 OpenAlex JSON 时报 `duplicated keys` 的问题，并增加自动重试。

## 目录结构

```
search-api/
├── SKILL.md                 # 技能说明与触发规则
├── docs/
│   └── SETUP-zh.md          # 中文配置指南
├── scripts/
│   └── openalex_query.py    # OpenAlex 查询 helper（Python 标准库，无第三方依赖）
└── LICENSE
```

## 安装（Codex 与 Claude Code 共用一份）

1. 把 `search-api` 文件夹放到 Codex 的个人 skills 目录：

```powershell
$dest = Join-Path $env:USERPROFILE ".agents\skills\search-api"
Copy-Item -LiteralPath ".\search-api" -Destination $dest -Recurse -Force
```

2. 让 Claude Code 通过目录联接读取同一份（可选；不想共用就复制一份到 `~/.claude\skills\`）：

```powershell
New-Item -ItemType Junction -Path "$env:USERPROFILE\.claude\skills\search-api" -Target $dest
```

3. 配置环境变量（PowerShell，User 级，设置后重启工具）：

```powershell
[Environment]::SetEnvironmentVariable('GITHUB_PERSONAL_ACCESS_TOKEN', 'ghp_你的token', 'User')
[Environment]::SetEnvironmentVariable('OPENALEX_API_KEY', '你的key', 'User')
```

- GitHub token：https://github.com/settings/tokens （classic，勾选 `repo`）
- OpenAlex Key：https://openalex.org/settings/api （可选，不配走免费 polite pool）

## 使用

在 Codex / Claude Code 里直接说：

- `Search GitHub for BSIM noise MOSFET`
- `Search OpenAlex for transistor`
- `Find the paper by DOI 10.1109/JSSC.2020.3020724`

也可以手动调用 OpenAlex helper：

```powershell
$env:OPENALEX_API_KEY = [Environment]::GetEnvironmentVariable('OPENALEX_API_KEY','User')
python "$env:USERPROFILE\.agents\skills\search-api\scripts\openalex_query.py" works "search=cyclic autocorrelation" "per_page=5"
```

## 安全

- 密钥只放本机环境变量，仓库内不含任何密钥。
- 截图或分享终端画面时注意给 token 打码。
