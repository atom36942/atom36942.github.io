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
                f'<a href="{escape(lnk["url"])}" class="btn-email">{escape(lnk["label"])}</a>'
            )
            buttons.append(
                f'<button type="button" id="copy-email-btn" data-email="{escape(data["email"])}">Copy Email</button>'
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
    return (
        '<article id="about" class="card">\n'
        '  <div class="card-top">\n'
        f'    <span class="card-label">{escape(about["label"])}</span>\n'
        f'    <span class="card-meta">{escape(about["meta"])}</span>\n'
        "  </div>\n"
        f'  <h2 class="card-title">{escape(about["title"])}</h2>\n'
        f'  <div class="card-body">\n    {paras}\n  </div>\n'
        f'  <div class="interests-grid">\n    {cells}\n  </div>\n'
        "</article>"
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


def main() -> None:
    data = json.loads((ROOT / "src" / "data" / "site.json").read_text(encoding="utf-8"))
    inline_css = (ROOT / "src" / "styles.css").read_text(encoding="utf-8")
    layout = (ROOT / "src" / "components" / "layout.html").read_text(encoding="utf-8")

    title = f'{data["name"]} — {data["heading"]}'
    description = data["about_card"]["paragraphs"][0]

    html = (
        layout.replace("{{TITLE}}", escape(title))
        .replace("{{DESCRIPTION}}", escape(description))
        .replace("{{INLINE_CSS}}", inline_css)
        .replace("{{HERO_SECTION}}", render_hero(data))
        .replace("{{ABOUT_CARD}}", render_about_card(data["about_card"]))
        .replace("{{JOURNEY_CARDS}}", render_cards(data["sections"]))
    )

    out_path = ROOT / "index.html"
    out_path.write_text(html, encoding="utf-8")
    print(f"Built {out_path} ({len(html)} bytes)")


if __name__ == "__main__":
    main()
