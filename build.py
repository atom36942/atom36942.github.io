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
    summary_html = "\n    ".join(
        f"<p>{escape(p)}</p>" for p in data["summary_paragraphs"]
    )
    highlights_html = "\n    ".join(
        f'<div class="basic-card">'
        f'<div class="basic-label">{escape(h["label"])}</div>'
        f'<div class="basic-value">{escape(h["value"])}</div>'
        f"</div>"
        for h in data["highlights"]
    )
    tpl = load_comp("about.html")
    return (
        tpl.replace("{{NAME}}", escape(data["name"]))
        .replace("{{TAGLINE}}", escape(data["tagline"]))
        .replace("{{RESEARCH_BANNER}}", escape(data["research_banner"]))
        .replace("{{SUMMARY_HTML}}", summary_html)
        .replace("{{HIGHLIGHTS_HTML}}", highlights_html)
        .replace("{{GITHUB}}", escape(data["github"]))
        .replace("{{YOUTUBE}}", escape(data["youtube"]))
        .replace("{{FLICKR}}", escape(data["flickr"]))
        .replace("{{LINKEDIN}}", escape(data["linkedin"]))
        .replace("{{EMAIL}}", escape(data["email"]))
    )


def render_experience(items: list[dict]) -> str:
    rendered = []
    for item in items:
        bullets = "\n        ".join(
            f"<li>{escape(b)}</li>" for b in item["bullets"]
        )
        rendered.append(
            f'<article class="exp-item">\n'
            f'  <div class="exp-header">\n'
            f'    <div><span class="exp-role">{escape(item["role"])}</span> · '
            f'<span class="exp-company">{escape(item["company"])}</span></div>\n'
            f'    <div class="exp-meta">{escape(item["location"])} · {escape(item["period"])}</div>\n'
            f"  </div>\n"
            f'  <ul class="exp-bullets">\n        {bullets}\n  </ul>\n'
            f"</article>"
        )
    return load_comp("experience.html").replace(
        "{{EXPERIENCE_ITEMS}}", "\n    ".join(rendered)
    )


def render_projects(items: list[dict]) -> str:
    categories = ["All"]
    for item in items:
        if item["category"] not in categories:
            categories.append(item["category"])

    filter_buttons = "\n    ".join(
        f'<button type="button" class="filter-btn{" active" if c == "All" else ""}" '
        f'data-category="{escape(c)}">{escape(c)}</button>'
        for c in categories
    )

    cards = []
    for item in items:
        tags = "".join(f'<span class="tag">{escape(t)}</span>' for t in item["stack"])
        if item.get("url"):
            footer = (
                f'<a href="{escape(item["url"])}" target="_blank" rel="noopener">'
                f'{escape(item.get("link_label") or item["url"])} ↗</a>'
            )
        else:
            footer = f'<span style="color: var(--muted);">{escape(item.get("link_label", ""))}</span>'

        cards.append(
            f'<article class="project-card" data-category="{escape(item["category"])}">\n'
            f"  <div>\n"
            f'    <div class="project-top">\n'
            f'      <h3 class="project-title">{escape(item["title"])}</h3>\n'
            f'      <span class="project-cat">{escape(item["category"])} · {escape(item["year"])}</span>\n'
            f"    </div>\n"
            f'    <p class="project-desc">{escape(item["description"])}</p>\n'
            f'    <div class="project-tags">{tags}</div>\n'
            f"  </div>\n"
            f'  <div class="project-footer">{footer}</div>\n'
            f"</article>"
        )

    return (
        load_comp("projects.html")
        .replace("{{FILTER_BUTTONS}}", filter_buttons)
        .replace("{{PROJECT_CARDS}}", "\n    ".join(cards))
    )


def render_creative(items: list[dict]) -> str:
    rendered = []
    for item in items:
        if item.get("url"):
            action = (
                f'<a class="creative-link" href="{escape(item["url"])}" '
                f'target="_blank" rel="noopener">{escape(item["platform"])} ↗</a>'
            )
        else:
            action = (
                f'<span class="creative-link" style="color: var(--muted);">'
                f'{escape(item["platform"])}</span>'
            )

        rendered.append(
            f'<article class="creative-item">\n'
            f"  <div>\n"
            f'    <div class="creative-order">{escape(item["order"])}</div>\n'
            f'    <h3 class="creative-title">{escape(item["title"])}</h3>\n'
            f'    <p class="creative-desc">{escape(item["description"])}</p>\n'
            f"  </div>\n"
            f"  {action}\n"
            f"</article>"
        )
    return load_comp("creative.html").replace(
        "{{CREATIVE_ITEMS}}", "\n    ".join(rendered)
    )


def main() -> None:
    about_data = load_json("about.json")
    exp_data = load_json("experience.json")
    proj_data = load_json("projects.json")
    creative_data = load_json("creative.json")

    title = f'{about_data["name"]} — Systems & AI Researcher-Builder'
    description = (
        "Systems & AI researcher-builder (IIT-BHU). Building Postgres-first Rust backends "
        "for AI agents (electron), production LLM systems, and independent filmmaking."
    )

    html = (
        load_comp("layout.html")
        .replace("{{TITLE}}", escape(title))
        .replace("{{DESCRIPTION}}", escape(description))
        .replace("{{ABOUT_SECTION}}", render_about(about_data))
        .replace("{{PROJECTS_SECTION}}", render_projects(proj_data))
        .replace("{{CREATIVE_SECTION}}", render_creative(creative_data))
        .replace("{{EXPERIENCE_SECTION}}", render_experience(exp_data))
    )

    out_path = ROOT / "index.html"
    out_path.write_text(html, encoding="utf-8")
    print(f"Built {out_path} ({len(html)} bytes)")


if __name__ == "__main__":
    main()
