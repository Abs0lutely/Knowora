#!/usr/bin/env python3
"""Build the static Knowora site using only the Python standard library."""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import quote


ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = ROOT / "content"
SITE_DIR = ROOT / "site"
ASSETS_DIR = SITE_DIR / "assets"
DIST_DIR = ROOT / "dist"
MAX_DOCUMENT_BYTES = 5 * 1024 * 1024
PLACEHOLDERS = {"待补充", "不适用"}
REPO_URL = "https://github.com/Abs0lutely/Knowora"
META_PATTERN = re.compile(
    r'<script\b(?=[^>]*\bid=["\']doc-meta["\'])(?=[^>]*\btype=["\']application/json["\'])[^>]*>(.*?)</script>',
    re.IGNORECASE | re.DOTALL,
)
URL_PATTERN = re.compile(
    r"https?://[^\s\"'<>)]*|(?<!:)//[a-z0-9.-]+\.[a-z]{2,}(?:/[^\s\"'<>)]*)?",
    re.IGNORECASE,
)
SVG_NAMESPACE = "http://www.w3.org/2000/svg"
DATE_PATTERN = re.compile(r"\d{4}-\d{2}-\d{2}\Z")


@dataclass
class Document:
    id: str
    path: Path
    metadata: dict[str, Any]
    modified: str

    @property
    def title(self) -> str:
        return self.metadata["title"]

    @property
    def course(self) -> str:
        return self.metadata["course"]

    @property
    def chapter(self) -> str:
        return self.metadata["chapter"]


@dataclass
class Course:
    id: str
    data: dict[str, Any]
    documents: list[Document]


class LessonMarkup(HTMLParser):
    """Locate lesson markup without rewriting the author's HTML, CSS, or scripts."""

    def __init__(self, source: str) -> None:
        super().__init__()
        self.line_starts = [0, *(match.end() for match in re.finditer("\n", source))]
        self.head_open_end: int | None = None
        self.head_end: int | None = None
        self.body_start: int | None = None
        self.body_open_end: int | None = None
        self.body_end: int | None = None
        self.document_start = 0
        self.has_charset = False
        self.has_doctype = False
        self.has_viewport = False
        self.has_metadata = False
        self.capture: str | None = None
        self.labels: dict[str, list[str]] = {}
        self.feed(source)
        self.close()

    def source_offset(self) -> int:
        line, column = self.getpos()
        return self.line_starts[line - 1] + column

    def handle_decl(self, decl: str) -> None:
        if decl.lower().startswith("doctype "):
            self.has_doctype = True
            self.document_start = self.source_offset() + len(decl) + 3

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        fields = dict(attrs)
        if tag == "html":
            self.document_start = self.source_offset() + len(self.get_starttag_text())
        elif tag == "head" and self.head_open_end is None:
            self.head_open_end = self.source_offset() + len(self.get_starttag_text())
        elif tag == "body" and self.body_start is None:
            self.body_start = self.source_offset()
            self.body_open_end = self.body_start + len(self.get_starttag_text())
        elif tag == "meta":
            self.has_viewport |= (fields.get("name") or "").lower() == "viewport"
            self.has_charset |= "charset" in fields or (fields.get("http-equiv") or "").lower() == "content-type"
        elif tag == "script" and fields.get("id") == "doc-meta":
            self.has_metadata = True
        elif tag in {"title", "h1"} and tag not in self.labels:
            self.capture = tag
            self.labels[tag] = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "head" and self.head_end is None:
            self.head_end = self.source_offset()
        elif tag == "body":
            self.body_end = self.source_offset()
        elif tag == self.capture:
            self.capture = None

    def handle_data(self, data: str) -> None:
        if self.capture:
            self.labels[self.capture].append(data)

    @property
    def title(self) -> str:
        for tag in ("title", "h1"):
            title = " ".join("".join(self.labels.get(tag, [])).split())
            if title:
                return title
        return ""


def rel_url(from_file: Path, target: Path) -> str:
    """Return a browser-friendly relative URL between output paths."""
    return quote(Path(os.path.relpath(target, from_file.parent)).as_posix(), safe="/.-_~")


def read_json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"Invalid JSON in {relative(path)}: {exc}")
    if not isinstance(data, dict):
        fail(f"Expected a JSON object in {relative(path)}")
    return data


def relative(path: Path) -> str:
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


def fail(message: str) -> None:
    raise SystemExit(message)


def require_text(value: Any, field: str, path: Path) -> str:
    if not isinstance(value, str) or not value.strip():
        fail(f"Missing or invalid {field} in {relative(path)}")
    return value.strip()


def validate_date(value: Any, field: str, path: Path) -> str:
    text = require_text(value, field, path)
    if not DATE_PATTERN.fullmatch(text):
        fail(f"{field} must use YYYY-MM-DD in {relative(path)}")
    try:
        dt.date.fromisoformat(text)
    except ValueError:
        fail(f"Invalid {field} date in {relative(path)}: {text}")
    return text


def parse_metadata(path: Path, course_id: str, chapter_ids: set[str]) -> dict[str, Any]:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        fail(f"Cannot read {relative(path)}: {exc}")
    match = META_PATTERN.search(text)
    if not match:
        markup = LessonMarkup(text)
        if markup.has_metadata:
            fail(f"Invalid doc-meta block in {relative(path)}; expected type=application/json")
        first_known_date = dt.date.fromtimestamp(path.stat().st_mtime).isoformat()
        metadata = {
            "title": markup.title or path.stem.replace("-", " "),
            "course": course_id,
            "chapter": path.parent.name,
            "tags": [],
            "source": "待补充",
            "review": {"status": "unreviewed"},
            "created": git_modified_date(path, first_known_date),
        }
    else:
        try:
            metadata = json.loads(match.group(1))
        except json.JSONDecodeError as exc:
            fail(f"Invalid doc-meta JSON in {relative(path)}: {exc}")
    if not isinstance(metadata, dict):
        fail(f"Expected doc-meta to be a JSON object in {relative(path)}")

    require_text(metadata.get("title"), "title", path)
    if metadata.get("course") != course_id:
        fail(f"doc-meta course must be {course_id!r} in {relative(path)}")
    chapter = metadata.get("chapter")
    if not isinstance(chapter, str) or chapter not in chapter_ids:
        fail(f"Unknown chapter {chapter!r} in {relative(path)}")
    if path.parent.name != chapter:
        fail(f"Document directory does not match doc-meta chapter {chapter!r} in {relative(path)}")
    tags = metadata.get("tags")
    if not isinstance(tags, list) or any(not isinstance(tag, str) or not tag.strip() for tag in tags):
        fail(f"tags must be an array of non-empty strings in {relative(path)}")
    for field in ("prerequisites", "related"):
        refs = metadata.get(field, [])
        if not isinstance(refs, list) or any(not isinstance(ref, str) or not ref.strip() for ref in refs):
            fail(f"{field} must be an array of document IDs in {relative(path)}")
        metadata[field] = refs
    source = require_text(metadata.get("source"), "source", path)
    if source in PLACEHOLDERS:
        print(f"WARNING: source is still a placeholder in {relative(path)}", file=sys.stderr)
    review = metadata.get("review")
    if (
        not isinstance(review, dict)
        or not isinstance(review.get("status"), str)
        or review["status"] not in {"unreviewed", "reviewed"}
    ):
        fail(f"review.status must be unreviewed or reviewed in {relative(path)}")
    if review["status"] == "reviewed":
        require_text(review.get("by"), "review.by", path)
        validate_date(review.get("date"), "review.date", path)
    metadata["created"] = validate_date(metadata.get("created"), "created", path)
    return metadata


def strip_code_comments(text: str, language: str) -> str:
    """Remove JS/CSS comments without treating comment markers inside strings as comments."""
    result: list[str] = []
    index = 0
    quote: str | None = None
    escaped = False
    while index < len(text):
        char = text[index]
        next_char = text[index + 1] if index + 1 < len(text) else ""
        if quote:
            result.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == quote:
                quote = None
            index += 1
        elif char in {"'", '"', "`"}:
            quote = char
            result.append(char)
            index += 1
        elif char == "/" and next_char == "*":
            end = text.find("*/", index + 2)
            index = len(text) if end == -1 else end + 2
        elif language == "js" and char == "/" and next_char == "/":
            end = text.find("\n", index + 2)
            index = len(text) if end == -1 else end
        else:
            result.append(char)
            index += 1
    return "".join(result)


def check_external_urls(path: Path) -> None:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        fail(f"Cannot scan {relative(path)}: {exc}")

    def scan(value: str, line_number: int) -> None:
        for match in URL_PATTERN.finditer(value):
            url = match.group(0).rstrip(".,;:")
            if not url.startswith(SVG_NAMESPACE):
                fail(f"External URL in {relative(path)}:{line_number}: {url}")

    class ResourceScanner(HTMLParser):
        resource_attributes = {
            "href",
            "xlink:href",
            "src",
            "srcset",
            "action",
            "formaction",
            "poster",
            "data",
            "cite",
        }

        def __init__(self) -> None:
            super().__init__(convert_charrefs=True)
            self.mode: str | None = None

        def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
            for key, value in attrs:
                if value is None:
                    continue
                line_number = self.getpos()[0]
                if key.lower() in self.resource_attributes:
                    scan(value, line_number)
                elif key.lower() == "style":
                    scan(strip_code_comments(value, "css"), line_number)
            if tag.lower() == "script":
                self.mode = "js"
            elif tag.lower() == "style":
                self.mode = "css"

        def handle_endtag(self, tag: str) -> None:
            if tag.lower() in {"script", "style"}:
                self.mode = None

        def handle_data(self, data: str) -> None:
            if self.mode:
                scan(strip_code_comments(data, self.mode), self.getpos()[0])

    try:
        ResourceScanner().feed(text)
    except (ValueError, AssertionError) as exc:
        fail(f"Cannot parse HTML resources in {relative(path)}: {exc}")


def git_modified_date(path: Path, fallback: str) -> str:
    try:
        result = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", relative(path)],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
            timeout=5,
        )
        value = result.stdout.strip()
        return value if DATE_PATTERN.fullmatch(value) else fallback
    except (OSError, subprocess.SubprocessError):
        return fallback


def collect_catalog() -> tuple[list[Course], list[str]]:
    courses: list[Course] = []
    warnings: list[str] = []
    document_paths: dict[str, Path] = {}
    for course_file in sorted(CONTENT_DIR.glob("*/course.json")):
        course_id = course_file.parent.name
        data = read_json(course_file)
        require_text(data.get("name"), "name", course_file)
        textbook = require_text(data.get("textbook"), "textbook", course_file)
        if textbook in PLACEHOLDERS:
            warnings.append(f"textbook is still a placeholder in {relative(course_file)}")
        chapters = data.get("chapters")
        if not isinstance(chapters, list) or not chapters:
            fail(f"chapters must be a non-empty array in {relative(course_file)}")
        chapter_ids: set[str] = set()
        for chapter in chapters:
            if not isinstance(chapter, dict):
                fail(f"Invalid chapter entry in {relative(course_file)}")
            chapter_id = require_text(chapter.get("id"), "chapter.id", course_file)
            require_text(chapter.get("title"), "chapter.title", course_file)
            if chapter_id in chapter_ids:
                fail(f"Duplicate chapter ID {chapter_id!r} in {relative(course_file)}")
            chapter_ids.add(chapter_id)

        documents: list[Document] = []
        for path in sorted(course_file.parent.rglob("*.html")):
            size = path.stat().st_size
            if size > MAX_DOCUMENT_BYTES:
                fail(f"Document exceeds 5 MiB in {relative(path)} ({size} bytes)")
            check_external_urls(path)
            metadata = parse_metadata(path, course_id, chapter_ids)
            doc_id = f"{course_id}/{path.stem}"
            if doc_id in document_paths:
                fail(
                    f"Duplicate document ID {doc_id!r} in {relative(document_paths[doc_id])} "
                    f"and {relative(path)}"
                )
            document_paths[doc_id] = path
            documents.append(Document(doc_id, path, metadata, git_modified_date(path, metadata["created"])))
        courses.append(Course(course_id, data, documents))

    if not courses:
        fail("No course.json files found under content/")
    all_docs = {doc.id: doc for course in courses for doc in course.documents}
    for course in courses:
        for doc in course.documents:
            for field in ("prerequisites", "related"):
                for reference in doc.metadata[field]:
                    if reference not in all_docs:
                        fail(f"Unknown {field} reference {reference!r} in {relative(doc.path)}")
    for warning in warnings:
        print(f"WARNING: {warning}", file=sys.stderr)
    return courses, warnings


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def page_shell(title: str, body: str, page_path: Path, root: Path) -> str:
    css = rel_url(page_path, root / "site/assets/css/site.css")
    home = rel_url(page_path, root / "index.html")
    return f'''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="面向大学生自学的知识点网站 Knowora。">
  <title>{esc(title)} · Knowora</title>
  <link rel="stylesheet" href="{css}">
</head>
<body>
  <header class="site-header"><div class="header-inner">
    <a class="brand" href="{home}" aria-label="Knowora 首页"><span class="brand-mark" aria-hidden="true"></span>Knowora</a>
    <nav aria-label="主导航"><a href="{home}#courses">课程</a><a href="{rel_url(page_path, root / 'tags/index.html')}">标签</a><a href="{rel_url(page_path, root / 'recent/index.html')}">最近更新</a><a class="nav-search" href="{rel_url(page_path, root / 'search/index.html')}">搜索</a></nav>
  </div></header>
  <main class="container">{body}</main>
  <footer class="site-footer">面向大学生自学的知识点网站 · 内容持续整理中</footer>
</body>
</html>'''


def document_link(doc: Document, page: Path, root: Path) -> str:
    return f'<a href="{rel_url(page, root / doc.path.relative_to(ROOT))}">{esc(doc.title)}</a>'


def grouped_course_content(course: Course, page: Path, root: Path) -> str:
    chunks: list[str] = []
    for chapter in course.data["chapters"]:
        docs = [doc for doc in course.documents if doc.chapter == chapter["id"]]
        if docs:
            items = "".join(f"<li>{document_link(doc, page, root)}</li>" for doc in docs)
        else:
            items = '<li class="empty">待补充</li>'
        chunks.append(f'<section class="chapter"><h3>{esc(chapter["title"])}</h3><ul>{items}</ul></section>')
    return "".join(chunks)


def render_homepage(courses: list[Course], page: Path, root: Path) -> str:
    cards = []
    for course in sorted(courses, key=lambda item: (item.id == "tools", item.id != "structural-mechanics", item.id)):
        href = rel_url(page, root / "courses" / course.id / "index.html")
        examples = "".join(f"<li>{document_link(doc, page, root)}</li>" for doc in course.documents[:3])
        lessons = f'<ul class="course-preview">{examples}</ul>' if examples else '<p class="empty">待补充</p>'
        cards.append(
            f'<article class="course-card" data-course="{esc(course.id)}">'
            f'<div class="course-card-top"><span class="course-symbol" aria-hidden="true"></span><span>{len(course.documents)} 篇讲义</span></div>'
            f'<h3><a class="course-title" href="{href}">{esc(course.data["name"])} <span aria-hidden="true">↗</span></a></h3>'
            f'{lessons}</article>'
        )
    search_path = rel_url(page, root / "search/index.html")
    chart_js = rel_url(page, root / "site/assets/js/frame-diagram.js")
    tags = {tag for course in courses for doc in course.documents for tag in doc.metadata["tags"]}
    shortcuts = "".join(
        f'<a href="{search_path}?q={quote(tag)}">{tag}</a>'
        for tag in ("位移法", "角焊缝", "颗粒级配") if tag in tags
    )
    topics = f'<div class="hero-topics" aria-label="常用主题">{shortcuts}</div>' if shortcuts else ""
    body = f'''<section class="hero" aria-labelledby="hero-title">
  <div class="hero-copy">
    <p class="eyebrow">工程课程自学知识库</p>
    <h1 id="hero-title">把复杂知识点，<br><em>拆开学清楚。</em></h1>
    <p class="hero-description">从受力图到配筋计算，用图解、例题和互动讲义学会工程课程。</p>
    <form class="search-form" action="{search_path}"><label class="visually-hidden" for="home-search">搜索知识点</label><input id="home-search" name="q" type="search" placeholder="搜索知识点、课程或标签" required><button>搜索 <span aria-hidden="true">↗</span></button></form>
    {topics}
  </div>
  <figure class="hero-figure">
    <canvas id="hero-diagram" role="img" aria-label="门式刚架在水平荷载下向右变形的示意图"></canvas>
    <figcaption><span>门式刚架 · 受力与变形</span><span class="figure-legend"><span>结构原形</span><span>变形示意</span></span></figcaption>
  </figure>
</section>
<section id="courses" aria-labelledby="course-list-title"><div class="page-heading section-heading"><h2 id="course-list-title">课程与教程</h2><p>{len(courses)} 个栏目 · {sum(len(course.documents) for course in courses)} 篇讲义</p></div>
<div class="course-grid">{"".join(cards)}</div></section>
<script src="{chart_js}" defer></script>'''
    return page_shell("首页", body, page, root)


def render_course(course: Course, page: Path, root: Path) -> str:
    body = f'<div class="page-heading"><p class="eyebrow">课程</p><h1>{esc(course.data["name"])}</h1><p>{len(course.documents)} 篇知识点文档</p></div><section class="card">{grouped_course_content(course, page, root)}</section>'
    return page_shell(course.data["name"], body, page, root)


def render_tags(courses: list[Course], page: Path, root: Path) -> str:
    tags: dict[str, list[Document]] = {}
    for course in courses:
        for doc in course.documents:
            for tag in doc.metadata["tags"]:
                tags.setdefault(tag, []).append(doc)
    sections = []
    for tag in sorted(tags):
        links = "".join(f"<li>{document_link(doc, page, root)}</li>" for doc in tags[tag])
        sections.append(f'<section class="tag-group"><h2>{esc(tag)} <span>{len(tags[tag])}</span></h2><ul>{links}</ul></section>')
    body = '<div class="page-heading"><p class="eyebrow">浏览</p><h1>标签</h1></div>' + ("".join(sections) or '<p class="empty">暂无标签</p>')
    return page_shell("标签", body, page, root)


def render_recent(courses: list[Course], page: Path, root: Path) -> str:
    docs = sorted((doc for course in courses for doc in course.documents), key=lambda doc: (doc.modified, doc.title), reverse=True)
    items = "".join(f'<li><time datetime="{esc(doc.modified)}">{esc(doc.modified)}</time>{document_link(doc, page, root)}</li>' for doc in docs)
    body = '<div class="page-heading"><p class="eyebrow">内容动态</p><h1>最近更新</h1></div><section class="card"><ul class="recent-list">' + items + '</ul></section>'
    return page_shell("最近更新", body, page, root)


def render_search_page(page: Path, root: Path) -> str:
    index_url = rel_url(page, root / "search-index.json")
    body = f'''<div class="page-heading"><p class="eyebrow">全文目录</p><h1>搜索知识点</h1><p>按标题、课程、章节和标签查找。</p></div>
<section class="card"><label for="search-input">关键词</label><input id="search-input" class="search-input" type="search" autocomplete="off" placeholder="输入关键词"><p id="search-count" aria-live="polite"></p><ul id="search-results" class="search-results"></ul></section>
<script>window.KNOWORA_SEARCH_INDEX = "{index_url}";</script><script src="{rel_url(page, root / 'site/assets/js/search.js')}"></script>'''
    return page_shell("搜索", body, page, root)


def enhance_lesson(source: str, navigation: str, details: str, css: str) -> str:
    markup = LessonMarkup(source)
    insertions: dict[int, list[str]] = {}

    def insert(position: int, text: str) -> None:
        insertions.setdefault(position, []).append(text)

    if not markup.has_doctype:
        insert(0, "<!doctype html>\n")
    if not markup.has_charset:
        position = markup.head_open_end if markup.head_open_end is not None else markup.document_start
        insert(position, '\n<meta charset="utf-8">')
    position = next(
        part for part in (markup.head_end, markup.body_start, markup.head_open_end, markup.document_start)
        if part is not None
    )
    if not markup.has_viewport:
        insert(position, '\n<meta name="viewport" content="width=device-width, initial-scale=1">')
    insert(position, f'\n<link rel="stylesheet" href="{css}">\n')
    content_start = next(
        part for part in (markup.body_open_end, markup.head_end, position) if part is not None
    )
    if markup.body_open_end is None and markup.head_end is not None:
        content_start = source.index(">", markup.head_end) + 1
    insert(content_start, f"\n{navigation}\n")
    insert(markup.body_end if markup.body_end is not None else len(source), f"\n{details}\n")
    for position, parts in sorted(insertions.items(), reverse=True):
        source = source[:position] + "".join(parts) + source[position:]
    return source


def render_document(doc: Document, course: Course, all_docs: dict[str, Document], page: Path, root: Path) -> str:
    home = rel_url(page, root / "index.html")
    course_url = rel_url(page, root / "courses" / course.id / "index.html")
    css = rel_url(page, root / "site/assets/css/lesson.css")
    position = course.documents.index(doc)
    pager = []
    for index, relation, label in ((position - 1, "prev", "← 上一篇"), (position + 1, "next", "下一篇 →")):
        if 0 <= index < len(course.documents):
            neighbor = course.documents[index]
            url = rel_url(page, root / neighbor.path.relative_to(ROOT))
            pager.append(f'<a rel="{relation}" href="{url}" title="{esc(neighbor.title)}">{label}</a>')

    navigation = f"""<nav id="knowora-reader-nav" aria-label="讲义导航">
  <div class="knowora-reader-inner"><a class="knowora-reader-brand" href="{home}" aria-label="Knowora 首页">Knowora <span>首页</span></a>
  <a class="knowora-reader-course" href="{course_url}">{esc(course.data['name'])}</a>
  <div class="knowora-reader-pager">{''.join(pager)}</div></div>
</nav>"""
    refs = []
    for field, label in (("prerequisites", "前置知识"), ("related", "相关知识点")):
        links = "、".join(document_link(all_docs[ref], page, root) for ref in doc.metadata[field])
        if links:
            refs.append(f"<div><strong>{label}</strong><p>{links}</p></div>")
    status = "已校对" if doc.metadata["review"]["status"] == "reviewed" else "尚未校对"
    issue_title = quote(f"{doc.title}：内容反馈", safe="")
    issue_body = quote(f"文档：{REPO_URL}/blob/main/{relative(doc.path)}\n\n反馈内容：\n", safe="")
    issue_url = f"{REPO_URL}/issues/new?title={issue_title}&body={issue_body}"
    details = f"""<footer id="knowora-reader-details">
  {''.join(refs)}
  <p>{status} · 依据：{esc(doc.metadata['source'])}</p>
  <a href="{esc(issue_url)}" target="_blank" rel="noopener">报错或反馈</a>
</footer>"""
    return enhance_lesson(doc.path.read_text(encoding="utf-8"), navigation, details, css)


def render_document_redirect(doc: Document, page: Path, root: Path) -> str:
    target = rel_url(page, root / doc.path.relative_to(ROOT))
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(doc.title)} · Knowora</title>
  <link rel="canonical" href="{target}">
  <noscript><meta http-equiv="refresh" content="0; url={target}"></noscript>
</head>
<body>
  <p><a href="{target}">打开讲义 · {esc(doc.title)}</a></p>
  <script>
    const destination = new URL(document.querySelector("a").href);
    destination.search = location.search;
    destination.hash = location.hash;
    location.replace(destination.href);
  </script>
</body>
</html>"""


def build(project_root: Path = ROOT, output_dir: Path = DIST_DIR) -> None:
    global ROOT, CONTENT_DIR, SITE_DIR, ASSETS_DIR
    ROOT = project_root.resolve()
    CONTENT_DIR = ROOT / "content"
    SITE_DIR = ROOT / "site"
    ASSETS_DIR = SITE_DIR / "assets"
    if not CONTENT_DIR.is_dir():
        fail("Missing content/ directory")
    courses, _warnings = collect_catalog()
    all_docs = {doc.id: doc for course in courses for doc in course.documents}
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True)
    shutil.copytree(CONTENT_DIR, output_dir / "content")
    if ASSETS_DIR.is_dir():
        shutil.copytree(ASSETS_DIR, output_dir / "site/assets")

    outputs: dict[Path, str] = {}
    home = output_dir / "index.html"
    outputs[home] = render_homepage(courses, home, output_dir)
    for course in courses:
        course_page = output_dir / "courses" / course.id / "index.html"
        outputs[course_page] = render_course(course, course_page, output_dir)
        for doc in course.documents:
            lesson = output_dir / doc.path.relative_to(ROOT)
            outputs[lesson] = render_document(doc, course, all_docs, lesson, output_dir)
            legacy_page = output_dir / "docs" / course.id / f"{doc.path.stem}.html"
            outputs[legacy_page] = render_document_redirect(doc, legacy_page, output_dir)
    tag_page = output_dir / "tags/index.html"
    outputs[tag_page] = render_tags(courses, tag_page, output_dir)
    recent_page = output_dir / "recent/index.html"
    outputs[recent_page] = render_recent(courses, recent_page, output_dir)
    search_page = output_dir / "search/index.html"
    outputs[search_page] = render_search_page(search_page, output_dir)
    for path, content in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    index = []
    for course in courses:
        for doc in course.documents:
            chapter = next(ch["title"] for ch in course.data["chapters"] if ch["id"] == doc.chapter)
            index.append({
                "id": doc.id,
                "title": doc.title,
                "course": course.data["name"],
                "chapter": chapter,
                "tags": doc.metadata["tags"],
                "source": doc.metadata["source"],
                "url": rel_url(home, output_dir / doc.path.relative_to(ROOT)),
            })
    (output_dir / "search-index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Built {len(all_docs)} documents across {len(courses)} courses into {output_dir}")


if __name__ == "__main__":
    build()
