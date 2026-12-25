#!/usr/bin/env python3
"""Build feed.xml (RSS 2.0) for the 스마트농업 아틀라스 브리프 (스마트농업 최신 동향 아카이브) blog from briefs.json.

Usage:
    python3 build_feed.py

Run this after adding or editing an entry in briefs.json (the HTML page reads
briefs.json directly, so nothing else needs rebuilding). Standard library only.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
DATA_PATH = HERE / "briefs.json"
OUT_PATH = HERE / "feed.xml"

KST = timezone(timedelta(hours=9))
SITE_URL = "https://jungguncho.github.io/briefs/"
FEED_URL = SITE_URL + "feed.xml"

SECTION_HEADINGS = {
    "why": "왜 이 소식이 중요한가",
    "detail": "핵심 내용과 주요 수치",
    "link": "교과서 「스마트농업 아틀라스」와의 연결고리 & 현장 시사점",
}


def rfc2822(date_str: str, hour: int = 11, minute: int = 30) -> str:
    y, m, d = (int(x) for x in date_str.split("-"))
    return format_datetime(datetime(y, m, d, hour, minute, tzinfo=KST))


def cdata(text: str) -> str:
    return "<![CDATA[" + text.replace("]]>", "]]]]><![CDATA[>") + "]]>"


def post_url(b: dict) -> str:
    return SITE_URL + "#post-" + quote(str(b.get("id", "")), safe="")


def is_synthesis(b: dict) -> bool:
    return b.get("kind") == "synthesis"


def entry_images(b: dict) -> list:
    """Normalise image (single) and images (array of {src, caption, credit} or string)."""
    out = []
    images = b.get("images")
    if isinstance(images, list):
        for it in images:
            if not it:
                continue
            if isinstance(it, str):
                out.append({"src": it, "caption": "", "credit": ""})
            elif isinstance(it, dict) and (it.get("src") or it.get("image") or it.get("url")):
                out.append({
                    "src": it.get("src") or it.get("image") or it.get("url"),
                    "caption": it.get("caption") or it.get("image_caption") or "",
                    "credit": it.get("credit") or it.get("image_credit") or "",
                })
    if not out and b.get("image"):
        out.append({
            "src": b.get("image"),
            "caption": b.get("image_caption") or "",
            "credit": b.get("image_credit") or "",
        })
    return out


def abs_site_url(path: str) -> str:
    if path.startswith(("http://", "https://")):
        return path
    return SITE_URL + path.lstrip("/")


def article_html(b: dict) -> str:
    """Full blog-post body as HTML for content:encoded."""
    parts = []
    lead = b.get("lead")
    if lead:
        parts.append("<p><strong>%s</strong></p>" % escape(lead))
    for im in entry_images(b):
        img_url = abs_site_url(str(im["src"]))
        cap = im.get("caption") or ""
        credit = im.get("credit") or ""
        fig = ['<figure>', '<img src="%s" alt="%s"/>' % (escape(img_url), escape(cap))]
        caption_bits = [escape(x) for x in (cap, credit) if x]
        if caption_bits:
            fig.append("<figcaption>%s</figcaption>" % " — ".join(caption_bits))
        fig.append("</figure>")
        parts.append("".join(fig))
    for i, sec in enumerate(b.get("article", [])):
        if not isinstance(sec, dict):
            continue
        heading = sec.get("heading") or SECTION_HEADINGS.get(sec.get("type"), "섹션 %d" % (i + 1))
        parts.append("<h4>%s</h4>" % escape(heading))
        for p in sec.get("paragraphs", []) or []:
            parts.append("<p>%s</p>" % escape(p))
        bullets = sec.get("bullets", []) or []
        if bullets:
            parts.append("<ul>" + "".join("<li>%s</li>" % escape(x) for x in bullets) + "</ul>")
    return "".join(parts)


def build() -> str:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    meta = data.get("meta", {})
    chapters = data.get("chapters", {})
    briefs = sorted(
        data.get("briefs", []),
        key=lambda b: (b.get("date", ""), b.get("issue", 0)),
        reverse=True,
    )

    now = format_datetime(datetime.now(KST))
    title = meta.get("title", "스마트농업 아틀라스 브리프")
    author = meta.get("author", "Jung Gun Cho")

    out = []
    out.append('<?xml version="1.0" encoding="UTF-8"?>')
    out.append('<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" '
               'xmlns:content="http://purl.org/rss/1.0/modules/content/">')
    out.append("  <channel>")
    out.append("    <title>%s</title>" % escape(title))
    out.append("    <link>%s</link>" % escape(SITE_URL))
    out.append('    <atom:link href="%s" rel="self" type="application/rss+xml"/>' % escape(FEED_URL))
    out.append("    <description>%s</description>" % escape(meta.get("tagline", title)))
    out.append("    <language>%s</language>" % escape(meta.get("language", "ko")))
    out.append("    <copyright>%s · %s</copyright>" % (escape(author), escape(meta.get("author_role", ""))))
    out.append("    <lastBuildDate>%s</lastBuildDate>" % now)
    out.append("    <generator>build_feed.py</generator>")

    for b in briefs:
        b_date = b.get("date", "")
        link = post_url(b)
        syn = is_synthesis(b)
        if syn:
            chapters_line = "✨ 오늘의 브리프"
        else:
            chapters_line = " · ".join(
                "[%s] %s" % (c, chapters.get(c, {}).get("short", "")) for c in b.get("chapters", [])
            )

        # Short description: lead + 3-line summary + source
        desc = []
        if b.get("lead"):
            desc.append("<p>%s</p>" % escape(b["lead"]))
        if b.get("summary"):
            desc.append("<ul>" + "".join("<li>%s</li>" % escape(s) for s in b["summary"]) + "</ul>")
        if chapters_line:
            desc.append("<p>%s</p>" % escape(chapters_line))
        if b.get("source"):
            desc.append("<p>출처: %s</p>" % escape(b["source"]))
        desc.append('<p><a href="%s">글 전문 보기</a></p>' % escape(link))

        # Full content: everything in the on-site blog post
        full = [article_html(b)]
        if syn:
            same_day = [x for x in briefs if x.get("date") == b_date and not is_synthesis(x)]
            if same_day:
                full.append("<p><strong>오늘의 개별 브리프 %d편</strong></p><ul>" % len(same_day))
                for x in same_day:
                    full.append('<li><a href="%s">%s</a></li>' % (escape(post_url(x)), escape(x.get("title", ""))))
                full.append("</ul>")
        full.append("<hr/>")
        if b.get("source"):
            full.append("<p>원문 출처: %s</p>" % escape(b["source"]))
        if b.get("url"):
            full.append('<p><a href="%s">%s</a></p>' % (escape(b["url"]), escape(b["url"])))
        if chapters_line:
            full.append("<p>%s</p>" % escape(chapters_line))
        if b.get("tags"):
            full.append("<p>태그: %s</p>" % escape(", ".join(b["tags"])))
        if b.get("hashtags"):
            full.append("<p>%s</p>" % escape(" ".join("#" + h for h in b["hashtags"])))

        out.append("    <item>")
        out.append("      <title>%s</title>" % escape(b.get("title", "")))
        out.append("      <link>%s</link>" % escape(link))
        out.append('      <guid isPermaLink="true">%s</guid>' % escape(link))
        out.append("      <pubDate>%s</pubDate>" % rfc2822(b_date))
        if syn:
            out.append("      <category>✨ 오늘의 브리프</category>")
        for c in b.get("chapters", []):
            ch = chapters.get(c, {})
            out.append(
                "      <category>%s</category>"
                % escape("%s %s" % (c, ch.get("short", "")))
            )
        out.append("      <description>%s</description>" % cdata("".join(desc)))
        out.append("      <content:encoded>%s</content:encoded>" % cdata("".join(full)))
        imgs = entry_images(b)
        if imgs:
            img_url = abs_site_url(str(imgs[0]["src"]))
            local = HERE / str(imgs[0]["src"]).lstrip("/")
            if local.is_file():
                mime = "image/png" if local.suffix.lower() == ".png" else "image/jpeg"
                out.append(
                    '      <enclosure url="%s" length="%d" type="%s"/>'
                    % (escape(img_url), local.stat().st_size, mime)
                )
        out.append("    </item>")

    out.append("  </channel>")
    out.append("</rss>")
    return "\n".join(out) + "\n"


def main() -> int:
    xml = build()
    OUT_PATH.write_text(xml, encoding="utf-8")
    n = xml.count("<item>")
    print("wrote %s (%d items)" % (OUT_PATH, n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
