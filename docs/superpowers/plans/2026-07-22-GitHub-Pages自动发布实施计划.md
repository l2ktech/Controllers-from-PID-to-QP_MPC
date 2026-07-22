# GitHub Pages 自动发布实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 让控制器仓库的 `main` 每次更新后自动测试、生成单文件站点并部署到固定 GitHub Pages 地址，然后把 Quartz 文章切换到该地址并退出旧 MinIO 公网资产。

**Architecture:** 控制器仓库使用 GitHub 官方 Pages Actions，测试 job 只读构建 `_site/index.html`，部署 job 仅获得 Pages OIDC 权限。Quartz 内容仓库只做一次 iframe URL 迁移；后续控制器内容发布完全由 GitHub Pages 承担。

**Tech Stack:** GitHub Actions、GitHub Pages、Python 3 标准库、Node.js 20、numeric.js、现有单文件 HTML bundle、Quartz/Obsidian Markdown。

---

## 文件边界

- 新建 `.github/workflows/deploy-pages.yml`：唯一 Pages 构建和部署编排。
- 新建 `test_pages_deploy.py`：验证 workflow 安全权限、触发条件、构建命令、Pages 产物和仓库文档入口。
- 修改 `README_cn.md`：中文用户入口、固定公网地址、自动发布说明和失败边界。
- 修改 `README.md`：英文简要 Pages 入口和自动发布说明。
- 修改 `docs/superpowers/plans/2026-07-22-GitHub-Pages自动发布实施计划.md`：勾选执行进度。
- 修改 Quartz 内容仓库中的 `知识输出/机器人与具身智能面试/03-机器人学规划与控制/controllers-from-pid-to-qp-mpc.md`：一次性替换 iframe 与 fallback URL。

### Task 1：为 Pages 发布合同增加失败测试

**Files:**
- Create: `test_pages_deploy.py`
- Test: `test_pages_deploy.py`

- [ ] **Step 1: 新建 workflow 合同测试**

```python
#!/usr/bin/env python3

import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent
WORKFLOW = ROOT / ".github/workflows/deploy-pages.yml"


class GitHubPagesDeployTest(unittest.TestCase):
    def test_workflow_has_safe_pages_contract(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        for expected in (
            "workflow_dispatch:",
            "branches: [main]",
            "contents: read",
            "pages: write",
            "id-token: write",
            "actions/configure-pages@v5",
            "actions/upload-pages-artifact@v3",
            "actions/deploy-pages@v4",
            "python3 generate_podcast_html.py",
            "python3 diagram_check.py *.md",
            "node test_lqr.js",
            "python3 -m unittest -v test_site_bundle.py test_pages_deploy.py",
            "python3 build_site_bundle.py --output _site/index.html",
        ):
            self.assertIn(expected, text)
        self.assertNotIn("MINIO", text.upper())
        self.assertNotIn("secrets.", text)

    def test_pages_bundle_builds_as_root_index(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "index.html"
            result = subprocess.run(
                ["python3", str(ROOT / "build_site_bundle.py"), "--output", str(output)],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertGreater(output.stat().st_size, 1_000_000)
            html = output.read_text(encoding="utf-8")
            self.assertIn("控制器学习站：从 PID 到 QP-MPC", html)
            self.assertIn('"lqr_explorer.html"', html)
            self.assertIn('"servo_qp_mpc.html"', html)

    def test_readmes_publish_stable_pages_url(self):
        url = "https://l2ktech.github.io/Controllers-from-PID-to-QP_MPC/"
        self.assertIn(url, (ROOT / "README_cn.md").read_text(encoding="utf-8"))
        self.assertIn(url, (ROOT / "README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: 运行测试并确认按预期失败**

Run:

```bash
python3 -m unittest -v test_pages_deploy.py
```

Expected: workflow 文件不存在，测试以 `FileNotFoundError` 失败；README URL 测试也未满足。

- [ ] **Step 3: 提交失败测试**

```bash
git add test_pages_deploy.py
git commit -m "测试：定义 GitHub Pages 自动发布合同" -m "覆盖工作流权限、构建命令、根页面产物和固定公网地址。"
```

### Task 2：实现最小 Pages 工作流

**Files:**
- Create: `.github/workflows/deploy-pages.yml`
- Test: `test_pages_deploy.py`

- [ ] **Step 1: 新建官方 Pages Actions 工作流**

```yaml
name: 自动发布 GitHub Pages

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  workflow_dispatch:

concurrency:
  group: github-pages
  cancel-in-progress: true

jobs:
  build:
    runs-on: ubuntu-latest
    permissions:
      contents: read
    steps:
      - name: 检出源码
        uses: actions/checkout@v4
      - name: 配置 Node.js
        uses: actions/setup-node@v4
        with:
          node-version: "20"
          cache: npm
      - name: 安装依赖
        run: npm ci
      - name: 生成 Markdown 页面
        run: python3 generate_podcast_html.py
      - name: 检查图示
        run: python3 diagram_check.py *.md
      - name: 运行测试
        run: |
          node test_lqr.js
          python3 -m unittest -v test_site_bundle.py test_pages_deploy.py
      - name: 构建 Pages 根页面
        run: |
          mkdir -p _site
          python3 build_site_bundle.py --output _site/index.html
          touch _site/.nojekyll
          test -s _site/index.html
          grep -q '控制器学习站：从 PID 到 QP-MPC' _site/index.html
      - name: 配置 Pages
        if: github.event_name != 'pull_request'
        uses: actions/configure-pages@v5
      - name: 上传 Pages 产物
        if: github.event_name != 'pull_request'
        uses: actions/upload-pages-artifact@v3
        with:
          path: _site

  deploy:
    if: github.event_name != 'pull_request'
    needs: build
    runs-on: ubuntu-latest
    permissions:
      pages: write
      id-token: write
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - name: 部署 Pages
        id: deployment
        uses: actions/deploy-pages@v4
```

- [ ] **Step 2: 运行合同测试并确认 workflow 部分转绿**

Run:

```bash
python3 -m unittest -v test_pages_deploy.py
```

Expected: workflow 安全合同与 bundle 测试通过；README 地址测试仍失败。

- [ ] **Step 3: 提交工作流**

```bash
git add .github/workflows/deploy-pages.yml
git commit -m "功能：增加 GitHub Pages 自动发布" -m "main 自动测试并通过官方 Pages Actions 部署单文件控制器学习站。"
```

### Task 3：补充用户发布说明

**Files:**
- Modify: `README_cn.md`
- Modify: `README.md`
- Test: `test_pages_deploy.py`

- [ ] **Step 1: 在中文 README 标题后加入公开入口**

```markdown
## 在线访问

控制器学习站已通过 GitHub Pages 自动发布：

https://l2ktech.github.io/Controllers-from-PID-to-QP_MPC/

修改正文或互动页面后，通过 Pull Request 合并到 `main`。GitHub Actions 会自动生成页面、运行测试并更新上面的固定地址；测试或构建失败时，上一份成功页面继续提供服务。
```

- [ ] **Step 2: 在英文 README 标题后加入公开入口**

```markdown
## Live site

The controller learning site is automatically published with GitHub Pages:

https://l2ktech.github.io/Controllers-from-PID-to-QP_MPC/

Merge changes through a pull request into `main`. GitHub Actions rebuilds, tests, and deploys the stable URL; a failed build leaves the previous successful site online.
```

- [ ] **Step 3: 运行合同测试并确认全部转绿**

Run:

```bash
python3 -m unittest -v test_pages_deploy.py
```

Expected: 3 tests pass。

- [ ] **Step 4: 提交说明**

```bash
git add README_cn.md README.md
git commit -m "文档：说明控制器站点自动发布方式" -m "增加固定 Pages 地址、main 发布语义和失败保留上一版本的边界。"
```

### Task 4：完成本地全量验证

**Files:**
- Verify: repository working tree

- [ ] **Step 1: 重新生成 Markdown HTML**

Run:

```bash
python3 generate_podcast_html.py
```

Expected: exit 0。若产生 tracked HTML diff，确认它只来自现有 Markdown 生成器并纳入当前分支。

- [ ] **Step 2: 运行图示和控制算法测试**

Run:

```bash
python3 diagram_check.py *.md
node test_lqr.js
```

Expected: exit 0，LQR 测试全部通过。

- [ ] **Step 3: 运行完整 Python 测试**

Run:

```bash
python3 -m unittest -v test_site_bundle.py test_pages_deploy.py
```

Expected: 全部通过，无错误。

- [ ] **Step 4: 构建与检查真实 Pages 产物**

Run:

```bash
rm -rf _site
mkdir -p _site
python3 build_site_bundle.py --output _site/index.html
touch _site/.nojekyll
test -s _site/index.html
grep -q '控制器学习站：从 PID 到 QP-MPC' _site/index.html
```

Expected: exit 0，`_site/index.html` 大于 1 MB；`_site/` 保持 Git 忽略或执行后删除，不提交构建产物。

### Task 5：启用 Pages、推送 PR 并合并 main

**Files:**
- Remote configuration: `l2ktech/Controllers-from-PID-to-QP_MPC`

- [ ] **Step 1: 通过 GitHub API 启用 workflow 类型 Pages**

Run:

```bash
gh api --method POST repos/l2ktech/Controllers-from-PID-to-QP_MPC/pages -f build_type=workflow
```

Expected: 返回 Pages 配置；若已存在则读取当前配置并用 `PUT` 更新为 `build_type=workflow`。

- [ ] **Step 2: 推送中文功能分支并创建 PR**

Run:

```bash
git push -u origin '功能/02-20260722-GitHub-Pages自动发布'
gh pr create --base main --head '功能/02-20260722-GitHub-Pages自动发布' --title '功能：增加 GitHub Pages 自动发布' --body-file /tmp/controllers-pages-pr.md
```

Expected: PR 创建成功。

- [ ] **Step 3: 检查 PR 工作流并合并**

Run:

```bash
gh pr checks --watch
gh pr merge --merge --delete-branch
```

Expected: PR 检查通过后合并；若检查失败则保留 PR 并修复，不绕过失败。

- [ ] **Step 4: 等待 main Pages deployment**

Run:

```bash
gh run list --workflow deploy-pages.yml --branch main --limit 1
gh run watch <run-id> --exit-status
```

Expected: build 与 deploy jobs 都成功。

### Task 6：验证 GitHub Pages 公网与互动行为

**Files:**
- Verify URL: `https://l2ktech.github.io/Controllers-from-PID-to-QP_MPC/`

- [ ] **Step 1: 验证 HTTP 和关键正文**

Run:

```bash
curl -fL --retry 8 --retry-delay 5 https://l2ktech.github.io/Controllers-from-PID-to-QP_MPC/ -o /tmp/controllers-pages.html
grep -q '控制器学习站：从 PID 到 QP-MPC' /tmp/controllers-pages.html
grep -q 'lqr_explorer.html' /tmp/controllers-pages.html
grep -q 'servo_qp_mpc.html' /tmp/controllers-pages.html
```

Expected: HTTP 200 且三个关键字符串存在。

- [ ] **Step 2: 使用浏览器检查真实互动**

打开 Pages 地址，验证：

- 首页中文导航正常。
- PID、LQR、QP-MPC 页面能够切换。
- 至少一个 PID 滑块改变后曲线或数值发生变化。
- 日间/夜间切换正常。
- 390px 宽度无横向溢出。
- 浏览器控制台无阻断性错误。

### Task 7：切换 Quartz iframe 并退出旧 MinIO 版本

**Files:**
- Modify: `/Users/wzy/01-Quartz/content/知识输出/机器人与具身智能面试/03-机器人学规划与控制/controllers-from-pid-to-qp-mpc.md`

- [ ] **Step 1: 只替换 iframe 和 fallback URL**

把旧地址：

```text
https://media.l2k.tech:28443/a/d555f9eb-4887-4591-ba62-1d29f81fb804/controllers-site-final.html
```

替换为：

```text
https://l2ktech.github.io/Controllers-from-PID-to-QP_MPC/
```

不修改文章标题、`media_doc_id`、`status` 或其它正文。

- [ ] **Step 2: 检查 content 子仓库差异并单文件提交**

Run:

```bash
git -C /Users/wzy/01-Quartz/content diff --check -- '知识输出/机器人与具身智能面试/03-机器人学规划与控制/controllers-from-pid-to-qp-mpc.md'
git -C /Users/wzy/01-Quartz/content add -- '知识输出/机器人与具身智能面试/03-机器人学规划与控制/controllers-from-pid-to-qp-mpc.md'
git -C /Users/wzy/01-Quartz/content commit -m '内容：控制器学习站切换到 GitHub Pages' -m '使用固定 Pages 地址替代不可变 MinIO asset-id，后续 main 更新自动同步。'
git -C /Users/wzy/01-Quartz/content push origin main
```

Expected: 只提交目标 Markdown，不夹带其它脏文件。

- [ ] **Step 3: 让 NAS 正式内容读取新 iframe 并验证文章**

使用当前发布系统的受控内容同步路径，把该 Markdown 更新到 `/home/wzy/obsidian-vault/content`，等待 `obsidian-publishing-publisher.service` 生成新 bundle。随后验证正式文章返回 200，HTML 中包含 GitHub Pages URL，iframe 实际加载成功。

- [ ] **Step 4: 收回旧 MinIO 资产**

只有 GitHub Pages 与正式 Quartz iframe 均验收通过后，通过媒体控制器把旧 asset `d555f9eb-4887-4591-ba62-1d29f81fb804` 收回到 private。确认旧稳定 URL 不再公开返回内容，并保留控制器事务回执。

### Task 8：最终证据和文档收口

**Files:**
- Verify: Controllers repository, content repository, GitHub Pages, Quartz public site, media controller receipt

- [ ] **Step 1: 收集最终 Git 与部署证据**

记录 Controllers `main` SHA、content `main` SHA、Pages deployment URL/run ID、正式文章 HTTP 状态和旧 MinIO 收回结果。

- [ ] **Step 2: 最终验证**

Run:

```bash
git status --short --branch
git log -5 --oneline --decorate
gh run list --workflow deploy-pages.yml --branch main --limit 1
curl -fL https://l2ktech.github.io/Controllers-from-PID-to-QP_MPC/ >/dev/null
```

Expected: Controllers `main` 与 `origin/main` 一致、Pages run 成功、公网页面返回 200。

- [ ] **Step 3: 报告完成边界**

明确区分：源码已合并、Pages 已部署、Quartz iframe 已切换、旧 MinIO 已收回。任何一项未通过都不得宣称整条链完成。
