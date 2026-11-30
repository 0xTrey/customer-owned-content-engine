from __future__ import annotations

import html
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class Topic:
    title: str
    slug: str
    primary_keyword: str
    audience: str
    intent: str = "educational"
    status: str = "pending"


def _parse_simple_yaml(path: Path) -> dict[str, Any]:
    """Parse the small YAML subset used by this starter without dependencies."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if path.name == "topics.yaml":
        topics: list[dict[str, str]] = []
        current: dict[str, str] | None = None
        for raw in lines:
            line = raw.rstrip()
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or stripped == "topics:":
                continue
            if stripped.startswith("- "):
                if current:
                    topics.append(current)
                current = {}
                rest = stripped[2:]
                if ":" in rest:
                    key, value = rest.split(":", 1)
                    current[key.strip()] = value.strip().strip('"\'')
            elif current is not None and ":" in stripped:
                key, value = stripped.split(":", 1)
                current[key.strip()] = value.strip().strip('"\'')
        if current:
            topics.append(current)
        return {"topics": topics}

    data: dict[str, Any] = {}
    section: str | None = None
    list_key: str | None = None
    for raw in lines:
        if not raw.strip() or raw.strip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        stripped = raw.strip()
        if indent == 0 and stripped.endswith(":"):
            section = stripped[:-1]
            data[section] = {}
            list_key = None
            continue
        if section and stripped.startswith("- ") and list_key:
            data[section].setdefault(list_key, []).append(stripped[2:].strip().strip('"\''))
            continue
        if section and ":" in stripped:
            key, value = stripped.split(":", 1)
            key = key.strip()
            value = value.strip().strip('"\'')
            if value:
                data[section][key] = value
                list_key = None
            else:
                data[section][key] = []
                list_key = key
    return data


def load_brand(repo: Path) -> dict[str, Any]:
    path = repo / "brand.yaml"
    if not path.exists():
        return {"name": "Your Company", "category": "B2B software", "audience": "buyers", "forbidden_terms": []}
    return _parse_simple_yaml(path).get("brand", {})


def load_next_topic(repo: Path) -> Topic:
    data = _parse_simple_yaml(repo / "content" / "topics.yaml")
    pending = [t for t in data.get("topics", []) if t.get("status", "pending") == "pending"]
    if not pending:
        raise ValueError("No pending topics found in content/topics.yaml")
    t = pending[0]
    return Topic(
        title=t["title"],
        slug=_validate_slug(t.get("slug") or _slugify(t["title"])),
        primary_keyword=t.get("primary_keyword") or t["title"],
        audience=t.get("audience", "buyers"),
        intent=t.get("intent", "educational"),
        status=t.get("status", "pending"),
    )


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "article"


def _validate_slug(slug: str) -> str:
    if len(slug) > 128 or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", slug):
        raise ValueError("Topic slug must contain only letters, digits, hyphens, or underscores")
    return slug


def generate_article(topic: Topic, brand: dict[str, Any]) -> dict[str, str]:
    company = brand.get("name", "Your Company")
    audience = topic.audience or brand.get("audience", "buyers")
    keyword = topic.primary_keyword
    title_lower = topic.title.strip().lower()
    definition_question = f"What is an {keyword}?" if keyword[:1].lower() in "aeiou" else f"What is a {keyword}?"
    if title_lower.startswith("how "):
        definition_question = f"What is an {keyword}?" if keyword[:1].lower() in "aeiou" else f"What is a {keyword}?"

    body = f"""
<h1>{html.escape(topic.title)}</h1>
<section class="answer-block">
  <h2>{html.escape(definition_question)}</h2>
  <p><strong>{html.escape(keyword)}</strong> is a repeatable system for turning buyer questions, expert context, and brand rules into useful pages that can be found, cited, and improved over time.</p>
</section>
<section class="tldr">
  <h2>TL;DR</h2>
  <ul>
    <li>Start with the questions your buyers already ask.</li>
    <li>Build pages with direct answers, proof, examples, FAQs, and schema.</li>
    <li>Review performance across search visibility, AI citations, engagement, and pipeline signals.</li>
  </ul>
</section>
<section>
  <h2>Why does this matter for {html.escape(audience)}?</h2>
  <p>Search is no longer one channel. Buyers ask Google, AI assistants, sales teams, communities, and peers before they talk to a vendor. A content engine gives your team a consistent way to become the clearest answer in each of those moments.</p>
</section>
<section>
  <h2>How the engine works</h2>
  <ol>
    <li><strong>Map signals:</strong> Collect buyer questions, sales calls, customer objections, CRM notes, product POV, and approved proof.</li>
    <li><strong>Research the gap:</strong> Compare current search results, AI answers, competitor pages, and credible sources.</li>
    <li><strong>Draft structured pages:</strong> Produce answer-first articles, ABM pages, comparison pages, and FAQ entries.</li>
    <li><strong>Run a quality gate:</strong> Check for clear answers, forbidden claims, schema, entity consistency, citations, and readable structure.</li>
    <li><strong>Publish and learn:</strong> Track rankings, AI citations, engagement, conversions, and pipeline influence.</li>
  </ol>
</section>
<section>
  <h2>Where this breaks down</h2>
  <p>The system fails when it becomes a volume machine without strategy. Human review still matters. Your team should own claims, positioning, source quality, and final approval.</p>
</section>
<section class="faq">
  <h2>FAQ</h2>
  <h3>Is this just a blog generator?</h3>
  <p>No. A useful content engine includes planning, research, drafting, quality control, publishing, measurement, and iteration.</p>
  <h3>What is AEO?</h3>
  <p>AEO means Answer Engine Optimization. It focuses on structuring content so answer systems can extract direct, useful responses.</p>
  <h3>What is GEO?</h3>
  <p>GEO means Generative Engine Optimization. It focuses on making content clear, trustworthy, and citable by AI systems.</p>
</section>
""".strip()
    schema = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": topic.title,
        "about": keyword,
        "author": {"@type": "Organization", "name": company},
    }
    # JSON-LD is embedded in an HTML script element. Escape HTML-significant
    # characters after JSON serialization so content cannot terminate the tag.
    schema_json = (json.dumps(schema, indent=2)
                   .replace("<", "\\u003c")
                   .replace(">", "\\u003e")
                   .replace("&", "\\u0026"))
    html_doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(topic.title)}</title>
  <meta name="description" content="A practical answer-first article about {html.escape(keyword)} for {html.escape(audience)}.">
  <script type="application/ld+json">{schema_json}</script>
  <link rel="stylesheet" href="../dist/styles.css">
</head>
<body>
  <main>{body}</main>
</body>
</html>
"""
    return {"title": topic.title, "slug": topic.slug, "html": html_doc}


def score_quality(article_html: str, brand: dict[str, Any]) -> dict[str, Any]:
    issues: list[str] = []
    lowered = article_html.lower()
    for term in brand.get("forbidden_terms", []) or []:
        if term and term.lower() in lowered:
            issues.append(f"Forbidden term found: {term}")
    required = ["TL;DR", "FAQ", "application/ld+json", "<h1", "<h2"]
    for marker in required:
        if marker.lower() not in lowered:
            issues.append(f"Missing required structure: {marker}")
    return {"passed": not issues, "issues": issues}


def build_site(repo: Path) -> None:
    dist = repo / "site" / "dist"
    published = repo / "site" / "published"
    dist.mkdir(parents=True, exist_ok=True)
    published.mkdir(parents=True, exist_ok=True)
    articles = sorted(published.glob("*.html"))
    links = "\n".join(f'<li><a href="../published/{p.name}">{html.escape(p.stem.replace("-", " ").title())}</a></li>' for p in articles)
    (dist / "index.html").write_text(
        f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Content Engine Output</title><link rel="stylesheet" href="styles.css"></head><body><main><h1>Content Engine Output</h1><p>Generated articles.</p><ul>{links}</ul></main></body></html>""",
        encoding="utf-8",
    )
    (dist / "styles.css").write_text(
        """body{font-family:Inter,system-ui,-apple-system,sans-serif;background:#f7fafc;color:#102033;line-height:1.6;margin:0}main{max-width:860px;margin:48px auto;padding:32px;background:white;border-radius:24px;box-shadow:0 12px 40px rgba(16,32,51,.08)}h1{font-size:42px;line-height:1.1}h2{margin-top:32px}.answer-block,.tldr{background:#eef6ff;border:1px solid #d8eaff;border-radius:18px;padding:20px}a{color:#0647d9}li{margin:8px 0}code{background:#eef2f7;padding:2px 6px;border-radius:6px}""",
        encoding="utf-8",
    )


def run_pipeline(repo: str | Path = ".") -> dict[str, Any]:
    repo = Path(repo)
    brand = load_brand(repo)
    topic = load_next_topic(repo)
    article = generate_article(topic, brand)
    quality = score_quality(article["html"], brand)
    published = repo / "site" / "published"
    published.mkdir(parents=True, exist_ok=True)
    if quality["passed"]:
        (published / f"{article['slug']}.html").write_text(article["html"], encoding="utf-8")
        build_site(repo)
    return {"slug": article["slug"], "quality": quality}


if __name__ == "__main__":
    result = run_pipeline(Path.cwd())
    print(json.dumps(result, indent=2))
