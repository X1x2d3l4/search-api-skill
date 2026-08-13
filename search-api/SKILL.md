---
name: search-api
description: Search GitHub repositories/code and OpenAlex academic papers via their APIs. Triggers when user asks to search GitHub, search papers/literature, find academic references, or look up open-source code.
---

# Search API — GitHub + OpenAlex

This skill provides unified access to two sources:
- **GitHub**: code, repositories, model cards, SPICE netlists
- **OpenAlex**: academic papers, citations, DOIs (free, no auth required for polite pool)

---

## On First Use: Setup

If either API is not configured, guide the user through these steps in order.

### GitHub Setup

1. Create a **classic** token at https://github.com/settings/tokens (Generate new token (classic) → select `repo` scope; code search requires this scope)
2. In PowerShell: `[Environment]::SetEnvironmentVariable('GITHUB_PERSONAL_ACCESS_TOKEN', 'ghp_YOUR_TOKEN', 'User')`
3. Restart Claude Code
4. Test: ask "Search GitHub for BSIM"

### OpenAlex Setup

OpenAlex is free. Two access tiers:
- **Polite Pool** (no key): add `mailto:your@email.com` to API requests → 10x rate limit
- **API Key** (recommended, no cost): apply at https://openalex.org/ → get key

For API Key, set in PowerShell:
```powershell
[Environment]::SetEnvironmentVariable('OPENALEX_API_KEY', 'YOUR_KEY', 'User')
```

Then restart Claude Code. Test: ask "Search OpenAlex for transistor noise"

---

## GitHub API Reference

Token source: `GITHUB_PERSONAL_ACCESS_TOKEN` (User-level env var)

### Search Repositories

```powershell
powershell.exe -Command '
$t=[Environment]::GetEnvironmentVariable("GITHUB_PERSONAL_ACCESS_TOKEN","User")
$h=@{Authorization="Bearer $t"}
$r=Invoke-RestMethod -Uri "https://api.github.com/search/repositories?q=<QUERY>&per_page=<N>&sort=stars" -Headers $h
Write-Host "Total: $($r.total_count)"
foreach($i in $r.items){Write-Host "  [$($i.stargazers_count)*] $($i.full_name) - $($i.description)"}
'
```

### Search Code

```powershell
powershell.exe -Command '
$t=[Environment]::GetEnvironmentVariable("GITHUB_PERSONAL_ACCESS_TOKEN","User")
$h=@{Authorization="Bearer $t"}
$r=Invoke-RestMethod -Uri "https://api.github.com/search/code?q=<QUERY>&per_page=<N>" -Headers $h
Write-Host "Total: $($r.total_count)"
foreach($i in $r.items){Write-Host "  $($i.repository.full_name)/$($i.path)"}
'
```

### Get Repo Details

```powershell
powershell.exe -Command '
$t=[Environment]::GetEnvironmentVariable("GITHUB_PERSONAL_ACCESS_TOKEN","User")
$h=@{Authorization="Bearer $t"}
$r=Invoke-RestMethod -Uri "https://api.github.com/repos/<OWNER>/<REPO>" -Headers $h
Write-Host "Description: $($r.description) | Stars: $($r.stargazers_count)"
Write-Host "Topics: $($r.topics -join ', ') | Updated: $($r.updated_at)"
Write-Host "URL: $($r.html_url)"
'
```

### Read File Contents

```powershell
powershell.exe -Command '
$t=[Environment]::GetEnvironmentVariable("GITHUB_PERSONAL_ACCESS_TOKEN","User")
$h=@{Authorization="Bearer $t"}
$m=Invoke-RestMethod -Uri "https://api.github.com/repos/<OWNER>/<REPO>/contents/<PATH>" -Headers $h
$content=[System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String($m.content))
Write-Host $content
'
```

### List Directory

```powershell
powershell.exe -Command '
$t=[Environment]::GetEnvironmentVariable("GITHUB_PERSONAL_ACCESS_TOKEN","User")
$h=@{Authorization="Bearer $t"}
$c=Invoke-RestMethod -Uri "https://api.github.com/repos/<OWNER>/<REPO>/contents/<PATH>" -Headers $h
foreach($f in $c){Write-Host "  $($f.name) ($($f.type))"}
'
```

---

## OpenAlex API Reference

Token: `OPENALEX_API_KEY` (User-level env var)
Base URL: `https://api.openalex.org`
Auth: pass `api_key=$key` as **query parameter** (NOT Bearer header!)
No auth = polite pool (slower, no key needed).

> **Windows PowerShell 5.1 注意：** 不要用 `Invoke-RestMethod` 解析 OpenAlex 响应（`ConvertFrom-Json` 会把 `The`/`the` 这类大小写不同的键当成重复键报错）。统一用 helper 脚本 `scripts/openalex_query.py`（curl + Python 解析，跨机器稳定）。

### 通用模板（Search Papers，全文搜索）

用 `search=` 做标题/摘要/全文搜索，覆盖面最广，优先使用：

```powershell
$key=[Environment]::GetEnvironmentVariable("OPENALEX_API_KEY","User")
$env:OPENALEX_API_KEY=$key
python "<本skill目录>/scripts/openalex_query.py" works "search=<QUERY>" "per_page=<N>"
```

**Note:** `sort=cited_by_count:desc` 与 `search=` 不兼容（会返回 0 条）。用 `search=` 时不要加 sort，默认按相关度排序。

### 其他端点

- **按标题精确搜索**（`filter=title.search:`，可用 sort）：

```powershell
python "<本skill目录>/scripts/openalex_query.py" works "filter=title.search:<QUERY>" "sort=cited_by_count:desc" "per_page=<N>"
```

- **按作者搜索**：

```powershell
python "<本skill目录>/scripts/openalex_query.py" authors "filter=display_name.search:<AUTHOR_NAME>" "per_page=5"
```

- **按 DOI 查论文**：

```powershell
python "<本skill目录>/scripts/openalex_query.py" "works/https://doi.org/<DOI>"
```

- **自动补全（typeahead）**：

```powershell
python "<本skill目录>/scripts/openalex_query.py" "autocomplete/works" "q=<QUERY>"
```

## Rules

### General
- Always retrieve tokens via `[Environment]::GetEnvironmentVariable` — never hardcode
- Use `per_page=5` as default, max 10
- Don't search both APIs unless the user explicitly asks for both
- If a search returns 0 results, suggest broader terms and retry

### GitHub-specific
- Sort by stars for relevance: `&sort=stars`
- Query spaces → `+`: `BSIM+noise+MOSFET`
- URL-encode special characters (Chinese, `&`, `,`, spaces) in query strings before building the URL
- For code search, use `filename:` filter when user knows target file type
- Code search requires an authenticated token with `repo` scope (classic) or `Contents: Read` (fine-grained); otherwise the API returns 401
- Rate limit: 5000 req/hr (authenticated)

### OpenAlex-specific
- **Auth**: pass `api_key=$key` as URL query parameter, NOT as Bearer header
- **Search priority**: `search=` (full-text, broadest) > `filter=title_and_abstract.search:` > `filter=title.search:` (title only)
- `search=` covers 4-5x more results than `filter=title.search:`
- Multi-word queries: use `+` separator
- Sort by citations: `&sort=cited_by_count:desc`
- OpenAlex with an API key gets a much higher quota; polite pool is 10 req/sec
- Papers after 2023 may have incomplete citation counts
- **实测经验：`search=` 优先用单个关键词** — 多词检索容易返回 0；确需多词可加引号做短语（如 `"transistor noise"`），拿不到结果就退回单个宽泛词
- **CRITICAL: `sort=cited_by_count:desc` is incompatible with `search=`** — it returns 0 results. `sort` only works with `filter=`. When using `search=`, omit sort and let relevance_score order the results (default).
- **Known index gaps**: niche semiconductor terms (MOSFET, BSIM, cryogenic, flicker) are poorly indexed in OpenAlex. If a single-word search returns 0, escalate to a broader synonym (MOSFET→transistor, BSIM→SPICE, cryogenic→low-temperature). This is an OpenAlex index limitation, not an API error.
- **"LNA" caveat**: in OpenAlex, most "LNA" results are about Locked Nucleic Acid (biology), NOT Low Noise Amplifier. Use "low noise amplifier" (full term) for circuit-related papers.

### When Both APIs Could Help
- "Find papers about X and check if there's code on GitHub" → search both
- Research tool: search OpenAlex for methods, then GitHub for implementations
- When OpenAlex returns 0 for niche terms, try broader terms or use WebSearch for arXiv/IEEE
