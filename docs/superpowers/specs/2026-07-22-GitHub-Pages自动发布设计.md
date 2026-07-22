# GitHub Pages 自动发布设计

## 目标

把 `l2ktech/Controllers-from-PID-to-QP_MPC` 的 `main` 设为唯一源码真源。每次 `main` 更新后，由 GitHub Actions 自动完成测试、生成单文件教学站、部署 GitHub Pages 和基础在线验证。

正式公开入口固定为：

```text
https://l2ktech.github.io/Controllers-from-PID-to-QP_MPC/
```

Obsidian 文章只需一次性把 iframe 改为该稳定地址。后续页面内容更新不再更换 asset-id，也不依赖 MacBook、NAS 或 MinIO 完成控制器站点发布。

## 范围

本次包含：

- 为控制器仓库增加 GitHub Pages 自动部署工作流。
- 在 Actions 中运行现有 Markdown 生成、图示检查、LQR 测试和站点 bundle 测试。
- 将生成的 `controllers-site-final.html` 作为 Pages 根目录的 `index.html` 发布。
- 保留 `workflow_dispatch`，便于重新发布或诊断。
- 更新仓库说明，写清楚源码、构建、Pages 地址和失败处理。
- 部署成功后，把 Quartz 文章 iframe 切换到 GitHub Pages 稳定地址。
- 公网页面与 iframe 验收通过后，收回旧 MinIO 互动资产，避免并存两个公开成品。

本次不包含：

- 不把 MinIO Access Key、媒体控制器令牌或 GitHub PAT 写入仓库或 Actions。
- 不让 NAS 拉取、编译或保存该控制器仓库。
- 不修改控制算法、教学正文或交互界面功能。
- 不引入独立服务器、数据库、Node Web 服务或自建静态站点框架。

## 方案比较

### 方案 A：GitHub Pages 原生 Actions 部署（采用）

`main` 更新后，在 GitHub 托管 runner 上测试、打包并通过官方 Pages Actions 发布。

优点：不需要发布 Secret；URL 稳定；源代码和部署提交天然对应；不依赖 MacBook、NAS、MinIO。

局限：中国大陆部分网络访问 `github.io` 的速度和稳定性可能低于自有域名。

### 方案 B：提交生成文件到 `gh-pages` 分支

工作流把构建产物提交到专用分支，再由 Pages 提供服务。

优点：部署产物可以直接从 Git 分支查看。

缺点：产生大量机器提交和分支噪声，需要额外写权限，源码与生成物容易混淆。

### 方案 C：继续发布 MinIO

工作流携带受限令牌调用媒体控制器，上传新资产、修改内容仓库 iframe，并执行发布事务。

优点：继续使用自有媒体域名。

缺点：涉及跨仓库写入、设备令牌、canonical Markdown 哈希和 WebDAV/NAS 内容一致性，故障面明显更大，不符合“只维护 GitHub 源码和一个网页版本”的目标。

## 自动发布数据流

```text
开发分支
  -> Pull Request
  -> 合并 main
  -> GitHub Actions 检出对应提交
  -> 安装固定版本的 Node 与 Python
  -> 安装 npm 锁定依赖
  -> 从 Markdown 重新生成文章 HTML
  -> 检查 ASCII 图示
  -> 运行 LQR 和 bundle 测试
  -> 生成 _site/index.html
  -> 上传 Pages artifact
  -> GitHub Pages 原子切换到新部署
  -> 请求正式 URL 并验证首页关键中文内容
```

只有所有构建步骤成功，才执行 Pages 部署。失败的提交不会覆盖上一份可用页面。

## 工作流设计

新增 `.github/workflows/deploy-pages.yml`：

- 触发：`push` 到 `main`，以及人工 `workflow_dispatch`。
- 权限：`contents: read`、`pages: write`、`id-token: write`。
- 并发：同一时间只保留一条 Pages 发布链，新的提交取消仍在排队或构建的旧发布。
- 环境：使用 GitHub 官方 `github-pages` environment，并记录 deployment URL。
- 构建目录：临时 `_site/`，不提交 Git。
- 产物：`_site/index.html` 和 `_site/.nojekyll`。
- 发布：使用 GitHub 官方 Pages artifact 和 deploy actions，不使用第三方部署 Token。

构建命令沿用仓库已有入口：

```bash
npm ci
python3 generate_podcast_html.py
python3 diagram_check.py *.md
node test_lqr.js
python3 -m unittest -v test_site_bundle.py
python3 build_site_bundle.py --output _site/index.html
```

工作流还要检查生成页面不是空文件，并包含首页导航、中文标题以及主要互动页面名称。

## 地址和 iframe

Pages 将单文件 bundle 发布为根目录 `index.html`。bundle 内部继续通过 URL hash 切换内嵌页面，因此地址形式为：

```text
https://l2ktech.github.io/Controllers-from-PID-to-QP_MPC/#index.html
https://l2ktech.github.io/Controllers-from-PID-to-QP_MPC/#lqr_explorer.html
```

Quartz 文章使用不带 hash 的根地址，默认进入首页。iframe 保留现有高度、全屏能力和独立打开链接，只替换 `src` 与 fallback URL。

## 安全边界

- Actions 不接触 MinIO、NAS、WebDAV 或媒体控制器凭据。
- Pages 只发布仓库构建出来的静态内容，不发布 `.git`、Python 源码、测试文件或仓库目录列表。
- workflow 只在 `main` 自动公开；Pull Request 只运行验证，不部署正式 Pages。
- 官方 Pages OIDC 权限只对部署 job 开放，测试 job 保留只读权限。
- 仓库当前为 public，因此 Pages 内容也是公开内容。

## 测试与验收

自动测试覆盖：

- 工作流触发条件、权限和并发配置正确。
- Markdown 可以生成 HTML。
- ASCII 图示对齐检查通过。
- LQR 数值与交互逻辑测试通过。
- 单文件 bundle 测试通过。
- Pages `index.html` 成功生成且包含关键中文入口。

部署后验收覆盖：

- Pages deployment 状态成功。
- 正式 URL 返回 200。
- 首页显示中文标题和控制器学习入口。
- PID、LQR、QP-MPC 页面能在同一个 bundle 中切换。
- 主要滑块和按钮可操作，浏览器控制台没有阻断性错误。
- Quartz 正式文章 iframe 能加载 Pages，390px 手机宽度无横向溢出。
- 页面验收通过后，旧 MinIO asset 才执行收回。

## 失败与回滚

- 测试或构建失败：部署 job 不运行，上一份 Pages 继续服务。
- Pages 部署失败：保留上一份成功部署，修复后重新运行 workflow。
- 新页面有运行时问题：在 GitHub 回退或修复 `main`，新的成功 workflow 自动覆盖错误部署。
- iframe 切换失败：暂时保留旧 MinIO URL，只有 Pages 和 Quartz 均验收通过后才收回旧资产。

## 完成标准

- `main` push 能自动触发完整 workflow。
- workflow 测试、构建和 Pages 部署全部成功。
- GitHub Pages 固定地址可公网访问并通过实际交互检查。
- Quartz 文章 iframe 已切换到固定 GitHub Pages 地址。
- Quartz 公网页面实际加载新站点。
- 旧 MinIO 控制器站点资产已收回，不再保留第二个公开版本。
- GitHub 仓库文档清楚说明日常修改与自动发布方式。
