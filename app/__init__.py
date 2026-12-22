from flask import Flask, render_template, abort, redirect, request, Response, send_from_directory
from flask_compress import Compress
import csv
import os
import re
import glob
import frontmatter
import markdown
import urllib.parse
from datetime import datetime

try:
    from . import hubs as _hubs
except ImportError:  # pragma: no cover
    import hubs as _hubs

app = Flask(__name__)
Compress(app)

try:
    from .amazon_affiliate import amazon_banner_context
    from .career_mbti import (
        all_mbti_type_codes,
        get_mbti_type,
        list_mbti_types,
        types_for_career,
    )
    from .config import HOME_FEED_EXCLUDE, SITE_CONFIG
    from .home_data import (
        HOME_CAT_LIMIT,
        HOME_LATEST_LIMIT,
        apply_card_covers,
        category_cover_pool,
        category_thumbnails,
        diverse_latest_posts,
        fallback_cover_for_post,
        load_it_trends,
        ordered_home_categories,
        posts_by_category,
    )
    from .related_posts import related_posts as related_posts_for
    from .wall import (
        enqueue_submission,
        load_approved,
        load_home_wall,
        validate_submission,
    )
except ImportError:
    from amazon_affiliate import amazon_banner_context
    from career_mbti import (
        all_mbti_type_codes,
        get_mbti_type,
        list_mbti_types,
        types_for_career,
    )
    from config import HOME_FEED_EXCLUDE, SITE_CONFIG
    from home_data import (
        HOME_CAT_LIMIT,
        HOME_LATEST_LIMIT,
        apply_card_covers,
        category_cover_pool,
        category_thumbnails,
        diverse_latest_posts,
        fallback_cover_for_post,
        load_it_trends,
        ordered_home_categories,
        posts_by_category,
    )
    from related_posts import related_posts as related_posts_for
    from wall import (
        enqueue_submission,
        load_approved,
        load_home_wall,
        validate_submission,
    )

BASE_DIR = app.root_path
STATIC_DIR = os.path.join(BASE_DIR, "static")
POST_DIR = os.path.join(BASE_DIR, "content", "posts")
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "data")
REDIRECTS_CSV = os.path.join(DATA_DIR, "redirects.csv")
GONE_CSV = os.path.join(DATA_DIR, "gone.csv")

CACHED_POSTS = []  # newest first
REDIRECT_MAP = {}  # path -> full new_url

# Average silent reading speed for Japanese text is roughly 400-600 CJK
# characters per minute; 500 sits in the middle of that range.
JA_CHARS_PER_MINUTE = 500
_CJK_CHAR_RE = re.compile(
    r"[぀-ヿ㐀-䶿一-鿿豈-﫿]"
)

# Hatena /archive/category/<name> → OKPy blog category
ARCHIVE_CATEGORY_MAP = {
    "python": "python",
    "lib": "python",
    "cloud": "cloud",
    "gcp": "cloud",
    "aws": "cloud",
    "azure": "cloud",
    "data model": "data-model",
    "data analysis": "data-analysis",
    "fit journey": "fit-journey",
    "agile&scrum": "agile-scrum",
    "開発方法論": "dev-method",
    "project position": "fit-journey",
    "エンジニアのコミュニケーション": "eng-comms",
    "AIモデル比較": "ai-models",
}


def _blog_categories():
    return SITE_CONFIG.get("blog_categories", {})


def _clean_md(text):
    text = re.sub(r"^```[a-z]*\n", "", text)
    text = re.sub(r"\n```$", "", text)
    if "---" in text and not text.startswith("---"):
        text = "---" + text.split("---", 1)[1]
    return text.strip()


_BRAND_SUFFIX_RE = re.compile(r"\s*(?:—|–|-|\||｜)\s*OKPy\s*$")


def _clean_title(text):
    """Drop a trailing '— OKPy' / '| OKPy' that some titles carry.

    The page template already appends '— OKPy', so these titles rendered
    as '… — OKPy — OKPy' in <title> and showed the brand inside the H1.
    """
    text = str(text or "").strip()
    if len(text) > 1 and text[0] == text[-1] and text[0] in "'\"":
        text = text[1:-1].strip()  # titles saved with literal quotes
    return _BRAND_SUFFIX_RE.sub("", text).strip()


_LEAKED_META_RE = re.compile(r"\A\s*---\s*json\s*\n\{.*?\n\}\s*\n---\s*\n", re.S)


def _strip_leaked_meta_block(text):
    """Drop a '---json { ... } ---' metadata block left at the top of the body.

    Career posts were generated with an extra JSON metadata block under the
    YAML frontmatter, and it rendered as raw text at the top of the article.
    """
    return _LEAKED_META_RE.sub("", text or "", count=1)


_LIST_ITEM_RE = re.compile(r"^(\s*)([-*+]|\d+\.)\s")
_BLOCK_START_RE = re.compile(r"^(\s*)(#{1,6}\s|>|```|\|)")


def _normalize_markdown_lists(text):
    """Insert blank lines before list items so python-markdown renders <ul>/<ol>."""
    lines = text.splitlines()
    if not lines:
        return text

    out = []
    for i, line in enumerate(lines):
        if i > 0 and _LIST_ITEM_RE.match(line):
            prev = lines[i - 1]
            if prev.strip() and not _LIST_ITEM_RE.match(prev) and not _BLOCK_START_RE.match(prev):
                if out and out[-1].strip():
                    out.append("")
        out.append(line)
    return "\n".join(out)


def _wrap_code_blocks(html):
    def repl(match):
        pre = match.group(0)
        if "code-block" in pre:
            return pre
        return (
            '<div class="code-block">'
            '<button type="button" class="code-copy-btn" aria-label="コードをコピー">コピー</button>'
            f"{pre}</div>"
        )

    return re.sub(r"<pre\b[^>]*>.*?</pre>", repl, html, flags=re.DOTALL | re.IGNORECASE)


def _strip_duplicate_h1(body: str, title: str) -> str:
    """Remove leading H1 when it duplicates the article title (avoids empty TOC)."""
    lines = body.splitlines()
    if not lines or not lines[0].startswith("# "):
        return body
    h1 = lines[0][2:].strip()
    h1_plain = re.sub(r"[*_`]", "", h1)
    title_plain = re.sub(r"[*_`]", "", title).strip()
    if h1_plain == title_plain or title_plain in h1_plain or h1_plain in title_plain:
        return "\n".join(lines[1:]).lstrip()
    return body


def _first_image_in_markdown(body: str) -> str:
    match = re.search(r"!\[[^\]]*\]\(([^)]+)\)", body)
    return match.group(1).strip() if match else ""


def _gcs_base() -> str:
    return SITE_CONFIG.get(
        "gcs_image_base",
        "https://storage.googleapis.com/ok-project-assets/okpy",
    ).rstrip("/")


def _public_image_url(url: str) -> str:
    """Map legacy local post images to the shared GCS bucket URL."""
    if not url:
        return ""
    url = url.strip()
    gcs_base = _gcs_base()
    local_prefixes = (
        "/static/images/posts/",
        "static/images/posts/",
    )
    for prefix in local_prefixes:
        if url.startswith(prefix):
            return f"{gcs_base}/{url[len(prefix):]}"
    return url


def _rewrite_local_post_images(text: str) -> str:
    if not text or "/static/images/posts/" not in text:
        return text
    return text.replace("/static/images/posts/", f"{_gcs_base()}/")


def _resolve_article_cover(post, match, body: str) -> str:
    cover = str(post.get("cover") or match.get("cover") or "").strip()
    if not cover:
        cover = _first_image_in_markdown(body)
    return _public_image_url(cover)


_EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF]")


def _normalize_article_headings(body: str) -> str:
    """Promote deep Hatena-style headings (####/#####/######) to h2/h3."""
    out: list[str] = []
    for line in body.splitlines():
        match = re.match(r"^(#{4,6})\s+(.+)$", line)
        if not match:
            out.append(line)
            continue
        level = len(match.group(1))
        text = match.group(2).strip()
        if level == 4 and "完全ガイド" in text and _EMOJI_RE.search(text):
            continue
        if level == 5 and _is_numbered_section(text):
            out.append(f"## {text}")
        elif level == 6:
            out.append(f"### {text}")
        elif level == 4 and _is_numbered_section(text):
            out.append(f"## {text}")
        else:
            out.append(line)
    return "\n".join(out)


def _toc_root_ul_inner(toc_html: str) -> str:
    """Inner HTML of the outermost <ul> in toc_html, skipping past any nested <ul>s."""
    start = toc_html.find('<div class="toc">')
    if start == -1:
        return ""
    ul_start = toc_html.find("<ul>", start)
    if ul_start == -1:
        return ""
    i = ul_start + 4
    depth = 1
    n = len(toc_html)
    while i < n and depth:
        if toc_html.startswith("<ul>", i):
            depth += 1
            i += 4
        elif toc_html.startswith("</ul>", i):
            depth -= 1
            i += 5
        else:
            i += 1
    return toc_html[ul_start + 4 : i - 5]


def _toc_top_level_items(ul_inner: str) -> list[str]:
    """Split a <ul>'s inner HTML into its top-level <li>...</li> chunks, nested <ul>s and all."""
    items: list[str] = []
    i, n = 0, len(ul_inner)
    while i < n:
        match = re.match(r"\s*<li>", ul_inner[i:])
        if not match:
            break
        i += match.end() - 4
        depth, start = 0, i
        while i < n:
            if ul_inner.startswith("<li>", i):
                depth += 1
                i += 4
            elif ul_inner.startswith("</li>", i):
                depth -= 1
                i += 5
                if depth == 0:
                    break
            else:
                i += 1
        items.append(ul_inner[start:i])
    return items


def _is_numbered_section(text: str) -> bool:
    """True if a heading starts with (or is a label followed by) a "N." marker."""
    text = text.strip()
    return bool(re.match(r"^\d+\.", text)) or bool(
        re.match(r"^(?:\S+\s+)+\d+\.\s", text)
    )


def _simplify_toc(toc_html: str) -> str:
    """Keep numbered section titles; flatten nested TOC when needed."""
    if not toc_html:
        return ""

    links = re.findall(r'<li><a href="([^"]+)">([^<]+)</a>', toc_html)
    numbered = [(href, text) for href, text in links if _is_numbered_section(text)]
    if numbered:
        items = "\n".join(
            f'<li><a href="{href}">{text}</a></li>' for href, text in numbered
        )
        return f'<div class="toc">\n<ul>\n{items}\n</ul>\n</div>'

    ul_inner = _toc_root_ul_inner(toc_html)
    if not ul_inner:
        return toc_html

    flat: list[str] = []
    for li in _toc_top_level_items(ul_inner):
        li_flat = re.sub(r"<ul>.*?</ul>", "", li, flags=re.DOTALL).strip()
        anchor = re.search(r"<a[^>]*>([^<]+)</a>", li_flat)
        if anchor:
            flat.append(li_flat)

    if not flat:
        return ""
    items = "\n".join(flat)
    return f'<div class="toc">\n<ul>\n{items}\n</ul>\n</div>'


def _toc_has_entries(toc_html: str) -> bool:
    if not toc_html:
        return False
    return bool(re.search(r"<li\b", toc_html))


def _site_base() -> str:
    return SITE_CONFIG["site_url"].rstrip("/")


def _absolute_url(path_or_url):
    if not path_or_url:
        return ""
    if path_or_url.startswith("http://") or path_or_url.startswith("https://"):
        return path_or_url
    return f"{_site_base()}/{path_or_url.lstrip('/')}"


GONE_PATHS = frozenset()


def load_gone_paths():
    """Paths of posts that were removed on purpose; served as 410 Gone."""
    global GONE_PATHS
    paths = set()
    if os.path.isfile(GONE_CSV):
        with open(GONE_CSV, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                path = (row.get("path") or "").strip()
                if path:
                    paths.add(path if path.startswith("/") else "/" + path)
    GONE_PATHS = frozenset(paths)


def load_redirects():
    global REDIRECT_MAP
    REDIRECT_MAP = {}
    if not os.path.isfile(REDIRECTS_CSV):
        return
    try:
        with open(REDIRECTS_CSV, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                old = (row.get("old_path") or row.get("old_url") or "").strip()
                new = (row.get("new_url") or row.get("new_path") or "").strip()
                if not old or not new:
                    continue
                if old.startswith("http"):
                    parsed = urllib.parse.urlparse(old)
                    old = parsed.path or "/"
                if not old.startswith("/"):
                    old = "/" + old
                REDIRECT_MAP[old] = new

        # Alias /entry/.../090000_1 → also accept /entry/.../090000 (Hatena variants)
        extras = {}
        for old, new in REDIRECT_MAP.items():
            m = re.match(r"^(/entry/\d{4}/\d{2}/\d{2}/\d{6})_\d+$", old)
            if m and m.group(1) not in REDIRECT_MAP:
                extras[m.group(1)] = new
        REDIRECT_MAP.update(extras)
        print(f"✅ Redirect rules loaded: {len(REDIRECT_MAP)}")
    except Exception as e:
        print(f"❌ Redirect load error: {e}")


def _legacy_archive_redirect(path: str):
    """Map Hatena archive URLs to home or a blog category."""
    prefix = "/archive/category/"
    if path.startswith(prefix):
        raw = path[len(prefix) :]
        name = urllib.parse.unquote(raw.split("/")[0]).strip()
        cat = ARCHIVE_CATEGORY_MAP.get(name.lower()) or ARCHIVE_CATEGORY_MAP.get(name)
        if cat and cat in _blog_categories():
            return redirect(f"/category/{cat}", code=301)
    return redirect("/", code=301)


def _strip_page_query_redirect():
    """Collapse Hatena ?page= soft-duplicates onto the clean path."""
    if "page" not in request.args:
        return None
    args = request.args.to_dict(flat=True)
    args.pop("page", None)
    path = request.path or "/"
    if args:
        return redirect(f"{path}?{urllib.parse.urlencode(args)}", code=301)
    return redirect(path, code=301)


def _load_frontmatter_post(path):
    with open(path, "r", encoding="utf-8") as f:
        raw = _clean_md(f.read())
    return frontmatter.loads(raw)


def load_posts():
    global CACHED_POSTS
    posts = []
    if not os.path.isdir(POST_DIR):
        CACHED_POSTS = []
        return

    for fpath in glob.glob(os.path.join(POST_DIR, "**", "*.md"), recursive=True):
        try:
            post = _load_frontmatter_post(fpath)
            basename = os.path.basename(fpath).replace(".md", "")
            slug = str(post.get("slug") or basename).strip()
            category = str(post.get("category") or "python").strip().lower()
            if category not in _blog_categories():
                category = "python"
            cover = str(post.get("cover") or "").strip()
            if not cover:
                cover = _first_image_in_markdown(post.content or "")
            cover = _public_image_url(cover)
            posts.append(
                {
                    "slug": slug,
                    "title": _clean_title(post.get("title") or slug),
                    "summary": str(post.get("summary") or ""),
                    "date": str(post.get("date") or "2026-01-01"),
                    "category": category,
                    "cover": cover,
                    "lang": str(post.get("lang") or SITE_CONFIG.get("default_lang", "ja")),
                    "path": fpath,
                }
            )
        except Exception as e:
            print(f"⚠️ Skip post {fpath}: {e}")

    posts.sort(key=lambda x: x["date"], reverse=True)
    CACHED_POSTS = posts
    print(f"✅ Posts loaded: {len(CACHED_POSTS)}")


def _posts_for_category(category=None):
    if not category:
        return CACHED_POSTS
    return [p for p in CACHED_POSTS if p["category"] == category]


def _mixed_feed_posts():
    return [p for p in CACHED_POSTS if p["category"] not in HOME_FEED_EXCLUDE]


def _category_counts():
    cats = _blog_categories()
    counts = {k: len(_posts_for_category(k)) for k in cats}
    counts["all"] = len(CACHED_POSTS)
    return counts


def _footer_ctx():
    cats = _blog_categories()
    return {
        "site": SITE_CONFIG,
        "categories": cats,
        "category_counts": _category_counts(),
        "category_thumbnails": category_thumbnails(CACHED_POSTS, cats),
        "category_cover_pools": category_cover_pool(CACHED_POSTS, cats),
    }


@app.before_request
def apply_legacy_redirects():
    path = request.path

    # Dead Hatena surfaces → consolidate crawl budget
    if path == "/archive" or path.startswith("/archive/"):
        return _legacy_archive_redirect(path)
    if path == "/rss" or path.startswith("/rss/"):
        return redirect("/", code=301)

    if path in REDIRECT_MAP:
        return redirect(REDIRECT_MAP[path], code=301)
    if path in GONE_PATHS:
        return Response("This article has been removed.", status=410, mimetype="text/plain")
    if path != "/" and path.endswith("/"):
        trimmed = path.rstrip("/") or "/"
        if trimmed in REDIRECT_MAP:
            return redirect(REDIRECT_MAP[trimmed], code=301)
    if path != "/" and not path.endswith("/"):
        alt = path + "/"
        if alt in REDIRECT_MAP:
            return redirect(REDIRECT_MAP[alt], code=301)

    # Unmapped /entry/... (deleted or never imported) → home
    if path.startswith("/entry/"):
        return redirect("/", code=301)

    # /?page=TIMESTAMP soft-duplicates of the homepage (and other paths)
    page_redir = _strip_page_query_redirect()
    if page_redir is not None:
        return page_redir


load_redirects()
load_gone_paths()
load_posts()


def _default_og_image():
    return _absolute_url("/static/images/logo.png")


@app.route("/")
def index():
    cats = _blog_categories()
    home_cats = ordered_home_categories(cats)
    ctx = _footer_ctx()
    pools = ctx["category_cover_pools"]
    feed = _mixed_feed_posts()
    latest = apply_card_covers(diverse_latest_posts(feed, HOME_LATEST_LIMIT), pools)
    by_cat = {
        key: apply_card_covers(posts, pools)
        for key, posts in posts_by_category(CACHED_POSTS, home_cats, HOME_CAT_LIMIT).items()
    }
    return render_template(
        "blog_index.html",
        latest_posts=latest,
        posts_by_category=by_cat,
        posts=latest,
        home_categories=home_cats,
        it_trends=load_it_trends(),
        wall_items=load_home_wall(),
        active_category=None,
        canonical=_absolute_url("/"),
        og_image=_default_og_image(),
        **ctx,
    )


@app.route("/cloud-map")
def cloud_service_map():
    ctx = _footer_ctx()
    sections = _hubs.cloud_sections(CACHED_POSTS)
    return render_template(
        "cloud_map.html",
        sections=sections,
        row_count=sum(len(s["rows"]) for s in sections),
        guides=_hubs.resolve(_hubs.CLOUD_GUIDES, CACHED_POSTS),
        active_category="cloud",
        canonical=_absolute_url("/cloud-map"),
        og_image=_default_og_image(),
        **ctx,
    )


@app.route("/python-libraries")
def python_library_hub():
    ctx = _footer_ctx()
    sections = _hubs.python_sections(CACHED_POSTS)
    return render_template(
        "python_libraries.html",
        sections=sections,
        active_category="python",
        canonical=_absolute_url("/python-libraries"),
        og_image=_default_og_image(),
        **ctx,
    )


@app.route("/category/career/mbti")
def career_mbti_index():
    ctx = _footer_ctx()
    canonical = _absolute_url("/category/career/mbti")
    amazon_ctx = amazon_banner_context("career")
    return render_template(
        "mbti_index.html",
        mbti_types=list_mbti_types(),
        active_category="career",
        canonical=canonical,
        og_image=_default_og_image(),
        **amazon_ctx,
        **ctx,
    )


@app.route("/category/career/mbti/<code>")
def career_mbti_type(code):
    career_posts = _posts_for_category("career")
    mbti = get_mbti_type(code, career_posts)
    if not mbti:
        abort(404)
    ctx = _footer_ctx()
    canonical = _absolute_url(f"/category/career/mbti/{mbti['code']}")
    amazon_ctx = amazon_banner_context("career")
    return render_template(
        "mbti_type.html",
        mbti=mbti,
        active_category="career",
        canonical=canonical,
        og_image=_default_og_image(),
        **amazon_ctx,
        **ctx,
    )


@app.route("/category/<category>")
def category_list(category):
    cats = _blog_categories()
    if category not in cats:
        abort(404)
    ctx = _footer_ctx()
    canonical = _absolute_url(f"/category/{category}")
    amazon_ctx = amazon_banner_context(category)
    thumb = (ctx.get("category_thumbnails") or {}).get(category) or ""
    og_image = _absolute_url(thumb) if thumb else _default_og_image()
    return render_template(
        "blog_index.html",
        posts=apply_card_covers(_posts_for_category(category), ctx["category_cover_pools"]),
        active_category=category,
        canonical=canonical,
        og_image=og_image,
        **amazon_ctx,
        **ctx,
    )


@app.route("/blog/<slug>")
def blog_post(slug):
    match = next((p for p in CACHED_POSTS if p["slug"] == slug), None)
    if not match:
        abort(404)

    post = _load_frontmatter_post(match["path"])
    body = _strip_leaked_meta_block(post.content.replace("```markdown", "").strip())
    body = _normalize_markdown_lists(body)
    body = _rewrite_local_post_images(body)
    title = _clean_title(post.get("title") or slug)
    body = _strip_duplicate_h1(body, title)
    body = _normalize_article_headings(body)
    cover = _resolve_article_cover(post, match, body)
    if cover:
        body = re.sub(
            rf"!\[[^\]]*\]\({re.escape(cover)}\)\s*\n?",
            "",
            body,
            count=1,
        )
    cats = _blog_categories()
    if not cover:
        cover = fallback_cover_for_post(
            match, category_cover_pool(CACHED_POSTS, cats)
        )
    md = markdown.Markdown(
        extensions=["tables", "toc", "fenced_code"],
        extension_configs={"toc": {"permalink": False, "toc_depth": 6}},
    )
    content_html = _wrap_code_blocks(md.convert(body))
    toc_html = _simplify_toc(md.toc) if _toc_has_entries(md.toc) else ""

    plain_text = re.sub(r"<[^>]+>", "", body)
    char_count = len(re.sub(r"\s", "", plain_text))
    cjk_count = len(_CJK_CHAR_RE.findall(plain_text))
    if char_count and cjk_count / char_count > 0.3:
        read_minutes = max(1, round(char_count / JA_CHARS_PER_MINUTE))
    else:
        word_count = len(plain_text.split())
        read_minutes = max(1, round(word_count / 400))
    category = match["category"]
    cat_meta = _blog_categories().get(category, {})
    canonical = _absolute_url(f"/blog/{slug}")
    cover_abs = _absolute_url(cover) if cover else ""
    amazon_ctx = amazon_banner_context(category)
    career_mbti_types = types_for_career(slug) if category == "career" else []
    ctx = _footer_ctx()
    related_posts = apply_card_covers(
        related_posts_for(match, CACHED_POSTS),
        ctx["category_cover_pools"],
    )

    return render_template(
        "blog_post.html",
        title=title,
        content=content_html,
        toc=toc_html,
        read_minutes=read_minutes,
        post=post,
        cover=cover,
        cover_abs=cover_abs,
        slug=slug,
        category=category,
        category_label=cat_meta.get("label", category),
        category_emoji=cat_meta.get("emoji", ""),
        canonical=canonical,
        career_mbti_types=career_mbti_types,
        related_posts=related_posts,
        **amazon_ctx,
        **ctx,
    )


@app.route("/guide")
@app.route("/guide/<path:_rest>")
def legacy_guide_redirect(_rest=None):
    return redirect("/", code=301)


@app.route("/item/<path:_rest>")
def legacy_item_redirect(_rest=None):
    return redirect("/", code=301)


@app.route("/robots.txt")
def robots_txt():
    base = _site_base()
    content = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /api/\n"
        f"Sitemap: {base}/sitemap.xml\n"
    )
    return Response(content, mimetype="text/plain")


@app.route("/ads.txt")
def ads_txt():
    return send_from_directory(STATIC_DIR, "ads.txt", mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap_xml():
    base = _site_base()
    today = datetime.now().strftime("%Y-%m-%d")
    urls = [f"{base}/", f"{base}/guide/agentic-system", f"{base}/wall", f"{base}/cloud-map", f"{base}/python-libraries"]
    for cat in _blog_categories():
        urls.append(f"{base}/category/{cat}")
    urls.append(f"{base}/category/career/mbti")
    for code in all_mbti_type_codes():
        urls.append(f"{base}/category/career/mbti/{code}")
    for p in CACHED_POSTS:
        urls.append(f"{base}/blog/{p['slug']}")

    nodes = []
    for i, loc in enumerate(urls):
        # Home + special guide slightly higher priority
        priority = "1.0" if i == 0 else ("0.9" if i == 1 else "0.8")
        nodes.append(
            f"<url><loc>{loc}</loc><lastmod>{today}</lastmod>"
            f"<changefreq>weekly</changefreq><priority>{priority}</priority></url>"
        )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(nodes)
        + "</urlset>"
    )
    return Response(xml, mimetype="application/xml")


@app.route("/guide/agentic-system")
@app.route("/guide/agentic-system/")
def guide_agentic_system():
    """Interactive special: agentic AI system map (EN/JA/KO)."""
    return send_from_directory(
        os.path.join(STATIC_DIR, "guides"),
        "agentic-system.html",
        mimetype="text/html",
    )


@app.route("/wall", methods=["GET", "POST"])
def wall_page():
    submitted = False
    error = ""
    form_type = "memo"
    form_text = ""
    form_url = ""
    form_name = ""
    if request.method == "POST":
        form_type = (request.form.get("type") or "memo").strip()
        form_text = request.form.get("text") or ""
        form_url = request.form.get("url") or ""
        form_name = request.form.get("name") or ""
        fields, error = validate_submission(
            kind=form_type,
            text=form_text,
            url=form_url,
            name=form_name,
            honeypot=request.form.get("website") or "",
        )
        if fields:
            ok, error = enqueue_submission(fields, ip=request.remote_addr or "")
            if ok:
                submitted = True
                form_type = "memo"
                form_text = ""
                form_url = ""
                form_name = ""
    return render_template(
        "wall.html",
        wall_items=load_approved(),
        submitted=submitted,
        error=error,
        form_type=form_type,
        form_text=form_text,
        form_url=form_url,
        form_name=form_name,
        canonical=_absolute_url("/wall"),
        og_image=_default_og_image(),
        **_footer_ctx(),
    )


@app.route("/about.html")
def about():
    return render_template("about.html", **_footer_ctx())


@app.route("/privacy.html")
def privacy():
    return render_template("privacy.html", site=SITE_CONFIG)


@app.route("/contact.html")
@app.route("/contact")
def contact():
    return render_template("contact.html", site=SITE_CONFIG)


@app.route("/favicon.ico")
@app.route("/favicon-32x32.png")
@app.route("/apple-touch-icon.png")
def serve_favicons():
    image_dir = os.path.join(STATIC_DIR, "images")
    filename = request.path.lstrip("/")
    local_path = os.path.join(image_dir, filename)
    if os.path.exists(local_path):
        return send_from_directory(image_dir, filename)
    abort(404)


@app.route("/site.webmanifest")
def webmanifest():
    manifest_path = os.path.join(STATIC_DIR, "site.webmanifest")
    if os.path.exists(manifest_path):
        with open(manifest_path, "r", encoding="utf-8") as f:
            return Response(f.read(), mimetype="application/manifest+json")
    return Response('{"name":"OKPy","icons":[]}', mimetype="application/manifest+json")


# Anonymous visit log for Starful HQ「이용자 보기」(visitkit).
try:
    from visitkit.flask_api import register_visitlog
except ImportError:
    import sys
    sys.path.insert(0, os.path.dirname(BASE_DIR))
    from visitkit.flask_api import register_visitlog
register_visitlog(app, site_id="okpy", db_path=os.path.join(DATA_DIR, "visitlog.sqlite3"))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
