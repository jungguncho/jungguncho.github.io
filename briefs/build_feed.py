#!/usr/bin/env python3
"""Build feed.xml (RSS 2.0) for the Daily Smart Farm Brief from briefs.json.

Usage:
    python3 build_feed.py

Run this after adding an entry to briefs.json (the HTML page reads briefs.json
directly, so nothing else needs rebuilding). Standard library only.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
DATA_PATH = HERE / "briefs.json"
OUT_PATH = HERE / "feed.xml"

KST = timezone(timedelta(hours=9))
SITE_URL = "https://jungguncho.github.io/briefs/"
FEED_URL = SITE_URL + "feed.xml"


def rfc2822(date_str: str, hour: int = 11, minute: int = 30) -> str:
    y, m, d = (int(x) for x in date_str.split("-"))
    return format_datetime(datetime(y, m, d, hour, minute, tzinfo=KST))


def cdata(text: str) -> str:
    return "<![CDATA[" + text.replace("]]>", "]]]]><![CDATA[>") + "]]>"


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
    title = meta.get("title", "Daily Smart Farm Brief")
    title_ko = meta.get("title_ko", "")
    author = meta.get("author", "Jung Gun Cho")

    out = []
    out.append('<?xml version="1.0" encoding="UTF-8"?>')
    out.append('<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">')
    out.append("  <channel>")
    out.append("    <title>%s</title>" % escape(title + (" — " + title_ko if title_ko else "")))
    out.append("    <link>%s</link>" % escape(SITE_URL))
    out.append('    <atom:link href="%s" rel="self" type="application/rss+xml"/>' % escape(FEED_URL))
    out.append("    <description>%s</description>" % escape(meta.get("tagline", title)))
    out.append("    <language>%s</language>" % escape(meta.get("language", "ko")))
    out.append("    <copyright>%s · %s</copyright>" % (escape(author), escape(meta.get("author_role", ""))))
    out.append("    <lastBuildDate>%s</lastBuildDate>" % now)
    out.append("    <generator>build_feed.py</generator>")

    for b in briefs:
        b_date = b.get("date", "")
        items = []
        items.append("<h3>%s</h3>" % escape(b.get("title", "")))
        if b.get("title_en"):
            items.append("<p><em>%s</em></p>" % escape(b["title_en"]))
        items.append("<ul>")
        for s in b.get("summary", []):
            items.append("<li>%s</li>" % escape(s))
        items.append("</ul>")
        if b.get("source"):
            items.append("<p>출처: %s</p>" % escape(b["source"]))
        if b.get("url"):
            items.append('<p><a href="%s">원문 보기</a></p>' % escape(b["url"]))
        chapters_line = " · ".join(
            "[%s] %s" % (c, chapters.get(c, {}).get("short", "")) for c in b.get("chapters", [])
        )
        if chapters_line:
            items.append("<p>%s</p>" % escape(chapters_line))

        out.append("    <item>")
        out.append("      <title>%s</title>" % escape(b.get("title", "")))
        out.append("      <link>%s</link>" % escape(b.get("url", "")))
        out.append('      <guid isPermaLink="false">%s</guid>' % escape(SITE_URL + "#" + b.get("id", "")))
        out.append("      <pubDate>%s</pubDate>" % rfc2822(b_date))
        for c in b.get("chapters", []):
            ch = chapters.get(c, {})
            out.append(
                "      <category>%s</category>"
                % escape("%s %s" % (c, ch.get("short", "")))
            )
        out.append("      <description>%s</description>" % cdata("".join(items)))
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
