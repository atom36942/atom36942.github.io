#!/usr/bin/env python3
"""Static site builder for Atur Agrawal's personal website."""

from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "src" / "data"
COMP_DIR = ROOT / "src" / "components"


def load_json(name: str):
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def load_comp(name: str) -> str:
    return (COMP_DIR / name).read_text(encoding="utf-8")


def render_about(data: dict) -> str:
    return (
        load_comp("about.html")
        .replace("{{NAME}}", escape(data["name"]))
        .replace("{{SUBTITLE}}", escape(data["subtitle"]))
        .replace("{{INTRO}}", escape(data["intro"]))
        .replace("{{EMAIL}}", escape(data["email"]))
        .replace("{{GITHUB}}", escape(data["github"]))
        .replace("{{YOUTUBE}}", escape(data["youtube"]))
        .replace("{{FLICKR}}", escape(data["flickr"]))
        .replace("{{LINKEDIN}}", escape(data["linkedin"]))
    )


def render_journey(items: list[dict]) -> tuple[str, str, str]:
    rail_links = []
    mobile_links = []
    blocks = []

    for item in items:
        short_label = item["title"].split(" — ")[0]
        rail_links.append(
            f'<a href="#{escape(item["id"])}">'
            f'<span class="rail-step">{escape(item["step"])}</span>'
            f'<span>{escape(short_label)}</span></a>'
        )
        mobile_links.append(
            f'<a href="#{escape(item["id"])}">{escape(item["step"])} {escape(short_label)}</a>'
        )

        paras = "\n      ".join(f"<p>{escape(p)}</p>" for p in item["paragraphs"])

        links_html = ""
        if item.get("links"):
            anchors = []
            for lnk in item["links"]:
                target = "" if lnk["url"].startswith("mailto:") else ' target="_blank" rel="noopener"'
                anchors.append(
                    f'<a href="{escape(lnk["url"])}"{target}>{escape(lnk["label"])} ↗</a>'
                )
            links_html = f'\n    <div class="step-links">{" ".join(anchors)}</div>'

        blocks.append(
            f'<article id="{escape(item["id"])}" class="step-block">\n'
            f'  <div class="step-header">\n'
            f'    <span class="step-num">{escape(item["step"])}</span>\n'
            f'    <h2 class="step-title">{escape(item["title"])}</h2>\n'
            f'  </div>\n'
            f'  <div class="step-meta">{escape(item["meta"])}</div>\n'
            f'  <div class="step-body">\n      {paras}\n  </div>'
            f"{links_html}\n"
            f"</article>"
        )

    journey_html = load_comp("journey.html").replace(
        "{{JOURNEY_ITEMS}}", "\n  ".join(blocks)
    )
    return "\n        ".join(rail_links), "\n        ".join(mobile_links), journey_html


def render_interests(items: list[dict]) -> str:
    cards = "\n    ".join(
        f'<div class="interest-item">\n'
        f'      <h3>{escape(it["name"])}</h3>\n'
        f'      <p>{escape(it["note"])}</p>\n'
        f"    </div>"
        for it in items
    )
    return (
        '<section id="interests" class="interests-section" aria-labelledby="interests-heading">\n'
        '  <h2 id="interests-heading" class="interests-heading">Interests &amp; Inner Compass</h2>\n'
        f'  <div class="interests-list">\n    {cards}\n  </div>\n'
        "</section>"
    )


def main() -> None:
    about_data = load_json("about.json")
    journey_data = load_json("journey.json")

    rail_html, mobile_html, journey_html = render_journey(journey_data)
    interests_html = render_interests(about_data["interests"])
    inline_css = (ROOT / "src" / "styles.css").read_text(encoding="utf-8")

    title = f'{about_data["name"]} — Systems Builder, Filmmaker & Seeker'
    description = about_data["intro"]

    html = (
        load_comp("layout.html")
        .replace("{{TITLE}}", escape(title))
        .replace("{{DESCRIPTION}}", escape(description))
        .replace("{{INLINE_CSS}}", inline_css)
        .replace("{{RAIL_LINKS}}", rail_html)
        .replace("{{MOBILE_LINKS}}", mobile_html)
        .replace("{{ABOUT_SECTION}}", render_about(about_data))
        .replace("{{JOURNEY_SECTION}}", journey_html)
        .replace("{{INTERESTS_SECTION}}", interests_html)
    )

    out_path = ROOT / "index.html"
    out_path.write_text(html, encoding="utf-8")
    print(f"Built {out_path} ({len(html)} bytes)")


if __name__ == "__main__":
    main()
