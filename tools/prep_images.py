#!/usr/bin/env python3
"""블로그 원고용 이미지를 웹용으로 변환하고 OG/파비콘 이미지를 만든다."""
import math
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(os.path.dirname(ROOT), "downloads", "blog")
IMG = os.path.join(ROOT, "assets", "img")
NAVY = (10, 18, 32)
LIME = (184, 255, 60)
LIME_SOFT = (216, 255, 143)
FONT_R = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"
FONT_B = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.otf"
if not os.path.exists(FONT_B):
    FONT_B = FONT_R


def webp(src, dst, width=1600, quality=84):
    im = Image.open(src).convert("RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(dst, "WEBP", quality=quality, method=6)
    print("wrote", dst, os.path.getsize(dst) // 1024, "KB", im.size)


def web(width, height, step=48):
    """스파이더 웹 느낌의 배경을 그린다."""
    im = Image.new("RGB", (width * 2, height * 2), NAVY)
    d = ImageDraw.Draw(im, "RGBA")
    cx, cy = width * 0.86, height * 0.18
    # 동심원
    for r in range(120, 2600, 150):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(184, 255, 60, 30), width=2)
    # 방사형 실
    for deg in range(0, 360, 15):
        a = math.radians(deg)
        d.line([cx, cy, cx + 2600 * math.cos(a), cy + 2600 * math.sin(a)],
               fill=(184, 255, 60, 26), width=2)
    im = im.resize((width, height), Image.LANCZOS)
    return im


def k_mark(d, x, y, size, color=LIME, width_ratio=0.16):
    """K를 굵은 선으로 그린다(끝을 둥글게)."""
    w = max(2, round(size * width_ratio))
    r = w / 2
    pts = [
        ((x, y), (x, y + size)),                                  # 세로획
        ((x + w * 0.55, y + size * 0.5), (x + size * 0.95, y)),    # 위 대각
        ((x + w * 0.55, y + size * 0.5), (x + size * 0.95, y + size)),  # 아래 대각
    ]
    for a, b in pts:
        d.line([a, b], fill=color, width=w)
    for a, b in pts:
        for p in (a, b):
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=color)


def og():
    W, H = 1200, 630
    im = web(W, H)
    d = ImageDraw.Draw(im, "RGBA")
    # 왼쪽을 어둡게 깔아 글자를 살린다
    for i in range(int(W * 0.72)):
        a = int(225 * (1 - i / (W * 0.72)) ** 0.85)
        d.line([i, 0, i, H], fill=(10, 18, 32, a))
    k_mark(d, 96, 104, 76)
    f_big = ImageFont.truetype(FONT_B, 94)
    f_mid = ImageFont.truetype(FONT_B, 32)
    f_small = ImageFont.truetype(FONT_R, 25)
    f_pill = ImageFont.truetype(FONT_B, 21)
    d.text((96, 216), "스파이더K", font=f_big, fill=(255, 255, 255))
    d.rectangle([99, 352, 99 + 92, 358], fill=LIME)
    d.text((96, 388), "배달대행 통합 플랫폼 · 전국 K대리점 창업 파트너", font=f_mid, fill=LIME_SOFT)
    d.text((96, 444), "가맹점 · 기사 · 지점이 함께 남는 운영 구조", font=f_small, fill=(150, 166, 188))
    x = 96
    for label in ("상생 운영", "정산·세무", "기사 관리", "안전 기준"):
        w = d.textlength(label, font=f_pill)
        d.rounded_rectangle([x, 512, x + w + 34, 556], radius=22,
                            fill=(184, 255, 60, 26), outline=(184, 255, 60, 90), width=2)
        d.text((x + 17, 523), label, font=f_pill, fill=LIME_SOFT)
        x += w + 34 + 10
    im.save(os.path.join(IMG, "og-cover.jpg"), "JPEG", quality=90, optimize=True)
    print("og ok")


def icon():
    for size, name in ((512, "icon-512.png"), (180, "apple-touch-icon.png")):
        im = Image.new("RGB", (size, size), NAVY)
        d = ImageDraw.Draw(im, "RGBA")
        pad = size * 0.22
        k_mark(d, pad, pad, size - pad * 2, LIME, width_ratio=0.19)
        im.save(os.path.join(IMG, name), "PNG", optimize=True)
        print("icon ok", name)


if __name__ == "__main__":
    webp(os.path.join(SRC, "2026-12-05_img1.png"), os.path.join(IMG, "news-2026-12-05-1.webp"))
    webp(os.path.join(SRC, "2026-12-05_img2.png"), os.path.join(IMG, "news-2026-12-05-2.webp"))
    webp(os.path.join(SRC, "2026-12-05_img3.png"), os.path.join(IMG, "news-2026-12-05-3.webp"))
    og()
    icon()
