#!/usr/bin/env python3
"""Static site builder from a single source of truth: src/data/site.json."""

from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).parent


def render_hero(data: dict) -> str:
    links = "\n      ".join(
        f'<a href="{escape(l["url"])}"'
        f'{" class=\"btn-email\"" if l["url"].startswith("mailto:") else " target=\"_blank\" rel=\"noopener\""}>'
        f'{escape(l["label"])}</a>'
        for l in data["primary_links"]
    )
    return (
        '<header class="hero">\n'
        f'  <h1 class="hero-name">{escape(data["name"])}</h1>\n'
        f'  <div class="hero-heading">{escape(data["heading"])}</div>\n'
        f'  <p class="hero-tagline">{escape(data["tagline"])}</p>\n'
        f'  <p class="hero-intro">{escape(data["intro"])}</p>\n'
        f'  <div class="hero-links">\n      {links}\n  </div>\n'
        "</header>"
    )


def render_cards(sections: list[dict]) -> str:
    cards = []
    for s in sections:
        paras = "\n        ".join(f"<p>{escape(p)}</p>" for p in s["paragraphs"])
        links_html = ""
        if s.get("links"):
            anchors = " ".join(
                f'<a href="{escape(l["url"])}" target="_blank" rel="noopener">{escape(l["label"])} ↗</a>'
                for l in s["links"]
            )
            links_html = f'\n      <div class="card-links">{anchors}</div>'

        cards.append(
            f'<article id="{escape(s["id"])}" class="card">\n'
            f'  <div class="card-top">\n'
            f'    <span class="card-label">{escape(s["label"])}</span>\n'
            f'    <span class="card-meta">{escape(s["meta"])}</span>\n'
            f"  </div>\n"
            f'  <h2 class="card-title">{escape(s["title"])}</h2>\n'
            f'  <div class="card-body">\n        {paras}\n  </div>'
            f"{links_html}\n"
            "</article>"
        )
    return "\n\n      ".join(cards)


def render_interests(items: list[dict]) -> str:
    cells = "\n        ".join(
        '<div>\n'
        f'          <div class="interest-name">{escape(it["name"])}</div>\n'
        f'          <div class="interest-note">{escape(it["note"])}</div>\n'
        "        </div>"
        for it in items
    )
    return (
        '<article id="interests" class="card">\n'
        '  <div class="card-top">\n'
        '    <span class="card-label">Interests</span>\n'
        '    <span class="card-meta">Inner Compass</span>\n'
        "  </div>\n"
        '  <h2 class="card-title">What Draws Me</h2>\n'
        f'  <div class="interests-grid">\n        {cells}\n  </div>\n'
        "</article>"
    )


def main() -> None:
    data = json.loads((ROOT / "src" / "data" / "site.json").read_text(encoding="utf-8"))
    inline_css = (ROOT / "src" / "styles.css").read_text(encoding="utf-8")
    layout = (ROOT / "src" / "components" / "layout.html").read_text(encoding="utf-8")

    title = f'{data["name"]} — {data["heading"]}'
    html = (
        layout.replace("{{TITLE}}", escape(title))
        .replace("{{DESCRIPTION}}", escape(data["intro"]))
        .replace("{{INLINE_CSS}}", inline_css)
        .replace("{{HERO_SECTION}}", render_hero(data))
        .replace("{{JOURNEY_CARDS}}", render_cards(data["sections"]))
        .replace("{{INTERESTS_CARD}}", render_interests(data["interests"]))
    )

    out_path = ROOT / "index.html"
    out_path.write_text(html, encoding="utf-8")
    print(f"Built {out_path} ({len(html)} bytes)")


if __name__ == "__main__":
    main()
