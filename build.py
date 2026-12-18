#!/usr/bin/env python3
"""Static site builder from a single source of truth: src/data/site.json.

Writes index.html, projects.html, projects/<id>.html and notes/electron.html.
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


def render_hero(data: dict) -> str:
    buttons = []
    for lnk in data["primary_links"]:
        if lnk["url"].startswith("mailto:"):
            buttons.append(
                f'<button type="button" id="email-btn" data-email="{escape(data["email"])}">{escape(lnk["label"])}</button>'
            )
        elif lnk.get("download"):
            buttons.append(f'<a href="{escape(lnk["url"])}" download>{escape(lnk["label"])} ↓</a>')
        else:
            buttons.append(f'<a href="{escape(lnk["url"])}"{link_attrs(lnk["url"])}>{escape(lnk["label"])}</a>')
    return (
        '<header class="hero">\n'
        f'  <h1 class="hero-name">{escape(data["name"])}</h1>\n'
        f'  <div class="hero-heading">{escape(data["heading"])}</div>\n'
        f'  <p class="hero-tagline">{escape(data["tagline"])}</p>\n'
        f'  <div class="hero-links">\n      {" ".join(buttons)}\n  </div>\n'
        "</header>"
    )


def render_about_card(about: dict) -> str:
    paras = "\n    ".join(f"<p>{escape(p)}</p>" for p in about["paragraphs"])
    cells = "\n    ".join(
        "<div>\n"
        f'      <div class="interest-name">{escape(it["name"])}</div>\n'
        f'      <div class="interest-note">{escape(it["note"])}</div>\n'
        "    </div>"
        for it in about["interests"]
    )
    motivation_html = ""
    if about.get("motivation"):
        m = about["motivation"]
        motivation_html = (
            '\n  <div class="about-motivation">\n'
            f'    <div class="about-motivation-label">{escape(m["label"])}</div>\n'
            f'    <p>{escape(m["text"])}</p>\n'
            "  </div>"
        )
    return (
        '<article class="card">\n'
        '  <div class="card-header">\n'
        f'    <h2 class="card-title">{escape(about["label"])}</h2>\n'
        "  </div>\n"
        '  <div class="card-content">\n'
        f'    <div class="card-body">\n    {paras}\n    </div>\n'
        f'    <div class="interests-grid">\n    {cells}\n    </div>'
        f"{motivation_html}\n"
        "  </div>\n"
        "</article>"
    )


def project_tile(p: dict, prefix: str) -> str:
    """One project: screenshot, title (to its page), meta, summary, links."""
    page_url = f'{prefix}projects/{p["id"]}.html'
    image = (
        f'  <a class="project-shot" href="{page_url}" aria-label="{escape(p["title"])}: details">'
        f'<img src="{prefix}{escape(p["image"])}" alt="{escape(p["image_alt"])}" loading="lazy" width="1280" height="600"></a>\n'
        if p.get("image")
        else ""
    )
    links = f'<a href="{page_url}">Details →</a> ' + anchors(p.get("links", []), prefix)
    return (
        '<div class="project-row">\n'
        f"{image}"
        '  <div class="project-row-head">\n'
        f'    <a class="project-row-title" href="{page_url}">{escape(p["title"])}</a>\n'
        f'    <span class="project-row-meta">{escape(p["meta"])}</span>\n'
        "  </div>\n"
        f'  <p class="project-row-desc">{escape(p["summary"])}</p>\n'
        f'  <div class="project-row-links">{links}</div>\n'
        "</div>"
    )


def render_projects_card(projects: list[dict]) -> str:
    tiles = "\n    ".join(project_tile(p, "") for p in projects if p.get("featured"))
    return (
        '<article class="card">\n'
        '  <div class="card-header">\n'
        '    <h2 class="card-title">Open-source projects</h2>\n'
        "  </div>\n"
        '  <div class="card-content">\n'
        f'    <div class="project-list">\n    {tiles}\n    </div>\n'
        "  </div>\n"
        "</article>"
    )


def render_cards(sections: list[dict], panel_id: str = "") -> str:
    cards = []
    for s in sections:
        body_html = ""
        if s.get("paragraphs"):
            paras = "\n        ".join(f"<p>{escape(p)}</p>" for p in s["paragraphs"])
            body_html = f'\n    <div class="card-body">\n        {paras}\n    </div>'

        items_html = ""
        if s.get("items"):
            rows = []
            for it in s["items"]:
                item_links = f'\n  <div class="project-row-links">{anchors(it["links"])}</div>' if it.get("links") else ""
                role_html = f' · <span class="project-row-role">{escape(it["role"])}</span>' if it.get("role") else ""
                meta_html = f'\n    <span class="project-row-meta">{escape(it["meta"])}</span>' if it.get("meta") else ""
                rows.append(
                    '<div class="project-row">\n'
                    '  <div class="project-row-head">\n'
                    f'    <span class="project-row-title">{escape(it["company"])}{role_html}</span>'
                    f"{meta_html}\n"
                    "  </div>\n"
                    f'  <p class="project-row-desc{" has-links" if item_links else ""}">{escape(it["highlight"])}</p>'
                    f"{item_links}\n"
                    "</div>"
                )
            top_gap = " spaced" if body_html else ""
            items_html = f'\n    <div class="project-list{top_gap}">\n      {" ".join(rows)}\n    </div>'

        links_html = f'\n      <div class="card-links">{anchors(s["links"])}</div>' if s.get("links") else ""
        cards.append(
            f'<article{"" if s["id"] == panel_id else f" id=\"{escape(s['id'])}\""} class="card">\n'
            '  <div class="card-header">\n'
            f'    <h2 class="card-title">{escape(s["label"])}</h2>\n'
            "  </div>\n"
            '  <div class="card-content">'
            f"{body_html}{items_html}{links_html}\n"
            "  </div>\n"
            "</article>"
        )
    return "\n\n      ".join(cards)


def render_contact_card(contact: dict) -> str:
    rows = []
    for l in contact["links"]:
        url, text = l["url"], escape(l.get("text") or l["url"])
        if l.get("download"):
            value = f'<a href="{escape(url)}" download>{text} ↓</a>'
        else:
            value = f'<a href="{escape(url)}"{link_attrs(url)}>{text}</a>'
        if url.startswith("mailto:"):
            value += f' <button type="button" class="copy-btn" data-copy="{escape(url[len("mailto:"):])}">Copy</button>'
        rows.append(
            '<li class="contact-row">\n'
            f'        <span class="contact-label">{escape(l["label"])}</span>\n'
            f'        <span class="contact-value">{value}</span>\n'
            "      </li>"
        )
    return (
        '<article class="card">\n'
        '  <div class="card-header">\n'
        f'    <h2 class="card-title">{escape(contact["label"])}</h2>\n'
        "  </div>\n"
        '  <div class="card-content">\n'
        f'    <ul class="contact-list">\n      {"\n      ".join(rows)}\n    </ul>\n'
        "  </div>\n"
        "</article>"
    )


def tab_panels(data: dict) -> list[tuple[dict, str]]:
    """Each tab in site.json's order with its panel's cards; a tab with no content is left out."""
    sections = {s["id"]: s for s in data["sections"]}
    out = []
    for t in data["tabs"]:
        if t["id"] == "projects":
            html = render_projects_card(data["projects"])
        elif t["id"] == "about":
            html = render_about_card(data["about_card"])
        elif t["id"] == "contact":
            html = render_contact_card(data["contact"])
        else:
            chosen = [sections[i] for i in t.get("sections", []) if i in sections and (sections[i].get("items") or sections[i].get("paragraphs"))]
            if not chosen:
                continue
            html = render_cards(chosen, t["id"])
        out.append((t, html))
    return out


def render_tabs(panels: list[tuple[dict, str]]) -> str:
    """Links that jump to each section; the script turns them into a tablist (progressive enhancement)."""
    links = "\n      ".join(
        f'<a href="#{escape(t["id"])}" id="tab-{escape(t["id"])}" class="tab">{escape(t["label"])}</a>' for t, _ in panels
    )
    nav = f'<nav class="tabs" aria-label="Sections">\n      {links}\n    </nav>'
    sections = "\n\n    ".join(
        f'<section id="{escape(t["id"])}" class="tab-panel cards-stack" aria-labelledby="tab-{escape(t["id"])}">\n      {html}\n    </section>'
        for t, html in panels
    )
    return f"{nav}\n\n    {sections}"


def build_index(data: dict, inline_css: str) -> None:
    layout = (ROOT / "src" / "components" / "layout.html").read_text(encoding="utf-8")
    title = f'{data["name"]} — {data["heading"]}'
    head_html = head(data, title=title, description=data["about_card"]["paragraphs"][0], path="", prefix="")
    html = (
        layout.replace("{{HEAD}}", head_html)
        .replace("{{INLINE_CSS}}", inline_css)
        .replace("{{HERO_SECTION}}", render_hero(data))
        .replace("{{TABS}}", render_tabs(tab_panels(data)))
    )
    write("index.html", html)


def project_names(data: dict) -> str:
    names = [p["title"] for p in data["projects"]]
    return ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else "".join(names)


def build_projects_page(data: dict, inline_css: str) -> None:
    tiles = "\n      ".join(project_tile(p, "") for p in data["projects"])
    body = f"""    <p class="back"><a href="index.html">← Home</a></p>
    <header class="hero hero-small">
      <h1 class="hero-name">Projects</h1>
      <p class="hero-intro">Open-source frameworks, the apps built on them, and tools.</p>
    </header>
    <div class="project-list">
      {tiles}
    </div>"""
    head_html = head(
        data,
        title=f'Projects — {data["name"]}',
        description=f'Open-source frameworks, apps and tools by {data["name"]}: {project_names(data)}.',
        path="projects.html",
        prefix="",
    )
    write("projects.html", page(data, inline_css, head_html=head_html, body=body))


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
    body = f"""    <p class="back"><a href="{prefix}index.html">← Home</a> · <a href="{prefix}projects.html">All projects</a></p>
    <header class="hero hero-small">
      <h1 class="hero-name">{escape(p["title"])}</h1>
      <p class="hero-tagline">{escape(p["meta"])}</p>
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
        <p>Out of the box, the server provides users, tokens, roles and permissions, CRUD/filtering/relations/grouping/import/export on any table, user messaging, API logging, and built-in inspection pages (<code>/page/api</code>, <code>/page/monitor</code>, and <code>electron pgweb</code>).</p>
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
    paths = ["", "projects.html", *[f'projects/{p["id"]}.html' for p in data["projects"]], "notes/electron.html"]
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
    build_projects_page(data, inline_css)
    for p in data["projects"]:
        build_project_page(data, inline_css, p)
    build_electron_note(data, inline_css)
    build_sitemap(data)


if __name__ == "__main__":
    main()
