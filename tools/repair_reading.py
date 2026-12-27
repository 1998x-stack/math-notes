"""Lossless transfer of the historical reading edition into source-indexed evidence."""
from hashlib import sha256
import html
import json
from pathlib import Path
import re

from note_queue import CONTENT

IMAGE = re.compile(r"fig-[0-9]{2}\.png")
ARTICLE = re.compile(r'(<article\b[^>]*>)(.*?)</article>', re.S)
# This is the one inserted-page format in the December snapshot. Fail closed on
# any additional teaching markup, answer, formula or image that would be lost.
INSERT = re.compile(
    r'<h1>([^<]+)</h1>\s*<p class="lead">([^<]+)</p>\s*'
    r'<figure class="figure">\s*<img src="figures/(fig-[0-9]{2}\.png)"'
    r' width="[1-9]\d*" height="[1-9]\d*" alt="([^"]+)">\s*'
    r'<figcaption>([^<]+)</figcaption>\s*</figure>\s*</div>\s*')
READING_KEYS = {"page", "source_to_reading", "title", "lead", "caption"}


def prose(section):
    no_math = re.sub(r"<(svg|math)\b.*?</\1>", " ", section, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", " ", no_math)).strip()


def page_map(cards, body):
    """Map each source page to a 1-based reading index, never by a guessed offset."""
    sections = CONTENT.findall(body)
    indices = list(range(1, len(cards) + 1))
    if len(sections) == len(cards):
        return indices, {}
    articles = ARTICLE.findall(body)
    if len(sections) != len(cards) + 1 or len(articles) != len(sections):
        raise ValueError("reading card mismatch: expected exactly one illustrated insertion")
    expected = [(c["title"], c["layout"], c["purpose"]) for c in cards]
    actual = []
    for (tag, inside), section in zip(articles, sections, strict=True):
        titles = re.findall(r"<h1>(.*?)</h1>", section, re.S)
        layout = re.findall(r'data-layout="([^"]+)"', tag)
        purpose = re.findall(r'data-purpose="([^"]+)"', tag)
        if CONTENT.findall(inside) != [section] or len(titles) != 1 or len(layout) != 1 or len(purpose) != 1:
            raise ValueError("reading card mismatch: invalid article anchors")
        actual.append((html.unescape(titles[0]), layout[0], purpose[0]))
    candidates = [i for i in range(len(actual)) if actual[:i] + actual[i+1:] == expected]
    if len(candidates) != 1:
        raise ValueError("reading card mismatch: reordered, ambiguous or missing source anchors")
    i = candidates[0]
    match = INSERT.fullmatch(sections[i])
    if not match or actual[i][1:] != ("visual", "explain") or i == 0 or cards[i-1]["purpose"] == "practice":
        raise ValueError("reading card mismatch: unsupported reading-only content")
    title, lead, name, alt, caption = map(html.unescape, match.groups())
    if alt != caption or not all(x.strip() for x in (title, lead, caption)):
        raise ValueError("reading card mismatch: missing or divergent illustration text")
    mapped = [n for n in range(1, len(sections)+1) if n != i+1]
    return mapped, {name: dict(page=i+1, source_to_reading=mapped, title=title, lead=lead, caption=caption)}


def validate_insert(value, count):
    if not isinstance(value, dict) or set(value) != READING_KEYS or type(value["page"]) is not int:
        raise ValueError("invalid reading-only evidence")
    page = value["page"]
    if (not 1 < page <= count + 1
            or value["source_to_reading"] != [i for i in range(1, count+2) if i != page]
            or any(not isinstance(value[k], str) or not value[k].strip() for k in ("title", "lead", "caption"))):
        raise ValueError("invalid reading-only page map or prose")


def gallery(folder, body=None, inserts=None, count=None):
    """Read either the old inline images or their checked sidecar, never both."""
    folder = Path(folder)
    body = (folder / "note.html").read_text(encoding="utf-8") if body is None else body
    extra = folder / "illustrations.json"
    images = folder / "figures"
    tags = re.findall(r"<img\b[^>]*>", body, re.I)
    if extra.is_symlink() or images.is_symlink() or (tags and extra.exists()):
        raise ValueError("ambiguous or linked gallery")
    records = []
    if extra.exists():
        records = json.loads(extra.read_text(encoding="utf-8"))
        if not isinstance(records, list) or not records:
            raise ValueError("invalid gallery")
    for tag in tags:
        names = re.findall(r'\ssrc="figures/(fig-[0-9]{2}\.png)"', tag)
        alts = re.findall(r'\salt="([^"]+)"', tag)
        if len(names) != 1 or len(alts) != 1:
            raise ValueError("missing illustration or alt")
        records.append(dict(name=names[0], alt=html.unescape(alts[0])))
    seen = set()
    for item in records:
        if (not isinstance(item, dict) or set(item) - {"name", "alt", "sha256", "reading_only"}
                or not isinstance(item.get("name"), str) or not IMAGE.fullmatch(item["name"])
                or not isinstance(item.get("alt"), str) or not item["alt"].strip() or item["name"] in seen):
            raise ValueError("invalid or duplicate gallery entry")
        name = item["name"]
        seen.add(name)
        src = images / name
        if src.is_symlink() or not src.is_file():
            raise ValueError("missing or linked gallery image")
        digest = sha256(src.read_bytes()).hexdigest()
        if extra.exists() and item.get("sha256") != digest:
            raise ValueError("illustration hash mismatch: " + name)
        item["sha256"] = digest
        if inserts and name in inserts:
            item["reading_only"] = inserts[name]
        if "reading_only" in item:
            if count is None:
                count = len(json.loads((folder / "content.json").read_text())["cards"])
            validate_insert(item["reading_only"], count)
    if (images.exists() and {p.name for p in images.iterdir()} != seen) or set(inserts or {}) - seen:
        raise ValueError("stale gallery or unbound reading-only page")
    return records


def collect(folder, cards):
    """Return aligned prose and the complete set of immutable gallery evidence."""
    body = (folder / "note.html").read_text(encoding="utf-8")
    indices, inserts, aligned = [], {}, []
    if 'name="reading-edition"' in body:
        indices, inserts = page_map(cards, body)
        sections = CONTENT.findall(body)
        aligned = [prose(sections[n-1]) for n in indices]
    records = gallery(folder, body, inserts, len(cards))
    return indices, aligned, records
