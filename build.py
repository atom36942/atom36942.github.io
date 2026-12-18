#!/usr/bin/env python3
"""Static site builder from a single source of truth: src/data/site.json."""

from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).parent


def render_hero(data: dict) -> str:
    buttons = []
    for lnk in data["primary_links"]:
        if lnk["url"].startswith("mailto:"):
            buttons.append(
                f'<button type="button" id="email-btn" data-email="{escape(data["email"])}">{escape(lnk["label"])}</button>'
            )
        elif lnk.get("download"):
            buttons.append(
                f'<a href="{escape(lnk["url"])}" download>{escape(lnk["label"])} ↓</a>'
            )
        elif not lnk["url"].startswith("http"):
            buttons.append(
                f'<a href="{escape(lnk["url"])}">{escape(lnk["label"])}</a>'
            )
        else:
            buttons.append(
                f'<a href="{escape(lnk["url"])}" target="_blank" rel="noopener">{escape(lnk["label"])}</a>'
            )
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
        '<div>\n'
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
        '<article id="about" class="card">\n'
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


def render_projects_card(projects: list[dict]) -> str:
    featured = [p for p in projects if p.get("featured")]
    rows = []
    for p in featured:
        links = " ".join(
            f'<a href="{escape(l["url"])}"'
            f'{"" if not l["url"].startswith("http") else " target=\"_blank\" rel=\"noopener\""}>'
            f'{escape(l["label"])} ↗</a>'
            for l in p.get("links", [])
        )
        rows.append(
            '<div class="project-row">\n'
            '  <div class="project-row-head">\n'
            f'    <span class="project-row-title">{escape(p["title"])}</span>\n'
            f'    <span class="project-row-meta">{escape(p["meta"])}</span>\n'
            "  </div>\n"
            f'  <p class="project-row-desc">{escape(p["summary"])}</p>\n'
            f'  <div class="project-row-links">{links}</div>\n'
            "</div>"
        )
    return (
        '<article id="projects" class="card">\n'
        '  <div class="card-header">\n'
        '    <h2 class="card-title">Projects</h2>\n'
        "  </div>\n"
        '  <div class="card-content">\n'
        f'    <div class="project-list">\n    {" ".join(rows)}\n    </div>\n'
        '    <div style="margin-top: 16px;">\n'
        f'      <a href="projects.html" class="btn-secondary">View all projects ({len(projects)}) →</a>\n'
        "    </div>\n"
        "  </div>\n"
        "</article>"
    )


def render_cards(sections: list[dict], projects_card: str) -> str:
    cards = [projects_card]
    for s in sections:
        body_html = ""
        if s.get("paragraphs"):
            paras = "\n        ".join(f"<p>{escape(p)}</p>" for p in s["paragraphs"])
            body_html = f'\n    <div class="card-body">\n        {paras}\n    </div>'

        items_html = ""
        if s.get("items"):
            rows = []
            for it in s["items"]:
                item_links = ""
                if it.get("links"):
                    it_anchors = " ".join(
                        f'<a href="{escape(l["url"])}" target="_blank" rel="noopener">{escape(l["label"])} ↗</a>'
                        for l in it["links"]
                    )
                    item_links = f'\n  <div class="project-row-links">{it_anchors}</div>'
                role_html = (
                    f' · <span style="font-weight: 400; color: var(--muted);">{escape(it["role"])}</span>'
                    if it.get("role")
                    else ""
                )
                meta_html = (
                    f'\n    <span class="project-row-meta">{escape(it["meta"])}</span>'
                    if it.get("meta")
                    else ""
                )
                rows.append(
                    '<div class="project-row">\n'
                    '  <div class="project-row-head">\n'
                    f'    <span class="project-row-title">{escape(it["company"])}{role_html}</span>'
                    f"{meta_html}\n"
                    "  </div>\n"
                    f'  <p class="project-row-desc" style="margin-bottom: {"6px" if item_links else "0"};">{escape(it["highlight"])}</p>'
                    f"{item_links}\n"
                    "</div>"
                )
            top_gap = ' style="margin-top: 14px;"' if body_html else ""
            items_html = f'\n    <div class="project-list"{top_gap}>\n      {" ".join(rows)}\n    </div>'

        links_html = ""
        if s.get("links"):
            anchors = " ".join(
                f'<a href="{escape(l["url"])}"'
                f'{"" if not l["url"].startswith("http") else " target=\"_blank\" rel=\"noopener\""}>'
                f'{escape(l["label"])} ↗</a>'
                for l in s["links"]
            )
            links_html = f'\n      <div class="card-links">{anchors}</div>'

        cards.append(
            f'<article id="{escape(s["id"])}" class="card">\n'
            f'  <div class="card-header">\n'
            f'    <h2 class="card-title">{escape(s["label"])}</h2>\n'
            f"  </div>\n"
            f'  <div class="card-content">'
            f"{body_html}"
            f"{items_html}"
            f"{links_html}\n"
            "  </div>\n"
            "</article>"
        )

    return "\n\n      ".join(cards)


def build_projects_page(data: dict, inline_css: str) -> None:
    cards = []
    for p in data["projects"]:
        anchors = " ".join(
            f'<a href="{escape(l["url"])}"'
            f'{"" if not l["url"].startswith("http") else " target=\"_blank\" rel=\"noopener\""}>'
            f'{escape(l["label"])} ↗</a>'
            for l in p.get("links", [])
        )
        links_html = f'\n      <div class="card-links">{anchors}</div>' if anchors else ""
        cards.append(
            f'<article id="{escape(p["id"])}" class="card">\n'
            '  <div class="card-header">\n'
            f'    <h2 class="card-title">{escape(p["title"])}</h2>\n'
            "  </div>\n"
            '  <div class="card-content">\n'
            f'    <div class="card-body"><p>{escape(p["summary"])}</p></div>'
            f"{links_html}\n"
            "  </div>\n"
            "</article>"
        )

    page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="color-scheme" content="light dark">
  <title>Projects — {escape(data["name"])}</title>
  <meta name="description" content="Open-source systems, AI infrastructure, and applied engineering projects by {escape(data["name"])}.">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Newsreader:opsz,wght@6..72,500;6..72,600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
  <style>
{inline_css}
  </style>
</head>
<body>
  <main class="container">
    <p style="margin-bottom: 24px; font-size: 0.9rem;"><a href="index.html">← Back</a></p>
    <header class="hero" style="margin-bottom: 28px;">
      <h1 class="hero-name" style="font-size: clamp(2rem, 5vw, 2.6rem);">Projects</h1>
    </header>
    <section class="cards-stack" aria-label="All projects">
      {"".join(cards)}
    </section>
  </main>
</body>
</html>
"""
    out = ROOT / "projects.html"
    out.write_text(page_html, encoding="utf-8")
    print(f"Built {out} ({len(page_html)} bytes)")


def build_electron_note(inline_css: str) -> None:
    notes_dir = ROOT / "notes"
    notes_dir.mkdir(exist_ok=True)
    note_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="color-scheme" content="light dark">
  <title>Why Electron — Atur Agrawal</title>
  <meta name="description" content="Architecture note on Electron: a Postgres-first Rust backend server built for AI agents and minimal backend complexity.">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Newsreader:opsz,wght@6..72,500;6..72,600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
  <style>
{inline_css}
  </style>
</head>
<body>
  <main class="container">
    <p style="margin-bottom: 24px; font-size: 0.9rem;"><a href="../index.html">← Back</a></p>
    <article class="card">
      <div class="card-header">
        <h1 class="card-title" style="font-size: 1.55rem;">Why Electron: One Postgres, One Server</h1>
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
        <a href="../index.html">← Back</a>
      </div>
      </div>
    </article>
  </main>
</body>
</html>
"""
    out = notes_dir / "electron.html"
    out.write_text(note_html, encoding="utf-8")
    print(f"Built {out} ({len(note_html)} bytes)")


def main() -> None:
    data = json.loads((ROOT / "src" / "data" / "site.json").read_text(encoding="utf-8"))
    inline_css = (ROOT / "src" / "styles.css").read_text(encoding="utf-8")
    layout = (ROOT / "src" / "components" / "layout.html").read_text(encoding="utf-8")

    title = f'{data["name"]} — {data["heading"]}'
    description = data["about_card"]["paragraphs"][0]

    projects_card = render_projects_card(data["projects"])

    html = (
        layout.replace("{{TITLE}}", escape(title))
        .replace("{{DESCRIPTION}}", escape(description))
        .replace("{{INLINE_CSS}}", inline_css)
        .replace("{{HERO_SECTION}}", render_hero(data))
        .replace("{{ABOUT_CARD}}", render_about_card(data["about_card"]))
        .replace("{{JOURNEY_CARDS}}", render_cards(data["sections"], projects_card))
    )

    out_path = ROOT / "index.html"
    out_path.write_text(html, encoding="utf-8")
    print(f"Built {out_path} ({len(html)} bytes)")

    build_projects_page(data, inline_css)
    build_electron_note(inline_css)


if __name__ == "__main__":
    main()
