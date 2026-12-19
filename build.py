#!/usr/bin/env python3
"""Static site builder from a single source of truth: src/data/site.json.

Writes index.html, projects/<id>.html, notes/electron.html, the sitemap, and projects.html (a redirect to the Projects tab).
"""

from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).parent
FONTS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Newsreader:opsz,wght@6..72,500;6..72,600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">'
)


def link_attrs(url: str) -> str:
    return ' target="_blank" rel="noopener"' if url.startswith("http") else ""


def rel(url: str, prefix: str) -> str:
    """A site-relative url as seen from a page `prefix` levels down ("" or "../")."""
    if url.startswith(("http", "mailto:", "#")):
        return url
    return prefix + url


def head(data: dict, *, title: str, description: str, path: str, prefix: str, image: str | None = None) -> str:
    """The <head> meta every page shares: description, canonical, link previews, favicon."""
    site = data["site_url"].rstrip("/")
    url = f"{site}/{path}" if path else f"{site}/"
    image_url = f"{site}/{image or 'assets/og.jpg'}"
    t, d = escape(title), escape(description)
    return (
        f"<title>{t}</title>\n"
        f'  <meta name="description" content="{d}">\n'
        f'  <link rel="canonical" href="{escape(url)}">\n'
        f'  <link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">\n'
        f'  <meta property="og:type" content="website">\n'
        f'  <meta property="og:url" content="{escape(url)}">\n'
        f'  <meta property="og:title" content="{t}">\n'
        f'  <meta property="og:description" content="{d}">\n'
        f'  <meta property="og:image" content="{escape(image_url)}">\n'
        f'  <meta name="twitter:card" content="summary_large_image">\n'
        f'  <meta name="twitter:title" content="{t}">\n'
        f'  <meta name="twitter:description" content="{d}">\n'
        f'  <meta name="twitter:image" content="{escape(image_url)}">\n'
        f"  {FONTS}"
    )


def page(data: dict, inline_css: str, *, head_html: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="color-scheme" content="light dark">
  {head_html}
  <style>
{inline_css}
  </style>
</head>
<body>
  <main class="container">
{body}
  </main>
</body>
</html>
"""


def anchors(links: list[dict], prefix: str = "") -> str:
    return " ".join(
        f'<a href="{escape(rel(l["url"], prefix))}"{link_attrs(l["url"])}>{escape(l["label"])} ↗</a>'
        for l in links
    )


ICONS = {
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>',
    "download": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v11m-5-5 5 5 5-5M5 20h14"/></svg>',
    "github": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 .3a12 12 0 0 0-3.8 23.4c.6.1.8-.3.8-.6v-2.2c-3.3.7-4-1.4-4-1.4-.6-1.4-1.4-1.8-1.4-1.8-1-.7.1-.7.1-.7 1.2.1 1.8 1.2 1.8 1.2 1 1.8 2.8 1.3 3.5 1 .1-.8.4-1.3.7-1.6-2.7-.3-5.5-1.3-5.5-6 0-1.2.5-2.3 1.3-3.1-.2-.4-.6-1.6.1-3.2 0 0 1-.3 3.3 1.2a11.5 11.5 0 0 1 6 0C17.3 4.7 18.3 5 18.3 5c.7 1.6.2 2.9.1 3.2.8.8 1.3 1.9 1.3 3.1 0 4.6-2.8 5.6-5.5 5.9.4.4.8 1.1.8 2.2v3.3c0 .3.2.7.8.6A12 12 0 0 0 12 .3"/></svg>',
    "linkedin": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/></svg>',
}


def email(data: dict) -> str:
    return next(l["url"][len("mailto:"):] for l in data["links"] if l["url"].startswith("mailto:"))


def render_hero(data: dict) -> str:
    """Name, heading, and the contact links: the one place they are shown."""
    buttons = []
    for lnk in data["links"]:
        label = f'{ICONS[lnk["icon"]]}<span>{escape(lnk["label"])}</span>'
        if lnk["url"].startswith("mailto:"):
            buttons.append(f'<button type="button" id="email-btn" data-email="{escape(email(data))}" title="Copy {escape(email(data))}">{label}</button>')
        elif lnk.get("download"):
            buttons.append(f'<a href="{escape(lnk["url"])}" download>{label}</a>')
        else:
            buttons.append(f'<a href="{escape(lnk["url"])}"{link_attrs(lnk["url"])}>{label}</a>')
    return (
        '<header class="hero">\n'
        f'  <h1 class="hero-name">{escape(data["name"])}</h1>\n'
        f'  <div class="hero-heading">{escape(data["heading"])}</div>\n'
        f'  <p class="hero-tagline">{escape(data["tagline"])}</p>\n'
        f'  <div class="hero-links">\n      {" ".join(buttons)}\n  </div>\n'
        "</header>"
    )


def card(inner: str, *, cls: str = "") -> str:
    return f'<article class="card{" " + cls if cls else ""}">\n  <div class="card-content">\n{inner}\n  </div>\n</article>'


def render_about(about: dict) -> str:
    """About as cards: who I am, then one card per interest, then what I am doing now."""
    paras = "\n    ".join(f"<p>{escape(x)}</p>" for x in about["paragraphs"])
    cards = [card(f'    <div class="card-body">\n    {paras}\n    </div>')]
    interests = "\n".join(
        card(f'    <div class="interest-name">{escape(it["name"])}</div>\n    <div class="interest-note">{escape(it["note"])}</div>', cls="card-small")
        for it in about["interests"]
    )
    cards.append(f'<div class="cards-grid">\n{interests}\n</div>')
    if about.get("motivation"):
        m = about["motivation"]
        cards.append(card(f'    <div class="about-motivation-label">{escape(m["label"])}</div>\n    <p class="item-text">{escape(m["text"])}</p>'))
    return "\n\n      ".join(cards)


def chips(p: dict) -> str:
    """The kind of project, then its stack."""
    tags = "".join(f'<span class="chip">{escape(t)}</span>' for t in p["tags"])
    return f'<span class="chip">{escape(p["kind"])}</span>{tags}'


def project_tile(p: dict, prefix: str) -> str:
    """One project as its own card: name, one line, screenshot, tags, buttons (About opens its page)."""
    page_url = f'{prefix}projects/{p["id"]}.html'
    buttons = f'<a class="pill" href="{page_url}" target="_blank" rel="noopener">About ↗</a>' + "".join(
        f'<a class="pill" href="{escape(rel(l["url"], prefix))}"{link_attrs(l["url"])}>{escape(l["label"])} ↗</a>' for l in p.get("links", [])
    )
    image = (
        f'  <div class="project-shot"><img src="{prefix}{escape(p["image"])}" alt="{escape(p["image_alt"])}" loading="lazy" width="1280" height="600"></div>\n'
        if p.get("image")
        else ""
    )
    return card(
        f'  <h3 class="project-title">{escape(p["title"])}</h3>\n'
        f'  <p class="project-tagline">{escape(p["tagline"])}</p>\n'
        f"{image}"
        f'  <div class="chips">{chips(p)}</div>\n'
        f'  <div class="pills">{buttons}</div>',
        cls="project-card",
    )


def points(items: list[str]) -> str:
    """One point is a sentence; more are a list."""
    if len(items) == 1:
        return f'<p class="item-text">{escape(items[0])}</p>'
    return '<ul class="item-points">' + "".join(f"<li>{escape(x)}</li>" for x in items) + "</ul>"


def item_card(it: dict) -> str:
    """A job, the startup, a creative pursuit or a school: its own simple card; dates and place on the header's right."""
    role_html = f'<span class="item-role">{escape(it["role"])}</span>' if it.get("role") else ""
    when = " · ".join(escape(x) for x in (it.get("period"), it.get("place")) if x)
    now = " now" if it.get("period", "").endswith("Present") else ""
    when_html = f'<span class="item-when{now}">{when}</span>' if when else ""
    links_html = f'\n  <div class="item-links">{anchors(it["links"])}</div>' if it.get("links") else ""
    return card(
        f'  <div class="item-head"><div><span class="item-name">{escape(it["company"])}</span>{role_html}</div>{when_html}</div>\n'
        f'  {points(it["points"])}{links_html}'
    )


def render_section(s: dict) -> str:
    intro = "".join(f'<p class="panel-intro">{escape(x)}</p>\n      ' for x in s.get("intro", []))
    return intro + "\n\n      ".join(item_card(it) for it in s["items"])


def tab_panels(data: dict) -> list[tuple[dict, str]]:
    """Each tab in site.json's order with its cards; a tab with no content is left out."""
    sections = {s["id"]: s for s in data["sections"]}
    out = []
    for t in data["tabs"]:
        if t["id"] == "projects":
            html = "\n\n      ".join(project_tile(p, "") for p in data["projects"])
        elif t["id"] == "about":
            html = render_about(data["about"])
        elif sections.get(t["id"], {}).get("items"):
            html = render_section(sections[t["id"]])
        else:
            continue
        out.append((t, html))
    return out


def render_tabs(panels: list[tuple[dict, str]]) -> str:
    """Links that jump to each section; the script turns them into a tablist (progressive enhancement)."""
    links = "\n      ".join(
        f'<a href="#{escape(t["id"])}" id="tab-{escape(t["id"])}" class="tab">{escape(t["label"])}</a>' for t, _ in panels
    )
    nav = f'<nav class="tabs" aria-label="Sections">\n      {links}\n    </nav>'
    sections = "\n\n    ".join(
        f'<section id="{escape(t["id"])}" class="tab-panel cards-stack" aria-labelledby="tab-{escape(t["id"])}">\n'
        f'      {html}\n    </section>'
        for t, html in panels
    )
    return f"{nav}\n\n    {sections}"


def build_index(data: dict, inline_css: str) -> None:
    layout = (ROOT / "src" / "components" / "layout.html").read_text(encoding="utf-8")
    title = f'{data["name"]} — {data["heading"]}'
    head_html = head(data, title=title, description=data["about"]["paragraphs"][0], path="", prefix="")
    html = (
        layout.replace("{{HEAD}}", head_html)
        .replace("{{INLINE_CSS}}", inline_css)
        .replace("{{HERO_SECTION}}", render_hero(data))
        .replace("{{TABS}}", render_tabs(tab_panels(data)))
    )
    write("index.html", html)


def build_projects_redirect(data: dict) -> None:
    """The Projects tab is the one list of projects; the old projects.html address sends visitors there."""
    target = f'{data["site_url"].rstrip("/")}/#projects'
    write(
        "projects.html",
        f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Projects — {escape(data["name"])}</title>
  <link rel="canonical" href="{target}">
  <meta name="robots" content="noindex">
  <meta http-equiv="refresh" content="0; url=index.html#projects">
</head>
<body>
  <p><a href="index.html#projects">Projects</a></p>
</body>
</html>
''',
    )


def build_project_page(data: dict, inline_css: str, p: dict) -> None:
    prefix = "../"
    paras = "\n        ".join(f"<p>{escape(x)}</p>" for x in p.get("paragraphs", []))
    highlights = "\n          ".join(f"<li>{escape(x)}</li>" for x in p.get("highlights", []))
    shots = [{"src": p["image"], "alt": p["image_alt"]}] + p.get("gallery", []) if p.get("image") else []
    figures = "\n      ".join(
        f'<figure class="shot"><img src="{prefix}{escape(s["src"])}" alt="{escape(s["alt"])}" width="1280" height="600"'
        f'{"" if i == 0 else " loading=\"lazy\""}><figcaption>{escape(s["alt"])}</figcaption></figure>'
        for i, s in enumerate(shots)
    )
    run_html = (
        '\n      <div class="card-body"><h2 class="section-title">Try it</h2></div>\n'
        f'      <pre class="code"><code>{escape(p["run"])}</code></pre>'
        if p.get("run")
        else ""
    )
    body = f"""    <p class="back"><a href="{prefix}index.html">← Home</a> · <a href="{prefix}index.html#projects">All projects</a></p>
    <header class="hero hero-small">
      <h1 class="hero-name">{escape(p["title"])}</h1>
      <div class="chips">{chips(p)}</div>
      <p class="hero-intro">{escape(p["summary"])}</p>
      <div class="hero-links">{" ".join(f'<a href="{escape(rel(l["url"], prefix))}"{link_attrs(l["url"])}>{escape(l["label"])} ↗</a>' for l in p.get("links", []))}</div>
    </header>
    <section class="cards-stack">
      {figures}
      <article class="card">
        <div class="card-content">
      <div class="card-body">
        {paras}
        <h2 class="section-title">Highlights</h2>
        <ul class="highlights">
          {highlights}
        </ul>
      </div>{run_html}
        </div>
      </article>
    </section>"""
    head_html = head(
        data,
        title=f'{p["title"]} — {data["name"]}',
        description=p["summary"],
        path=f'projects/{p["id"]}.html',
        prefix=prefix,
        image=p.get("image"),
    )
    write(f'projects/{p["id"]}.html', page(data, inline_css, head_html=head_html, body=body))


def build_electron_note(data: dict, inline_css: str) -> None:
    body = """    <p class="back"><a href="../index.html">← Home</a> · <a href="../projects/electron.html">Electron</a></p>
    <article class="card">
      <div class="card-header">
        <h1 class="card-title note-title">Why Electron: One Postgres, One Server</h1>
      </div>
      <div class="card-content">
      <div class="card-body">
        <p>Most modern backends fail AI agents and small teams for the same reason: business logic, schemas, permissions, caching, and routes are scattered across dozens of files and ad-hoc services. When an agent or engineer modifies one layer, another silently drifts.</p>
        <p><strong>Electron</strong> explores a simpler first-principles model: <em>one Postgres database and one Rust server are the entire backend.</em></p>
        <p>Out of the box, the server provides users, tokens, roles and permissions, CRUD/filtering/relations/grouping/import/export on any table, user messaging, API logging, and built-in inspection pages (<code>/page/api</code> and <code>/page/monitor</code>).</p>
        <p>A project adds only its tables, access rules, and routes as declarative JSON and SQL files—checked at startup—and drops down to Rust code only where Postgres cannot do the work.</p>
        <p>For AI agents, this turns backend development from open-ended boilerplate generation into a constrained, verifiable surface: fewer moving parts, deterministic startup checks, and clear conventions documented via <code>electron guide</code> and <code>AGENTS.md</code>.</p>
      </div>
      <div class="card-links">
        <a href="https://github.com/atom36942/electron" target="_blank" rel="noopener">View Electron on GitHub ↗</a>
        <a href="../projects/electron.html">Electron project page</a>
      </div>
      </div>
    </article>"""
    head_html = head(
        data,
        title=f'Why Electron — {data["name"]}',
        description="Architecture note on Electron: a Postgres-first Rust backend server built for AI agents and minimal backend complexity.",
        path="notes/electron.html",
        prefix="../",
        image="assets/projects/electron-api.jpg",
    )
    write("notes/electron.html", page(data, inline_css, head_html=head_html, body=body))


def build_sitemap(data: dict) -> None:
    site = data["site_url"].rstrip("/")
    paths = ["", *[f'projects/{p["id"]}.html' for p in data["projects"]], "notes/electron.html"]
    urls = "\n".join(f"  <url><loc>{site}/{p}</loc></url>" for p in paths)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {site}/sitemap.xml\n")


def write(path: str, text: str) -> None:
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(f"Built {out.relative_to(ROOT)} ({len(text)} bytes)")


def main() -> None:
    data = json.loads((ROOT / "src" / "data" / "site.json").read_text(encoding="utf-8"))
    inline_css = (ROOT / "src" / "styles.css").read_text(encoding="utf-8")
    build_index(data, inline_css)
    build_projects_redirect(data)
    for p in data["projects"]:
        build_project_page(data, inline_css, p)
    build_electron_note(data, inline_css)
    build_sitemap(data)


if __name__ == "__main__":
    main()
