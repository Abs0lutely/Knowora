# Knowora 知识点网站

面向大学生自学的知识点网站。每篇 HTML 文档自包含地讲解一个主题；网站提供课程目录、标签、最近更新和知识点搜索。

## 在线网站

[打开 Knowora 知识点网站](https://abs0lutely.github.io/Knowora/)

## 本地构建与预览

需要 Python 3.10 或更新版本。构建脚本只使用 Python 标准库：

```bash
python scripts/build.py
python -m http.server 8000 --directory dist
```

然后打开 <http://localhost:8000>。构建产物在 `dist/`，不会提交到仓库。

## 内容与构建

- `content/structural-mechanics/`：结构力学文档与课程信息。
- `content/soil-mechanics/`：土力学与基础工程。
- `content/steel-structure/`：钢结构设计原理。
- `content/structure-design/`：结构设计原理。
- `content/tools/`：LaTeX 等工具教程。
- `docs/`：原始讲义和项目记录。发布教学讲义时使用 `content/` 下的版本。
- `site/templates/` 与 `site/assets/`：站点共享资源；字体和 MathJax 已自托管。
- `scripts/build.py`：校验元信息与引用，生成课程、标签、最近更新和搜索索引，并为发布版讲义加入导航。
- `.github/workflows/deploy.yml`：推送到 `main` 后自动构建并发布到 GitHub Pages。

构建脚本仅使用 Python 标准库。缺失字段、无效日期、不存在的前置或相关文档、超大文档和 HTML 外部网址会使构建失败；`待补充`/`不适用` 教材或来源值会显示提示并允许构建，便于后续补齐。

1. 将 UTF-8 的独立 HTML 放入 `content/<课程>/<章节>/`，用英文小写和连字符命名。新增章节时在课程的 `course.json` 中登记。讲义引用的本地文件沿用原有相对路径。
2. 构建会从所在目录识别课程和章节，并从 `<title>` 或首个 `<h1>` 读取讲义标题。可选的 `doc-meta` 优先使用，用于指定标题、标签、来源、校对状态及知识点关系。前置知识和相关知识点填写 `课程 ID/文件名`，例如 `structural-mechanics/frame-displacement-method-from-zero`。
3. 本地构建并预览，确认讲义能从课程目录和搜索打开，检查公式或交互。
4. 推送到 `main` 后，GitHub Actions 会构建并将 `dist/` 发布到 GitHub Pages。部署成功后，从网站首页复查这篇讲义。

讲义以独立 HTML 页面打开，导航与桌面适配样式在构建时加入发布版。原文件保留。原有 `/docs/<课程>/<文件>.html` 链接会转到新版页面。更新已发布的讲义时，沿用课程、章节和文件名以保留链接。

尚未确认的教材版本和讲义依据标为“待补充”。补全后更新课程信息及对应文档元信息。

## 许可

源代码采用 MIT License。`content/` 下的教学文档采用 CC BY-NC-SA 4.0，详情见 `content/LICENSE`。
