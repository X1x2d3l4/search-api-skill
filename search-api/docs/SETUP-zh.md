# search-api Skill 配置指南

> 这个 skill 用来搜索 GitHub（代码/仓库）和 OpenAlex（学术论文）。
> 首次使用需要配置两个 API，**只需要配一次**。忘了怎么操作就看这份文件。

---

## 一、配置概览

| API | 用途 | 是否需要配置 | 配置项 |
|-----|------|:---:|--------|
| **GitHub** | 搜代码 / 仓库 / 读文件 | ✅ 必须 | `GITHUB_PERSONAL_ACCESS_TOKEN` |
| **OpenAlex** | 搜学术论文 / DOI | ✅ 推荐 | `OPENALEX_API_KEY` |

两个都是**免费**的。

---

## 二、申请 GitHub token（约 2 分钟）

1. 打开 **https://github.com/settings/tokens**
2. 点右上角 **Generate new token** → **Tokens (classic)** → **Generate new token (classic)**
3. Note 填：`claude-code`
4. Expiration 选：**Custom…**（建议 90 天）；Select scopes 勾选：**repo**
5. 点底部 **Generate token**
6. 复制生成的 token（**`ghp_`** 开头），**只显示一次**，关页面就没了
> 说明：classic token 以 `ghp_` 开头；若只搜公开仓库可只勾 `public_repo`，但 **代码搜索 `/search/code` 必须要有 `repo` scope**，否则 401。

---

## 三、申请 OpenAlex API Key（约 30 秒，免费）

1. 打开 **https://openalex.org/** ，注册账号
2. 登录后打开 **https://openalex.org/settings/api**
3. 把页面上的 key 复制下来（看起来是一串随机字符）
4. 用 API key 可以把每日请求配额提高 **10 倍**，还能查看使用量
   > 不申请也能用（"polite pool"），但速率低，搜得慢。

---

## 四、设置环境变量（关键步骤 ⚠️）

> **必须在 PowerShell 里设置**，Git Bash / cmd 都不行。
> 设置后**必须重启 Claude Code** 才会生效。

### 方法 A：在 PowerShell 窗口手动设置（推荐，最稳）

打开 **PowerShell**（不是 Windows PowerShell ISE，就普通的 PowerShell），逐行执行：

```powershell
# GitHub token（换成你自己的）
[Environment]::SetEnvironmentVariable('GITHUB_PERSONAL_ACCESS_TOKEN', 'ghp_你的token', 'User')

# OpenAlex key（换成你自己的）
[Environment]::SetEnvironmentVariable('OPENALEX_API_KEY', '你的key', 'User')
```

执行时无输出 = 成功。执行完**关掉**这个 PowerShell 窗口，重启 Claude Code。

### 方法 B：在当前会话用 `!` 前缀执行

在 Claude Code 的输入框里输入（输出不会经过 AI，比较安全）：
> ⚠️ 注意：用 `!` 前缀执行会把 token 留在 Claude Code 的本地会话记录里；介意的话请用方法 A。

```
! powershell -NoProfile -Command "[Environment]::SetEnvironmentVariable('GITHUB_PERSONAL_ACCESS_TOKEN','ghp_你的token','User');[Environment]::SetEnvironmentVariable('OPENALEX_API_KEY','你的key','User')"
```

然后重启 Claude Code。

---

## 五、验证是否配置成功

重启 Claude Code 后，输入 `/search-api`，AI 会检查环境变量并引导你配置。

也可以自己验证，在 PowerShell 里运行：

```powershell
[Environment]::GetEnvironmentVariable('GITHUB_PERSONAL_ACCESS_TOKEN','User')
[Environment]::GetEnvironmentVariable('OPENALEX_API_KEY','User')
```

- 有输出 = 配置成功 ✅
- 空白 = 没设置上，检查上一步

---

## 六、测试

配置好后，直接让 AI 搜：

- 搜 GitHub：`Search GitHub for BSIM`
- 搜论文：`Search OpenAlex for transistor`

预期返回非零结果数量。

---

## 七、常见问题排查

| 症状 | 原因 | 解决办法 |
|------|------|---------|
| 提示 NOT SET | 环境变量没设置 | 回到第四步，确认在 PowerShell 里设了 `'User'` 作用域 |
| 提示 NOT SET（设过但不行） | 设置后没重启 | **重启 Claude Code**，别只重开终端 |
| GitHub 401 / 401 Unauthorized | token 过期 / 权限不够（代码搜索需要 `repo` scope） | 回 GitHub 重新生成 classic token，勾选 `repo` |
| OpenAlex 401 | key 拼错 / 复制多了空格 | 重新复制 key，注意前后不要有多余字符 |
| 搜索返回 0 结果 | OpenAlex 对专业术语索引不全（MOSFET/BSIM 等） | 换成更宽泛的词，如 MOSFET→transistor，BSIM→SPICE |

---

## 八、备忘：OpenAlex 关键规则

- Key 以 **URL query 参数**传：`&api_key=你的key`（不是请求头！）
- 全文字段搜索用 `search=`（覆盖面最广）
- 精确标题搜索用 `filter=title.search:`
- **实测：`search=` 优先用单个关键词**，多词容易返回 0（可加引号做短语，如 `"transistor noise"`）
- **`sort=cited_by_count:desc` 和 `search=` 不兼容**，会返回 0；排序只能配 `filter=` 用
- "LNA" 在 OpenAlex 里大多是生物学的 Locked Nucleic Acid，搜电路时要用 "low noise amplifier"
