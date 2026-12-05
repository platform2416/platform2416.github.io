#!/usr/bin/env python3
"""
스파이더K 소식 — 새 글 추가 도구

매일 새 글을 사이트에 붙일 때 이 명령 하나로
  1) posts/<날짜>-<슬러그>.html 게시글 페이지를 만들고
  2) 메인(index.html) 소식 목록 맨 위에 카드를 넣습니다.

사용 예)
  python3 tools/add_post.py \
    --date 2026-12-06 \
    --title "12월 10일 국회 토론회, 무엇이 달라졌나" \
    --tag "수수료 · 정책" \
    --summary "토론회 결과와 지사·가맹점이 확인해야 할 항목을 정리했습니다." \
    --body body.txt \
    --slug 2026-12-06-hearing

body.txt 형식 (아주 단순한 마크다운)
  ## 소제목
  일반 문단은 빈 줄로 구분합니다.
  - 목록 항목
  ![이미지 설명](../assets/img/파일.webp) | 캡션
"""
import argparse
import datetime as dt
import html
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, "tools", "_post_template.html")
INDEX = os.path.join(ROOT, "index.html")
START = "<!-- POSTS:START -->"
END = "<!-- POSTS:END -->"


def inline(text: str) -> str:
    """**굵게** 를 <strong>으로."""
    text = html.escape(text, quote=False)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)


def to_body(text: str) -> str:
    lines = [l.rstrip() for l in text.replace("\r\n", "\n").split("\n")]
    out, buf, bullets = [], [], []

    def flush_para():
        nonlocal buf
        if buf:
            out.append("<p>" + inline(" ".join(buf)) + "</p>")
            buf = []

    def flush_bullets():
        nonlocal bullets
        if bullets:
            out.append("<ul>\n" + "\n".join("  <li>" + inline(b) + "</li>" for b in bullets) + "\n</ul>")
            bullets = []

    for line in lines:
        s = line.strip()
        if not s:
            flush_para()
            flush_bullets()
            continue
        if s.startswith("## "):
            flush_para(); flush_bullets()
            out.append("<h2>" + inline(s[3:]) + "</h2>")
        elif s.startswith("### "):
            flush_para(); flush_bullets()
            out.append("<h3>" + inline(s[4:]) + "</h3>")
        elif s.startswith("> "):
            flush_para(); flush_bullets()
            out.append('<div class="lead-quote">' + inline(s[2:]) + "</div>")
        elif s.startswith("- "):
            flush_para()
            bullets.append(s[2:])
        elif s.startswith("![") and "](" in s:
            flush_para(); flush_bullets()
            m = re.match(r"!\[(.*?)\]\((.*?)\)\s*(?:\|\s*(.*))?$", s)
            if m:
                alt, src_path, cap = m.group(1), m.group(2), m.group(3) or ""
                out.append(
                    '<figure>\n  <img src="%s" alt="%s" loading="lazy" decoding="async">\n'
                    "  <figcaption>%s</figcaption>\n</figure>" % (src_path, html.escape(alt), inline(cap))
                )
        else:
            flush_bullets()
            buf.append(s)
    flush_para()
    flush_bullets()
    return "\n\n        ".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description="스파이더K 소식에 새 글을 추가합니다.")
    ap.add_argument("--date", required=True, help="발행일 YYYY-MM-DD")
    ap.add_argument("--title", required=True)
    ap.add_argument("--tag", default="배달대행")
    ap.add_argument("--summary", required=True, help="목록 카드에 보일 2~3줄 요약")
    ap.add_argument("--body", help="본문 텍스트 파일 (없으면 본문 비움)")
    ap.add_argument("--sub", default="", help="게시글 상단 한 줄 부제")
    ap.add_argument("--slug", default="", help="파일명 (기본: 제목에서 자동)")
    ap.add_argument("--og-image", default="assets/img/og-cover.jpg")
    ap.add_argument("--image", default="", help="카드 썸네일 경로 (예: assets/img/news-2026-12-06-1.webp)")
    args = ap.parse_args()

    try:
        d = dt.date.fromisoformat(args.date)
    except ValueError:
        print("날짜는 YYYY-MM-DD 형식이어야 합니다.", file=sys.stderr)
        return 1

    slug = args.slug or re.sub(r"[^a-z0-9]+", "-", args.title.lower()).strip("-")[:40] or "post"
    filename = f"{args.date}-{slug}.html"
    body_html = to_body(open(args.body, encoding="utf-8").read()) if args.body else "<p></p>"

    tpl = open(TEMPLATE, encoding="utf-8").read()
    page = (tpl.replace("{{TITLE}}", html.escape(args.title))
               .replace("{{DESC}}", html.escape(args.summary))
               .replace("{{SUB}}", html.escape(args.sub or args.summary))
               .replace("{{TAG}}", html.escape(args.tag))
               .replace("{{DATE_DOT}}", d.strftime("%Y.%m.%d"))
               .replace("{{DATE}}", args.date)
               .replace("{{SLUG}}", filename[:-5])
               .replace("{{OG_IMAGE}}", args.og_image)
               .replace("{{BODY}}", body_html))
    with open(os.path.join(ROOT, "posts", filename), "w", encoding="utf-8") as f:
        f.write(page)

    index = open(INDEX, encoding="utf-8").read()
    i, j = index.index(START) + len(START), index.index(END)

    cls = "post-card reveal" + (" post-card--thumb" if args.image else "")
    thumb = ""
    if args.image:
        thumb = f'''
          <span class="post-card__thumb"><img src="{args.image}" alt="{html.escape(args.title)} 대표 이미지" loading="lazy" decoding="async"></span>'''

    card = f"""
        <a class="{cls}" href="posts/{filename}">{thumb}
          <div class="post-card__body">
            <div class="post-card__meta">
              <time datetime="{args.date}">{d.strftime('%Y.%m.%d')}</time>
              <span class="tag">{html.escape(args.tag)}</span>
            </div>
            <h3 class="post-card__title">{html.escape(args.title)}</h3>
            <p class="post-card__desc">{html.escape(args.summary)}</p>
            <span class="post-card__more">글 읽기 <svg class="btn__arrow" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h13M13 6l6 6-6 6"/></svg></span>
          </div>
        </a>
"""
    index = index[:i] + card + index[i:j] + index[j:]
    with open(INDEX, "w", encoding="utf-8") as f:
        f.write(index)

    print(f"posts/{filename} 생성")
    print("index.html 소식 목록 맨 위에 카드 추가")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
