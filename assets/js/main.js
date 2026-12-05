/* ==========================================================================
   스파이더K — 공통 스크립트
   헤더 / 모바일 메뉴 / FAQ / 스크롤 등장 / 다운로드 설정 / 문의 폼
   ========================================================================== */
(function () {
  "use strict";

  var CFG = window.SPIDERK_CONFIG || {};
  var EMAIL = (CFG.contact && CFG.contact.email) || "best_2416@naver.com";
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- 헤더 그림자 ---------- */
  var header = document.getElementById("site-header");
  if (header) {
    var stick = function () {
      header.classList.toggle("is-stuck", window.scrollY > 6);
    };
    stick();
    window.addEventListener("scroll", stick, { passive: true });
  }

  /* ---------- 모바일 메뉴 ---------- */
  var menuBtn = document.getElementById("menu-btn");
  var drawer = document.getElementById("site-drawer");

  function setNav(open) {
    document.body.classList.toggle("nav-open", open);
    if (menuBtn) {
      menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
      menuBtn.setAttribute("aria-label", open ? "메뉴 닫기" : "메뉴 열기");
    }
  }

  if (menuBtn) {
    menuBtn.addEventListener("click", function () {
      setNav(!document.body.classList.contains("nav-open"));
    });
  }
  if (drawer) {
    drawer.addEventListener("click", function (e) {
      if (e.target.closest("a")) setNav(false);
    });
  }
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && document.body.classList.contains("nav-open")) setNav(false);
  });

  /* ---------- 메뉴 활성 표시 ---------- */
  var navLinks = Array.prototype.slice.call(document.querySelectorAll(".nav__link"));
  var sections = navLinks
    .map(function (a) {
      var id = a.getAttribute("href");
      return id && id.charAt(0) === "#" ? document.querySelector(id) : null;
    })
    .filter(Boolean);

  if ("IntersectionObserver" in window && sections.length) {
    var navIO = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          navLinks.forEach(function (a) {
            a.classList.toggle("is-active", a.getAttribute("href") === "#" + entry.target.id);
          });
        });
      },
      { rootMargin: "-45% 0px -50% 0px", threshold: 0 }
    );
    sections.forEach(function (s) { navIO.observe(s); });
  }

  /* ---------- FAQ 아코디언 ---------- */
  var faqItems = Array.prototype.slice.call(document.querySelectorAll(".faq__item"));
  faqItems.forEach(function (item) {
    var q = item.querySelector(".faq__q");
    var panel = item.querySelector(".faq__a");
    if (!q || !panel) return;

    q.addEventListener("click", function () {
      var willOpen = !item.classList.contains("is-open");
      // 한 번에 하나만 열기
      faqItems.forEach(function (other) {
        if (other === item) return;
        other.classList.remove("is-open");
        var oq = other.querySelector(".faq__q");
        var op = other.querySelector(".faq__a");
        if (oq) oq.setAttribute("aria-expanded", "false");
        if (op) op.style.maxHeight = "0px";
      });

      item.classList.toggle("is-open", willOpen);
      q.setAttribute("aria-expanded", willOpen ? "true" : "false");
      panel.style.maxHeight = willOpen ? panel.scrollHeight + "px" : "0px";
    });
  });

  var openFaq = function () {
    var item = document.querySelector(".faq__item.is-open");
    if (!item) return;
    var panel = item.querySelector(".faq__a");
    if (panel) panel.style.maxHeight = panel.scrollHeight + "px";
  };
  window.addEventListener("resize", openFaq);

  /* ---------- 스크롤 등장 ---------- */
  var reveals = Array.prototype.slice.call(document.querySelectorAll(".reveal"));
  if (!("IntersectionObserver" in window) || reduceMotion) {
    reveals.forEach(function (el) { el.classList.add("is-in"); });
  } else {
    var revealIO = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          entry.target.classList.add("is-in");
          revealIO.unobserve(entry.target);
        });
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.05 }
    );
    reveals.forEach(function (el) { revealIO.observe(el); });
  }

  /* ---------- 문의 폼 ---------- */
  var form = document.getElementById("inquiry-form");
  var statusEl = document.getElementById("form-status");
  var typeSelect = document.getElementById("f-type");

  function setStatus(text) {
    if (!statusEl) return;
    statusEl.textContent = text;
    statusEl.classList.toggle("is-on", !!text);
  }

  function valueOf(name) {
    var el = form && form.elements[name];
    return el && typeof el.value === "string" ? el.value.trim() : "";
  }

  function fieldError(name, hasError) {
    var field = form && form.querySelector('[data-field="' + name + '"]');
    if (field) field.classList.toggle("has-error", hasError);
  }

  function buildMail() {
    var name = valueOf("name");
    var phone = valueOf("phone");
    var region = valueOf("region");
    var type = valueOf("type") || "K대리점 창업";
    var message = valueOf("message");

    var lines = [
      "스파이더K 창업·제휴 문의",
      "",
      "이름: " + name,
      "연락처: " + phone,
      "희망 지역: " + (region || "-"),
      "문의 유형: " + type,
      "",
      "문의 내용:",
      message
    ];

    var subject = "[스파이더K] " + type + " 문의 - " + name;
    return (
      "mailto:" + EMAIL +
      "?subject=" + encodeURIComponent(subject) +
      "&body=" + encodeURIComponent(lines.join("\n"))
    );
  }

  function validate() {
    var ok = true;
    [["name", valueOf("name")], ["phone", valueOf("phone")], ["message", valueOf("message")]].forEach(function (pair) {
      var bad = pair[1].length === 0;
      fieldError(pair[0], bad);
      if (bad) ok = false;
    });
    return ok;
  }

  if (form) {
    form.addEventListener("input", function (e) {
      var field = e.target.closest("[data-field]");
      if (field) field.classList.remove("has-error");
      setStatus("");
    });

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!validate()) {
        var firstBad = form.querySelector(".field.has-error .field__input, .field.has-error .field__textarea");
        if (firstBad) firstBad.focus();
        setStatus("필수 항목을 확인해 주세요.");
        return;
      }
      var href = buildMail();
      window.location.href = href;
      setStatus("메일 앱을 엽니다. 메일 앱이 없다면 [내용 복사]로 보내 주세요.");
    });
  }

  var copyBtn = document.getElementById("form-copy");
  if (copyBtn) {
    copyBtn.addEventListener("click", function () {
      if (!form) return;
      if (!validate()) {
        var firstBad = form.querySelector(".field.has-error .field__input, .field.has-error .field__textarea");
        if (firstBad) firstBad.focus();
        setStatus("필수 항목을 확인해 주세요.");
        return;
      }
      var text =
        "■ 스파이더K 창업·제휴 문의\n" +
        "이름: " + valueOf("name") + "\n" +
        "연락처: " + valueOf("phone") + "\n" +
        "희망 지역: " + (valueOf("region") || "-") + "\n" +
        "문의 유형: " + (valueOf("type") || "K대리점 창업") + "\n\n" +
        "문의 내용:\n" + valueOf("message");

      function done(ok) {
        setStatus(
          ok
            ? "복사되었습니다. 문자·메일로 붙여넣어 보내 주세요. (" + EMAIL + ")"
            : "복사가 안 되면 내용을 직접 선택해 복사해 주세요. (" + EMAIL + ")"
        );
      }

      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () { done(true); }, function () { fallbackCopy(text, done); });
      } else {
        fallbackCopy(text, done);
      }
    });
  }

  function fallbackCopy(text, done) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.top = "-1000px";
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try { ok = document.execCommand("copy"); } catch (err) { ok = false; }
    document.body.removeChild(ta);
    done(ok);
  }

  /* ---------- 프로그램 다운로드 카드 ---------- */
  var downloads = (CFG && CFG.downloads) || {};

  function goToContact(type) {
    if (typeSelect) typeSelect.value = type;
    var contact = document.getElementById("contact");
    if (contact) contact.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "start" });
    var nameInput = document.getElementById("f-name");
    if (nameInput) window.setTimeout(function () { nameInput.focus({ preventScroll: true }); }, reduceMotion ? 0 : 420);
    setStatus("문의를 남겨 주시면 프로그램 링크를 안내드립니다.");
  }

  Object.keys(downloads).forEach(function (key) {
    var cfg = downloads[key] || {};
    var hasFile = !!(cfg.url && cfg.url.trim());
    var links = document.querySelectorAll('[data-download="' + key + '"]');
    var badge = document.querySelector('[data-dl-badge="' + key + '"]');
    var meta = document.querySelector('[data-dl-meta="' + key + '"]');

    if (hasFile) {
      Array.prototype.forEach.call(links, function (link) {
        link.setAttribute("href", cfg.url);
        link.setAttribute("target", "_blank");
        link.setAttribute("rel", "noopener");
        link.textContent = "다운로드";
      });
      if (badge) {
        badge.textContent = "정식 배포";
        badge.classList.remove("badge--pending");
        badge.classList.add("badge--ready");
      }
      if (meta) {
        var bits = [cfg.version, cfg.updated, cfg.size].filter(function (v) { return v && String(v).trim(); });
        meta.textContent = bits.join(" · ");
      }
    } else {
      Array.prototype.forEach.call(links, function (link) {
        link.addEventListener("click", function (e) {
          e.preventDefault();
          goToContact("프로그램 문의");
        });
      });
    }
  });
})();
