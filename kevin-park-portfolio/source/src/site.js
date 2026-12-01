/* Kevin Park portfolio runtime (English, ink ledger).
   static: one HTML file per route.  spa: all routes in one document with hash tokens (#home, #money-layer, #home.work). */
(function () {
  "use strict";
  var root = document.documentElement;
  var MODE = root.getAttribute("data-mode") || "static";
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
  var finePointer = window.matchMedia("(hover: hover) and (pointer: fine)");

  /* ---------- hero card: tilt toward the pointer, lerped for a spring-like feel ---------- */
  function initTilt(scope) {
    var cards = (scope || document).querySelectorAll("[data-tilt]");
    cards.forEach(function (card) {
      if (card.__tilt) return;
      card.__tilt = true;
      var host = card.parentElement;
      var target = { rx: 0, ry: 0, mx: 30, my: 20 }, cur = { rx: 0, ry: 0, mx: 30, my: 20 }, vel = { rx: 0, ry: 0, mx: 0, my: 0 };
      var raf = null;
      /* A small damped spring, so the card keeps a little momentum and settles instead of snapping. */
      function step() {
        var stiff = 0.08, damp = 0.78, done = true;
        ["rx", "ry", "mx", "my"].forEach(function (p) {
          vel[p] = (vel[p] + (target[p] - cur[p]) * stiff) * damp;
          cur[p] += vel[p];
          if (Math.abs(target[p] - cur[p]) > 0.05 || Math.abs(vel[p]) > 0.05) done = false;
        });
        card.style.setProperty("--rx", cur.rx.toFixed(2) + "deg");
        card.style.setProperty("--ry", cur.ry.toFixed(2) + "deg");
        card.style.setProperty("--mx", cur.mx.toFixed(1) + "%");
        card.style.setProperty("--my", cur.my.toFixed(1) + "%");
        raf = done ? null : requestAnimationFrame(step);
      }
      function kick() { if (!raf) raf = requestAnimationFrame(step); }
      host.addEventListener("pointerenter", function () {
        if (reduce.matches || !finePointer.matches) return;
        card.classList.add("is-tracking");
      });
      host.addEventListener("pointermove", function (e) {
        if (reduce.matches || !finePointer.matches) return;
        var r = host.getBoundingClientRect();
        var x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
        target.ry = (x - 0.5) * 14;
        target.rx = (0.5 - y) * 10;
        target.mx = x * 100;
        target.my = y * 100;
        kick();
      });
      host.addEventListener("pointerleave", function () {
        target.rx = 0; target.ry = 0; target.mx = 30; target.my = 20;
        card.classList.remove("is-tracking");
        kick();
      });
    });
  }

  /* ---------- hero stack and card reader ----------
     The next case study comes to the front every few seconds (paused while hovered or focused, stopped once someone
     picks a card, never under reduced motion). The front card can be dragged onto the reader with a mouse or pen;
     a click or tap sends it there itself. Either way the reader approves it and the case study opens.
     Touch does not drag, so the page still scrolls under a finger. Without this script every card is a plain link. */
  function initDeck(scope) {
    (scope || document).querySelectorAll("[data-deck]").forEach(function (deck) {
      if (deck.__deck) return;
      deck.__deck = true;
      var cards = Array.prototype.slice.call(deck.children), n = cards.length, held = false, stopped = false;
      var reader = deck.parentElement.querySelector("[data-reader]"), drag = null, busy = false, skipClick = false;
      function front(card) {
        var k = +card.getAttribute("data-pos");
        if (!k) return;
        cards.forEach(function (c) {
          var p = +c.getAttribute("data-pos");
          c.classList.toggle("is-out", p === 0);
          c.setAttribute("data-pos", (p - k + n) % n);
        });
      }
      /* A distance on screen, as a distance on the tilted deck (its 2D part, inverted). */
      function local(dx, dy) {
        var m = new DOMMatrix(getComputedStyle(deck).transform), det = m.m11 * m.m22 - m.m21 * m.m12;
        return [(dx * m.m22 - dy * m.m21) / det, (dy * m.m11 - dx * m.m12) / det];
      }
      function place(card, x, y, s) {
        card.style.setProperty("--dx", x.toFixed(1) + "px");
        card.style.setProperty("--dy", y.toFixed(1) + "px");
        card.style.setProperty("--ds", s);
      }
      function centre(el) { var r = el.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }
      function near(card) {
        var c = centre(card), r = reader.getBoundingClientRect(), pad = 36;
        return c[0] > r.left - pad && c[0] < r.right + pad && c[1] > r.top - pad && c[1] < r.bottom + pad;
      }
      function reset() {
        busy = false;
        reader.classList.remove("is-near", "is-paid");
        deck.classList.remove("is-paying");
        cards.forEach(function (c) {
          c.classList.remove("is-paid", "is-drag");
          ["--dx", "--dy", "--ds"].forEach(function (v) { c.style.removeProperty(v); });
        });
      }
      /* The card shrinks onto the contactless mark, the lights run, the receipt prints, the case study opens. */
      function pay(card) {
        busy = stopped = true;
        var s = 0.42, c = centre(card), t = centre(reader.querySelector(".reader__wave"));
        var d = local(t[0] - c[0], t[1] - c[1]);
        /* The card scales from its top right corner, so its centre is carried back by half of what it loses. */
        place(card,
          (parseFloat(card.style.getPropertyValue("--dx")) || 0) + d[0] - (1 - s) * card.offsetWidth / 2,
          (parseFloat(card.style.getPropertyValue("--dy")) || 0) + d[1] + (1 - s) * card.offsetHeight / 2, s);
        reader.querySelector("[data-receipt-brand]").textContent = card.getAttribute("data-brand");
        reader.querySelector("[data-receipt-line]").textContent = card.querySelector(".card3d__line").textContent;
        card.classList.add("is-paid");
        deck.classList.add("is-paying");
        reader.classList.remove("is-near");
        reader.classList.add("is-paid");
        setTimeout(function () {
          location.href = card.href;
          setTimeout(reset, 700); /* the single-file build stays on this document */
        }, 1500);
      }
      window.addEventListener("pageshow", function (e) { if (e.persisted) reset(); });
      deck.addEventListener("animationend", function (e) { e.target.classList.remove("is-out"); });

      deck.addEventListener("pointerdown", function (e) {
        var c = e.target.closest('[data-pos="0"]');
        if (!c || !reader || busy || e.button || e.pointerType === "touch") return;
        drag = { card: c, x: e.clientX, y: e.clientY, moved: false };
      });
      deck.addEventListener("pointermove", function (e) {
        if (!drag) return;
        var dx = e.clientX - drag.x, dy = e.clientY - drag.y;
        if (!drag.moved) {
          if (dx * dx + dy * dy < 36) return;
          drag.moved = true;
          drag.card.setPointerCapture(e.pointerId);
          drag.card.classList.add("is-drag");
        }
        var d = local(dx, dy);
        place(drag.card, d[0], d[1], 1);
        reader.classList.toggle("is-near", near(drag.card));
      });
      function drop() {
        var d = drag;
        drag = null;
        if (!d || !d.moved) return;
        skipClick = true;
        setTimeout(function () { skipClick = false; }, 60);
        d.card.classList.remove("is-drag");
        if (reader.classList.contains("is-near")) pay(d.card); else reset();
      }
      deck.addEventListener("pointerup", drop);
      deck.addEventListener("pointercancel", drop);

      deck.addEventListener("click", function (e) {
        stopped = true;
        var c = e.target.closest("[data-pos]");
        if (!c) return;
        if (skipClick || busy) { e.preventDefault(); return; }
        /* A card behind the front one comes forward on the first click. */
        if (+c.getAttribute("data-pos")) { e.preventDefault(); front(c); return; }
        if (!reader || reduce.matches || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
        e.preventDefault();
        pay(c);
      });
      deck.addEventListener("focusin", function (e) {
        held = true;
        if (e.target.matches("[data-pos]:focus-visible")) front(e.target);
      });
      deck.addEventListener("focusout", function () { held = false; });
      deck.addEventListener("pointerenter", function () { held = true; });
      deck.addEventListener("pointerleave", function () { held = false; });
      setInterval(function () {
        if (held || stopped || drag || document.hidden || reduce.matches || !deck.offsetParent) return;
        front(deck.querySelector('[data-pos="1"]'));
      }, 4500);
    });
  }

  /* ---------- light and dark ----------
     Dark is the default. The boot script in <head> sets data-theme before paint (light only when saved).
     The switch saves the choice and reveals the new theme in a circle growing from the button. */
  var THEME_KEY = "kp-theme";
  var THEME_COLOR = { light: "#FFFFFA", dark: "#0B0D14" };
  function theme() { return root.getAttribute("data-theme") === "dark" ? "dark" : "light"; }
  function syncThemeUI() {
    var next = theme() === "light" ? "dark" : "light";
    var label = "Switch to " + next + " mode";
    document.querySelectorAll("[data-theme-toggle]").forEach(function (b) { b.setAttribute("aria-label", label); b.setAttribute("title", label); });
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", THEME_COLOR[theme()]);
  }
  function applyTheme(t, save) {
    root.setAttribute("data-theme", t);
    if (save) { try { localStorage.setItem(THEME_KEY, t); } catch (e) { /* private mode: the choice lasts this page */ } }
    syncThemeUI();
    document.dispatchEvent(new CustomEvent("kp:themechange", { detail: { theme: t } }));
  }
  function switchTheme(btn) {
    var next = theme() === "light" ? "dark" : "light";
    if (!document.startViewTransition || reduce.matches) { applyTheme(next, true); return; }
    var r = btn.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
    var radius = Math.hypot(Math.max(x, window.innerWidth - x), Math.max(y, window.innerHeight - y));
    root.classList.add("is-theming");
    var vt = document.startViewTransition(function () { applyTheme(next, true); });
    vt.ready.then(function () {
      root.animate({ clipPath: ["circle(0px at " + x + "px " + y + "px)", "circle(" + radius + "px at " + x + "px " + y + "px)"] },
        { duration: 560, easing: "cubic-bezier(0.22, 1, 0.36, 1)", pseudoElement: "::view-transition-new(root)" });
    }).catch(function () {});
    vt.finished.finally(function () { root.classList.remove("is-theming"); });
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-theme-toggle]");
    if (b) switchTheme(b);
  });
  syncThemeUI();

  /* ---------- liquid glass nav ----------
     liquid-glass-js (MIT, vendor/liquid-glass-js-78cb6cc) refracts a one-time html2canvas snapshot of the page
     through a WebGL shader. It only runs where it can look right: static pages that do not change after load,
     a fine pointer, no reduced motion or transparency, WebGL, and a page short enough for one texture.
     Anywhere else, or after a resize makes the snapshot stale, the nav keeps its CSS blur. */
  function loadScript(src) {
    return new Promise(function (res, rej) { var s = document.createElement("script"); s.src = src; s.onload = res; s.onerror = rej; document.head.appendChild(s); });
  }
  function initGlass() {
    var nav = document.querySelector(".nav__inner");
    if (!nav || MODE === "spa" || document.querySelector(".fp")) return;
    if (reduce.matches || !finePointer.matches || window.matchMedia("(prefers-reduced-transparency: reduce)").matches) return;
    var probe = document.createElement("canvas").getContext("webgl");
    if (!probe || document.documentElement.scrollHeight > probe.getParameter(probe.MAX_TEXTURE_SIZE)) return;
    window.glassControls = { blurRadius: 10, edgeIntensity: 0.012, rimIntensity: 0.06, baseIntensity: 0.01, edgeDistance: 0.15, rimDistance: 0.8, baseDistance: 0.1, cornerBoost: 0.02, rippleEffect: 0.08 };
    loadScript("/assets/vendor/html2canvas.min.js")
      .then(function () { return loadScript("/assets/vendor/liquid-glass-container.js"); })
      .then(function () {
        if (typeof Container !== "function") return;
        nav.classList.add("glass-container");  /* keeps the nav itself out of the snapshot */
        var glass = new Container({ borderRadius: 12, type: "rounded", tintOpacity: 0.04 });
        glass.element = nav;
        glass.canvas.className = "nav__glass";
        glass.canvas.setAttribute("aria-hidden", "true");
        glass.canvas.style.boxShadow = "none";
        nav.prepend(glass.canvas);
        glass.updateSizeFromDOM();
        var check = setInterval(function () {
          if (!glass.webglInitialized) return;
          clearInterval(check);
          nav.classList.add("has-glass");
        }, 100);
        /* the snapshot shows the old theme after a switch, so fall back to the CSS nav */
        document.addEventListener("kp:themechange", function () { nav.classList.remove("has-glass"); });
        var w = window.innerWidth;
        window.addEventListener("resize", function () {
          if (window.innerWidth === w) return;
          nav.classList.remove("has-glass");  /* the snapshot no longer matches the layout */
        }, { passive: true });
      })
      .catch(function () { /* stay on the CSS nav */ });
  }
  function whenIdle(fn) {
    /* After the hero entrance has finished, so the snapshot shows the settled page. */
    var go = function () { setTimeout(function () { (window.requestIdleCallback || function (f) { setTimeout(f, 300); })(fn, { timeout: 2000 }); }, 900); };
    var ready = document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();
    if (document.readyState === "complete") ready.then(go);
    else window.addEventListener("load", function () { ready.then(go); }, { once: true });
  }
  whenIdle(initGlass);

  /* ---------- zoom view for diagrams ---------- */
  var dlg = document.getElementById("zoom"), lastTrigger = null;
  if (dlg) {
    document.addEventListener("click", function (e) {
      var b = e.target.closest && e.target.closest("[data-zoom]");
      if (!b) return;
      var fig = b.closest("figure");
      var panel = fig.querySelector(".panel");
      var clone = panel.cloneNode(true);
      var zb = clone.querySelector("[data-zoom]"); if (zb) zb.remove();
      clone.querySelectorAll("[id]").forEach(function (n) { n.removeAttribute("id"); });
      dlg.querySelector(".zoom__body").replaceChildren(clone);
      dlg.querySelector(".zoom__title").textContent = fig.getAttribute("data-title") || "";
      var r = b.getBoundingClientRect();
      dlg.style.setProperty("--zx", Math.round(((r.left + r.width / 2) / window.innerWidth) * 100) + "%");
      dlg.style.setProperty("--zy", Math.round(((r.top + r.height / 2) / window.innerHeight) * 100) + "%");
      lastTrigger = b;
      dlg.showModal();
    });
    dlg.addEventListener("click", function (e) {
      if (e.target === dlg || (e.target.closest && e.target.closest(".zoom__close"))) dlg.close();
    });
    dlg.addEventListener("close", function () { if (lastTrigger) lastTrigger.focus(); });
  }

  /* ---------- section rail ---------- */
  function initRail(scope) {
    var rail = (scope || document).querySelector(".rail");
    if (!rail || rail.__on || !("IntersectionObserver" in window)) return;
    rail.__on = true;
    var links = rail.querySelectorAll("a[data-target]"), map = {};
    links.forEach(function (a) { map[a.getAttribute("data-target")] = a; });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        links.forEach(function (a) { a.removeAttribute("aria-current"); });
        if (map[en.target.id]) map[en.target.id].setAttribute("aria-current", "true");
      });
    }, { rootMargin: "-30% 0px -60% 0px" });
    Object.keys(map).forEach(function (id) { var el = document.getElementById(id); if (el) io.observe(el); });
  }

  /* ---------- work timeline ----------
     The marker and its line move by CSS (position: sticky). This swaps the marker's icon for the stop at mid-screen,
     fades stops in, plays the platform video while it is on screen, and turns a YouTube thumbnail into its player. */
  function initTimeline(scope) {
    var tl = (scope || document).querySelector("[data-tl]");
    if (!tl || tl.__on) return;
    tl.__on = true;
    tl.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest("a[data-yt]");
      if (!a || MODE === "spa" || e.metaKey || e.ctrlKey) return;  /* the Artifact cannot embed, so the link opens YouTube */
      e.preventDefault();
      var f = document.createElement("iframe");
      f.src = "https://www.youtube-nocookie.com/embed/" + a.getAttribute("data-yt") + "?autoplay=1&rel=0";
      f.title = a.getAttribute("data-title");
      f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
      f.referrerPolicy = "strict-origin-when-cross-origin";
      a.replaceWith(f);
      f.focus();
    });
    if (!("IntersectionObserver" in window)) return;
    var body = tl.querySelector(".tl__body"), icons = tl.querySelectorAll(".tl__ico");
    var mid = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var i = en.target.getAttribute("data-i");
        icons.forEach(function (ic) { ic.classList.toggle("is-on", ic.getAttribute("data-i") === i); });
        body.setAttribute("data-n", en.target.getAttribute("data-n"));
      });
    }, { rootMargin: "-50% 0px -50% 0px" });
    var saveData = navigator.connection && navigator.connection.saveData;
    var seen = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) en.target.classList.add("is-in");
        var v = en.target.querySelector("video[data-autoplay]");
        if (!v || reduce.matches || saveData) return;
        if (en.isIntersecting) { var p = v.play(); if (p) p.catch(function () {}); } else v.pause();
      });
    }, { threshold: 0.2 });
    if (!reduce.matches) tl.classList.add("tl--anim");
    tl.querySelectorAll(".tl__stop").forEach(function (st) { mid.observe(st); seen.observe(st); });
    tl.querySelectorAll(".tl__head").forEach(function (h) { mid.observe(h); });  /* a chapter heading shows its first stop's icon */
  }

  /* ---------- nav: tools menu (disclosure) ---------- */
  function initTools() {
    var menus = document.querySelectorAll("[data-tools]");
    menus.forEach(function (m) {
      if (m.__on) return; m.__on = true;
      var btn = m.querySelector(".tools__btn"), panel = m.querySelector(".tools__panel");
      function set(open, focusBtn) {
        btn.setAttribute("aria-expanded", open ? "true" : "false");
        panel.hidden = !open;
        if (!open && focusBtn) btn.focus();
      }
      btn.addEventListener("click", function () { set(btn.getAttribute("aria-expanded") !== "true"); });
      m.addEventListener("keydown", function (e) { if (e.key === "Escape" && btn.getAttribute("aria-expanded") === "true") { e.preventDefault(); set(false, true); } });
      m.addEventListener("focusout", function (e) { if (e.relatedTarget && !m.contains(e.relatedTarget)) set(false); });
      document.addEventListener("click", function (e) { if (!m.contains(e.target)) set(false); });
      panel.addEventListener("click", function (e) { if (e.target.closest("a")) set(false); });
    });
  }
  initTools();

  /* ---------- closing card: resume behind an email field, and a note to Kevin ----------
     Both forms post JSON to Formspree. The resume request sends the email and the page it came from;
     the note sends name, email, and message. The resume still downloads if Formspree is unreachable
     (the visitor did their part). A note that fails says so, because it did not arrive. */
  function initContact() {
    var KEY = "kp-resume", EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
    function field(form, name) { return form.querySelector('[name="' + name + '"]'); }
    function say(form, key, tone) {
      var el = form.querySelector("[data-status]");
      el.textContent = key ? form.getAttribute("data-" + key) || "" : "";
      if (tone) el.setAttribute("data-tone", tone); else el.removeAttribute("data-tone");
    }
    function busy(form, on) {
      var btn = form.querySelector('button[type="submit"]');
      btn.disabled = on;
      if (on) btn.setAttribute("aria-busy", "true"); else btn.removeAttribute("aria-busy");
    }
    function post(form, payload) {
      var id = form.getAttribute("data-formspree");
      if (!id) return Promise.resolve({ ok: true });
      return fetch("https://formspree.io/f/" + encodeURIComponent(id), {
        method: "POST",
        headers: { "Accept": "application/json", "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      }).then(function (res) {
        if (res.ok) return { ok: true };
        return res.json().catch(function () { return {}; }).then(function (data) {
          var errs = (data && data.errors) || [];
          if (window.console) console.warn("Formspree", res.status, errs);
          return { ok: false, rejected: errs.some(function (x) { return x.field === "email"; }) };
        });
      }).catch(function (err) { if (window.console) console.warn("Formspree unreachable", err); return { ok: false }; });
    }
    function download(form) {
      var a = document.createElement("a");
      a.href = fileOf(form); a.download = form.getAttribute("data-name");
      document.body.appendChild(a); a.click(); a.remove();
    }
    function checkEmail(form) {
      var input = field(form, "email"), ok = EMAIL.test(input.value.trim());
      if (ok) input.removeAttribute("aria-invalid"); else input.setAttribute("aria-invalid", "true");
      return ok;
    }
    function fileOf(form) { return form.getAttribute("data-file") || window.KP_RESUME || ""; }  // the Artifact build inlines the PDF
    function unlock() {
      document.querySelectorAll("[data-resume] [data-again]").forEach(function (a) { a.href = fileOf(a.closest("form")); a.hidden = false; });
    }
    try { if (localStorage.getItem(KEY) === "1") unlock(); } catch (e) { /* fine */ }

    /* Work addresses only for the resume: personal and throwaway mail domains are turned away before anything is sent.
       This runs in the browser, so it filters honest visitors; it cannot prove the mailbox exists. */
    function isPersonal(form) {
      var domain = field(form, "email").value.trim().toLowerCase().split("@").pop();
      return (form.getAttribute("data-blocked") || "").split(" ").some(function (d) {
        return d && (domain === d || domain.slice(-d.length - 1) === "." + d);
      });
    }
    function sendResume(form) {
      if (!checkEmail(form)) { say(form, "invalid", "error"); field(form, "email").focus(); return; }
      if (isPersonal(form)) { field(form, "email").setAttribute("aria-invalid", "true"); say(form, "personal", "error"); field(form, "email").focus(); return; }
      if (field(form, "_gotcha").value) { say(form, "done"); return; }  // a bot filled the hidden field
      busy(form, true); say(form, "busy");
      post(form, { email: field(form, "email").value.trim(), request: "Resume", page: location.pathname + location.hash, _subject: field(form, "_subject").value })
        .then(function (r) {
          if (r.rejected) { field(form, "email").setAttribute("aria-invalid", "true"); say(form, "rejected", "error"); field(form, "email").focus(); return; }
          download(form); say(form, "done"); unlock();
          try { localStorage.setItem(KEY, "1"); } catch (e) { /* fine */ }
        }).then(function () { busy(form, false); });
    }
    function sendNote(form) {
      var name = field(form, "name"), msg = field(form, "message"), missing = null;
      [msg, name].forEach(function (el) {
        if (el.value.trim()) el.removeAttribute("aria-invalid"); else { el.setAttribute("aria-invalid", "true"); missing = el; }
      });
      var emailOk = checkEmail(form);
      if (missing) { say(form, "incomplete", "error"); missing.focus(); return; }
      if (!emailOk) { say(form, "invalid", "error"); field(form, "email").focus(); return; }
      if (field(form, "_gotcha").value) { say(form, "done"); return; }
      busy(form, true); say(form, "busy");
      post(form, { name: name.value.trim(), email: field(form, "email").value.trim(), message: msg.value.trim(), page: location.pathname + location.hash, _subject: field(form, "_subject").value + ": " + name.value.trim() })
        .then(function (r) {
          if (r.ok) { form.reset(); say(form, "done"); }
          else if (r.rejected) { field(form, "email").setAttribute("aria-invalid", "true"); say(form, "rejected", "error"); field(form, "email").focus(); }
          else say(form, "fail", "error");
        }).then(function () { busy(form, false); });
    }
    document.addEventListener("submit", function (e) {
      var form = e.target;
      if (!form.matches || !form.matches("[data-resume], [data-note]")) return;
      e.preventDefault();
      if (form.hasAttribute("data-resume")) sendResume(form); else sendNote(form);
    });
  }
  initContact();

  if (MODE !== "spa") { initTilt(document); initDeck(document); initRail(document); initTimeline(document); return; }

  /* ---------- spa router (Artifact build) ---------- */
  var views = Array.prototype.slice.call(document.querySelectorAll("[data-view]"));
  var names = {};
  views.forEach(function (v) { names[v.getAttribute("data-view")] = v; });

  function parse(hash) {
    var h = (hash || "").replace(/^#/, "");
    if (!h) return { view: "home", section: null };
    var dot = h.indexOf(".");
    var v = dot === -1 ? h : h.slice(0, dot);
    var s = dot === -1 ? null : h.slice(dot + 1);
    if (!names[v]) return { view: "404", section: null };
    return { view: v, section: s };
  }

  var current = null;
  function show(route, initial) {
    var next = names[route.view];
    var changed = next !== current;
    function swap() {
      views.forEach(function (v) { v.hidden = v !== next; });
      document.title = next.getAttribute("data-title");
      current = next;
      if (route.section) {
        var el = document.getElementById(route.view + "--" + route.section);
        if (el) {
          el.scrollIntoView({ block: "start", behavior: changed || reduce.matches ? "auto" : "smooth" });
          if (!initial && el.hasAttribute("tabindex")) el.focus({ preventScroll: true });
        }
      } else if (changed) {
        window.scrollTo(0, 0);
      }
      if (!initial && changed && !route.section) {
        var h1 = next.querySelector("h1");
        if (h1) h1.focus({ preventScroll: true });
      }
      initTilt(next);
      initDeck(next);
      initRail(next);
      initTimeline(next);
    }
    if (!initial && changed && document.startViewTransition && !reduce.matches) document.startViewTransition(swap);
    else swap();
  }

  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href^="#"]');
    if (a && a.getAttribute("href") === location.hash) { e.preventDefault(); show(parse(location.hash), false); }
  });
  window.addEventListener("hashchange", function () { show(parse(location.hash), false); });
  show(parse(location.hash), true);
})();
