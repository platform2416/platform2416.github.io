#!/usr/bin/env python3
"""스파이더K 사이트 검증 — 모바일(390x844) / 데스크톱(1280x800)."""
import json
import os
import sys
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8765/"
OUT = "/workspace/spiderk-shots"
os.makedirs(OUT, exist_ok=True)

results = []


def check(name, ok, detail=""):
    results.append({"name": name, "ok": bool(ok), "detail": detail})
    print(("PASS " if ok else "FAIL ") + name + (" — " + str(detail) if detail else ""))


def overflow(page):
    return page.evaluate(
        """() => {
        const vw = window.innerWidth;
        const bad = [];
        const clipped = (el) => {
          let n = el.parentElement;
          while (n && n !== document.body) {
            const cs = getComputedStyle(n);
            if (cs.overflowX === 'hidden' || cs.overflowX === 'clip' || cs.overflow === 'hidden') return true;
            n = n.parentElement;
          }
          return false;
        };
        document.querySelectorAll('body *').forEach(el => {
          const r = el.getBoundingClientRect();
          if (r.width === 0 && r.height === 0) return;
          if (r.right > vw + 1 || r.left < -1) {
            const cs = getComputedStyle(el);
            if (cs.position === 'fixed' || cs.overflow === 'hidden' || clipped(el)) return;
            bad.push(el.tagName.toLowerCase() + '.' + (el.className && el.className.baseVal === undefined ? String(el.className).split(' ')[0] : '') +
                     ' [' + Math.round(r.left) + '~' + Math.round(r.right) + ']');
          }
        });
        return {scrollW: document.documentElement.scrollWidth, vw, bad: bad.slice(0, 8)};
        }"""
    )


def attach_logs(page, bucket):
    page.on("console", lambda m: bucket.append(("console:" + m.type, m.text)) if m.type in ("error",) else None)
    page.on("pageerror", lambda e: bucket.append(("pageerror", str(e))))
    page.on("requestfailed", lambda r: bucket.append(("reqfail", r.url + " | " + str(r.failure))))


def warm(page):
    """아래까지 스크롤해 등장 애니메이션을 모두 발동시킨다."""
    page.evaluate("""async () => {
      const step = window.innerHeight * 0.7;
      const h = document.body.scrollHeight;
      for (let y = 0; y <= h; y += step) {
        window.scrollTo(0, y);
        await new Promise(r => setTimeout(r, 90));
      }
      window.scrollTo(0, 0);
      await new Promise(r => setTimeout(r, 200));
    }""")
    page.wait_for_timeout(600)


def images_ok(page):
    return page.evaluate(
        """() => [...document.images].filter(i => i.complete && i.naturalWidth === 0).map(i => i.currentSrc || i.src)"""
    )


with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox"])

    # ---------------- 데스크톱 ----------------
    ctx = browser.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=1, locale="ko-KR")
    page = ctx.new_page()
    logs = []
    attach_logs(page, logs)
    page.goto(BASE, wait_until="networkidle")
    page.wait_for_timeout(700)

    check("데스크톱: 페이지 로드", page.title().startswith("스파이더K"), page.title())
    o = overflow(page)
    check("데스크톱: 가로 넘침 없음", o["scrollW"] <= o["vw"] + 1 and not o["bad"], json.dumps(o, ensure_ascii=False))
    check("데스크톱: 이미지 정상", not images_ok(page), images_ok(page))

    page.screenshot(path=f"{OUT}/01-desktop-hero.png")
    warm(page)
    page.evaluate("(s) => window.scrollTo(0, document.querySelector(s).getBoundingClientRect().top + window.scrollY - 80)", "#contact")
    page.wait_for_timeout(900)
    left = page.eval_on_selector_all("#contact .reveal:not(.is-in)", "els => els.length")
    check("데스크톱: 스크롤 등장 애니메이션", left == 0, f"문의 섹션 미발동 {left}")
    page.evaluate("document.querySelectorAll('.reveal').forEach(e => e.classList.add('is-in'))")
    page.wait_for_timeout(500)
    page.screenshot(path=f"{OUT}/02-desktop-full.png", full_page=True)
    page.evaluate("window.scrollTo(0,0)")
    page.wait_for_timeout(300)

    # 섹션 캡처 (실제 화면 기준)
    check("데스크톱: 햄버거 숨김", not page.is_visible("#menu-btn"))
    for sel, name in [("#about", "03-desktop-about"), ("#franchise", "04-desktop-franchise"),
                      ("#download", "05-desktop-download"), ("#news", "06-desktop-news"),
                      ("#contact", "07-desktop-contact")]:
        page.evaluate("(s) => window.scrollTo(0, document.querySelector(s).getBoundingClientRect().top + window.scrollY - 74)", sel)
        page.wait_for_timeout(900)
        page.screenshot(path=f"{OUT}/{name}.png")
        page.evaluate("(s) => window.scrollBy(0, 700)", sel)
        page.wait_for_timeout(700)
        page.screenshot(path=f"{OUT}/{name}-b.png")

    # 메뉴 이동
    page.evaluate("window.scrollTo(0,0)")
    page.wait_for_timeout(200)
    page.click(".nav__link[href='#franchise']")
    page.wait_for_timeout(900)
    top = page.evaluate("document.querySelector('#franchise').getBoundingClientRect().top")
    check("데스크톱: 메뉴 이동(#franchise)", 0 <= top <= 130, f"top={round(top)}")

    # FAQ
    page.click(".faq__item:nth-child(1) .faq__q")
    page.wait_for_timeout(500)
    expanded = page.get_attribute(".faq__item:nth-child(1) .faq__q", "aria-expanded")
    mh = page.evaluate("document.querySelector('.faq__item:nth-child(1) .faq__a').style.maxHeight")
    visible = page.is_visible(".faq__item:nth-child(1) .faq__a-inner")
    check("데스크톱: FAQ 열림", expanded == "true" and visible and mh not in ("", "0px"), f"aria={expanded} maxH={mh}")
    page.query_selector("#faq").screenshot(path=f"{OUT}/08-desktop-faq-open.png")
    page.click(".faq__item:nth-child(1) .faq__q")
    page.wait_for_timeout(450)
    expanded2 = page.get_attribute(".faq__item:nth-child(1) .faq__q", "aria-expanded")
    mh2 = page.evaluate("document.querySelector('.faq__item:nth-child(1) .faq__a').style.maxHeight")
    check("데스크톱: FAQ 닫힘", expanded2 == "false" and mh2 == "0px", f"aria={expanded2} maxH={mh2}")

    # ---- 다운로드 3그룹 탭 ----
    page.evaluate("(s) => window.scrollTo(0, document.querySelector(s).getBoundingClientRect().top + window.scrollY - 74)", "#download")
    page.wait_for_timeout(700)

    def pane_state():
        return page.evaluate(
            """() => {
            const panes = [...document.querySelectorAll('[data-dl-pane]')].map(p => ({
              name: p.dataset.dlPane, hidden: p.hidden, cards: p.querySelectorAll('.dl-card').length,
              visible: p.getBoundingClientRect().height > 0 && !p.hidden
            }));
            const tabs = [...document.querySelectorAll('[data-dl-tab]')].map(t => ({
              name: t.dataset.dlTab, sel: t.getAttribute('aria-selected')
            }));
            return {panes, tabs};
            }"""
        )

    st0 = pane_state()
    pc_ok = [p for p in st0["panes"] if p["name"] == "pc"][0]
    check("데스크톱: 다운로드 기본 PC 그룹",
          pc_ok["visible"] and pc_ok["cards"] == 2 and st0["tabs"][0]["sel"] == "true",
          json.dumps(st0, ensure_ascii=False))

    page.click("[data-dl-tab='mobile']")
    page.wait_for_timeout(450)
    st1 = pane_state()
    mob = [p for p in st1["panes"] if p["name"] == "mobile"][0]
    check("데스크톱: 다운로드 3그룹 전환(모바일)",
          mob["visible"] and mob["cards"] == 3
          and not [p for p in st1["panes"] if p["name"] == "pc"][0]["visible"]
          and st1["tabs"][1]["sel"] == "true",
          json.dumps(st1, ensure_ascii=False))
    mpane = page.query_selector("#dl-pane-mobile")
    mpane.screenshot(path=f"{OUT}/05b-desktop-download-mobile.png")

    page.click("[data-dl-tab='etc']")
    page.wait_for_timeout(450)
    st2 = pane_state()
    etc = [p for p in st2["panes"] if p["name"] == "etc"][0]
    dotnet_href = page.get_attribute("[data-download='dotnet']", "href") or ""
    dotnet_badge = page.get_attribute("[data-dl-badge='dotnet']", "class") or ""
    check("데스크톱: 다운로드 3그룹 전환(필수 설치)",
          etc["visible"] and etc["cards"] == 2 and "microsoft.com" in dotnet_href
          and "badge--ready" in dotnet_badge and "badge--pending" not in dotnet_badge,
          f"href={dotnet_href} badge={dotnet_badge}")
    page.query_selector("#dl-pane-etc").screenshot(path=f"{OUT}/05c-desktop-download-etc.png")

    page.click("[data-dl-tab='pc']")
    page.wait_for_timeout(350)

    # ---- 라이더 예상 수익 계산기 ----
    page.evaluate("(s) => window.scrollTo(0, document.querySelector(s).getBoundingClientRect().top + window.scrollY - 70)", "#rider-calc")
    page.wait_for_timeout(600)
    base_amt = page.inner_text("#calc-month")
    check("데스크톱: 계산기 기본값(8시간·5일)", base_amt.replace(",", "") == "1824900", base_amt)
    page.click("[data-calc-hours='12']")
    page.click("[data-calc-days='7']")
    page.wait_for_timeout(300)
    amt = page.inner_text("#calc-month")
    expect = round(12 * 3 * 3500 * 7 * 4.345 / 100) * 100
    check("데스크톱: 계산기 클릭 동작", int(amt.replace(",", "")) == expect, f"{base_amt} -> {amt} (기대 {expect:,})")
    pressed = page.get_attribute("[data-calc-hours='12']", "aria-pressed")
    formula = page.inner_text("#calc-formula")
    check("데스크톱: 계산기 선택 상태·계산식 표시", pressed == "true" and "12시간" in formula and "주 7일" in formula, formula)

    page.fill("#calc-fee", "4000")
    page.wait_for_timeout(300)
    amt2 = page.inner_text("#calc-month")
    expect2 = round(12 * 3 * 4000 * 7 * 4.345 / 100) * 100
    check("데스크톱: 계산기 단가 입력 반영", int(amt2.replace(",", "")) == expect2, f"{amt2} (기대 {expect2:,})")
    note = page.inner_text(".calc__note")
    check("데스크톱: 계산기 참고용 안내 문구",
          "지역·시간대·피크타임 및 개인 수행 건수에 따라 달라지는 참고용 시뮬레이션입니다" in note, note)
    page.query_selector("#rider-calc").screenshot(path=f"{OUT}/04b-desktop-calc.png")

    # ---- 약관 모달 / 카톡 자리 ----
    kakao_txt = page.inner_text("#kakao-link")
    check("데스크톱: 카카오톡 1:1 상담 자리", "카카오톡" in kakao_txt, kakao_txt)
    page.click("[data-modal-open='privacy']")
    page.wait_for_timeout(500)
    check("데스크톱: 개인정보처리방침 열림",
          page.is_visible("#modal-privacy") and page.evaluate("document.body.classList.contains('modal-open')")
          and "개인정보처리방침" in page.inner_text("#modal-privacy .modal__title"))
    page.screenshot(path=f"{OUT}/09b-desktop-privacy.png")
    page.keyboard.press("Escape")
    page.wait_for_timeout(450)
    check("데스크톱: 약관 모달 ESC 닫힘",
          not page.is_visible("#modal-privacy") and not page.evaluate("document.body.classList.contains('modal-open')"))
    page.click("[data-modal-open='location']")
    page.wait_for_timeout(500)
    loc_ok = page.is_visible("#modal-location") and "위치기반서비스" in page.inner_text("#modal-location .modal__title")
    page.screenshot(path=f"{OUT}/09c-desktop-location-terms.png")
    page.click("#modal-location .modal__foot button")
    page.wait_for_timeout(450)
    check("데스크톱: 위치기반 약관 열림/확인 닫힘", loc_ok and not page.is_visible("#modal-location"), loc_ok)

    # ---- 다운로드 카드 → 문의 이동 (상담 후 발급 항목) ----
    page.click("[data-dl-tab='mobile']")
    page.wait_for_timeout(400)
    page.click("[data-download='rider_app']")
    page.wait_for_timeout(1200)
    sel_val = page.input_value("#f-type")
    near = page.evaluate("document.querySelector('#contact').getBoundingClientRect().top")
    check("데스크톱: 다운로드 카드→문의 연결", sel_val == "프로그램 문의" and near < 400, f"type={sel_val} contactTop={round(near)}")

    # 문의 폼: 빈 제출
    page.click("#form-mail")
    page.wait_for_timeout(250)
    errs = page.eval_on_selector_all(".field.has-error", "els => els.length")
    st = page.inner_text("#form-status")
    check("데스크톱: 폼 필수 검증", errs == 3 and st, f"errors={errs} status={st}")

    # 폼 채우기 + 복사
    page.fill("#f-name", "김철수")
    page.fill("#f-phone", "010-1234-5678")
    page.fill("#f-region", "경기 수원")
    page.select_option("#f-type", "K대리점 창업")
    page.fill("#f-message", "수원에서 지점 창업 상담받고 싶습니다.")
    page.click("#form-copy")
    page.wait_for_timeout(600)
    st2 = page.inner_text("#form-status")
    check("데스크톱: 폼 내용 복사", "복사" in st2, st2)
    page.query_selector(".form-card").screenshot(path=f"{OUT}/09-desktop-form.png")

    # 메일 앱 열기 (mailto) — 핸들러 동작만 확인
    try:
        with page.expect_navigation(timeout=1200):
            page.click("#form-mail")
    except Exception:
        pass
    page.wait_for_timeout(400)
    st3 = page.inner_text("#form-status")
    check("데스크톱: 메일 앱 열기 동작", "메일" in st3, st3)

    # 소식 → 게시글
    page.goto(BASE, wait_until="networkidle")
    page.click(".post-card")
    page.wait_for_timeout(900)
    check("데스크톱: 게시글 이동", "2026-12-05-delivery-fee-cap.html" in page.url, page.url)
    h1 = page.inner_text("h1")
    check("데스크톱: 게시글 제목", "15% 상한제" in h1, h1)
    tables = page.eval_on_selector_all(".article__body table", "els => els.length")
    check("데스크톱: 게시글 표 2개", tables == 2, tables)
    check("데스크톱: 게시글 이미지", not images_ok(page), images_ok(page))
    o2 = overflow(page)
    check("데스크톱: 게시글 가로 넘침 없음", o2["scrollW"] <= o2["vw"] + 1 and not o2["bad"], json.dumps(o2, ensure_ascii=False))
    page.screenshot(path=f"{OUT}/10-desktop-post.png")
    page.query_selector(".table-wrap").screenshot(path=f"{OUT}/11-desktop-post-table.png")
    page.screenshot(path=f"{OUT}/12-desktop-post-full.png", full_page=True)

    page.click(".post-hero__back")
    page.wait_for_timeout(800)
    check("데스크톱: 게시글→소식 돌아가기", "#news" in page.url, page.url)

    # 404
    page.goto(BASE + "404.html", wait_until="networkidle")
    check("데스크톱: 404 페이지", "404" in page.inner_text(".errpage__code"))
    page.screenshot(path=f"{OUT}/13-desktop-404.png")

    check("데스크톱: 콘솔 에러 0", not [l for l in logs if l[0] in ("console:error", "pageerror")], logs[:6])
    ctx.close()

    # ---------------- 모바일 ----------------
    m = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale="ko-KR")
    mp = m.new_page()
    mlogs = []
    attach_logs(mp, mlogs)
    mp.goto(BASE, wait_until="networkidle")
    mp.wait_for_timeout(700)

    o = overflow(mp)
    check("모바일: 가로 넘침 없음", o["scrollW"] <= o["vw"] + 1 and not o["bad"], json.dumps(o, ensure_ascii=False))
    check("모바일: 이미지 정상", not images_ok(mp), images_ok(mp))
    mp.screenshot(path=f"{OUT}/20-mobile-hero.png")
    warm(mp)
    mp.evaluate("document.querySelectorAll('.reveal').forEach(e => e.classList.add('is-in'))")
    mp.wait_for_timeout(500)
    mp.screenshot(path=f"{OUT}/21-mobile-full.png", full_page=True)
    mp.evaluate("window.scrollTo(0,0)")

    # 모바일 메뉴
    mp.click("#menu-btn")
    mp.wait_for_timeout(450)
    opened = mp.evaluate("document.body.classList.contains('nav-open')")
    drawer_vis = mp.is_visible("#site-drawer")
    mp.screenshot(path=f"{OUT}/22-mobile-menu.png")
    check("모바일: 메뉴 열림", opened and drawer_vis, f"open={opened} visible={drawer_vis}")
    mp.click(".drawer__link[href='#download']")
    mp.wait_for_timeout(1800)
    closed = not mp.evaluate("document.body.classList.contains('nav-open')")
    dtop = mp.evaluate("document.querySelector('#download').getBoundingClientRect().top")
    check("모바일: 메뉴 링크 이동+닫힘", closed and abs(dtop) < 200, f"closed={closed} top={round(dtop)}")

    # 모바일 계산기
    mp.evaluate("(s) => window.scrollTo(0, document.querySelector(s).getBoundingClientRect().top + window.scrollY - 60)", "#rider-calc")
    mp.wait_for_timeout(500)
    mp.click("[data-calc-hours='6']")
    mp.click("[data-calc-days='4']")
    mp.wait_for_timeout(300)
    mamt = mp.inner_text("#calc-month")
    mexpect = round(6 * 3 * 3500 * 4 * 4.345 / 100) * 100
    check("모바일: 계산기 클릭 동작", int(mamt.replace(",", "")) == mexpect, f"{mamt} (기대 {mexpect:,})")
    mp.query_selector("#rider-calc").screenshot(path=f"{OUT}/24b-mobile-calc.png")

    # 모바일 다운로드 탭
    mp.evaluate("(s) => window.scrollTo(0, document.querySelector(s).getBoundingClientRect().top + window.scrollY - 60)", "#download")
    mp.wait_for_timeout(500)
    mp.click("[data-dl-tab='mobile']")
    mp.wait_for_timeout(450)
    mv = mp.evaluate("() => { const p = document.querySelector('#dl-pane-mobile'); return {hidden: p.hidden, cards: p.querySelectorAll('.dl-card').length}; }")
    check("모바일: 다운로드 3그룹 전환", (not mv["hidden"]) and mv["cards"] == 3, json.dumps(mv))
    mp.screenshot(path=f"{OUT}/24c-mobile-download-tabs.png")
    mp.click("[data-dl-tab='etc']")
    mp.wait_for_timeout(400)
    mp.screenshot(path=f"{OUT}/24d-mobile-download-etc.png")
    mp.click("[data-dl-tab='pc']")
    mp.wait_for_timeout(300)

    # 모바일 약관 모달
    mp.click("[data-modal-open='privacy']")
    mp.wait_for_timeout(500)
    check("모바일: 개인정보처리방침 열림", mp.is_visible("#modal-privacy"))
    mp.screenshot(path=f"{OUT}/24e-mobile-privacy.png")
    mp.click("#modal-privacy .modal__foot button")
    mp.wait_for_timeout(450)

    # 모바일 FAQ
    mp.query_selector("#franchise").scroll_into_view_if_needed()
    mp.wait_for_timeout(400)
    mp.click(".faq__item:nth-child(3) .faq__q")
    mp.wait_for_timeout(500)
    v = mp.is_visible(".faq__item:nth-child(3) .faq__a-inner")
    check("모바일: FAQ 열림", v)
    mp.query_selector("#faq").screenshot(path=f"{OUT}/23-mobile-faq.png")

    # 모바일 폼
    mp.query_selector(".form-card").scroll_into_view_if_needed()
    mp.wait_for_timeout(400)
    mp.fill("#f-name", "이영희")
    mp.fill("#f-phone", "010-9876-5432")
    mp.fill("#f-message", "기사앱 설치 문의드립니다.")
    mp.click("#form-copy")
    mp.wait_for_timeout(600)
    st = mp.inner_text("#form-status")
    check("모바일: 폼 복사", "복사" in st, st)
    mp.query_selector(".form-card").screenshot(path=f"{OUT}/24-mobile-form.png")

    # 모바일 게시글
    mp.goto(BASE + "posts/2026-12-05-delivery-fee-cap.html", wait_until="networkidle")
    mp.wait_for_timeout(500)
    o2 = overflow(mp)
    check("모바일: 게시글 가로 넘침 없음", o2["scrollW"] <= o2["vw"] + 1 and not o2["bad"], json.dumps(o2, ensure_ascii=False))
    mp.screenshot(path=f"{OUT}/25-mobile-post.png")
    mp.query_selector(".table-wrap").scroll_into_view_if_needed()
    mp.wait_for_timeout(300)
    mp.query_selector(".table-wrap").screenshot(path=f"{OUT}/26-mobile-post-table.png")
    mp.screenshot(path=f"{OUT}/27-mobile-post-full.png", full_page=True)

    check("모바일: 콘솔 에러 0", not [l for l in mlogs if l[0] in ("console:error", "pageerror")], mlogs[:6])
    m.close()

    # ---------------- 여러 화면 폭에서 가로 넘침 확인 ----------------
    for w in (360, 430, 768, 1024, 1440):
        c = browser.new_context(viewport={"width": w, "height": 900}, locale="ko-KR")
        pg = c.new_page()
        pg.goto(BASE, wait_until="networkidle")
        pg.wait_for_timeout(350)
        for url in ("", "posts/2026-12-05-delivery-fee-cap.html"):
            if url:
                pg.goto(BASE + url, wait_until="networkidle")
                pg.wait_for_timeout(300)
            o = overflow(pg)
            check(f"{w}px: 가로 넘침 없음" + (" (게시글)" if url else ""), o["scrollW"] <= o["vw"] + 1 and not o["bad"], json.dumps(o, ensure_ascii=False))
        c.close()

    # 폰트 로드 확인
    fc = browser.new_context(viewport={"width": 1280, "height": 800}, locale="ko-KR")
    fp = fc.new_page()
    fp.goto(BASE, wait_until="networkidle")
    fp.wait_for_timeout(800)
    font = fp.evaluate("""() => {
      const el = document.querySelector('.hero__sub');
      return {
        family: getComputedStyle(el).fontFamily,
        loaded: document.fonts.check("16px 'Pretendard Variable'"),
        count: document.fonts.size
      };
    }""")
    check("웹폰트 Pretendard 적용", font["loaded"], json.dumps(font, ensure_ascii=False))
    fc.close()

    # ---------------- 자바스크립트 없이도 내용 보이는지 ----------------
    njs = browser.new_context(viewport={"width": 1280, "height": 800}, java_script_enabled=False, locale="ko-KR")
    np = njs.new_page()
    np.goto(BASE, wait_until="load")
    vis = np.is_visible(".post-card__title") and np.is_visible(".faq__q") and np.is_visible(".card__title")
    check("JS 꺼짐: 내용 표시", vis)
    np.screenshot(path=f"{OUT}/30-nojs.png")
    njs.close()
    browser.close()

failed = [r for r in results if not r["ok"]]
with open("/workspace/spiderk-shots/results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print("\n%d checks, %d failed" % (len(results), len(failed)))
sys.exit(1 if failed else 0)
