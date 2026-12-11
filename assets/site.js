
(function () {
  "use strict";
  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Pilot request dialog. No server: it writes an email draft to both addresses in the visitor's
     own email app, with a copy option for when no email app opens. */
  var PILOT_TO = ["ben@exobound.com", "abhishek@exobound.com"];
  var pilotDialog = document.getElementById("pilot-dialog");
  var pilotForm = document.getElementById("pilot-form");
  var pilotStatus = document.getElementById("pilot-status");
  var pilotCopy = document.getElementById("pilot-copy");
  var pilotCopyText = document.getElementById("pilot-copy-text");
  var pilotToText = PILOT_TO.join(" and ");

  function pilotDraft() {
    function v(name) { return pilotForm.elements[name].value.trim(); }
    var lines = ["Name: " + v("name"), "Work email: " + v("email"), "Company: " + v("company")];
    if (v("workflow")) { lines.push("Workflow to map: " + v("workflow")); }
    if (v("message")) { lines.push("", v("message")); }
    return { subject: "Pilot request: " + v("company"), body: lines.join("\n") };
  }
  function pilotSend() {
    if (!pilotForm.reportValidity()) { return; }
    var draft = pilotDraft();
    var url = "mailto:" + PILOT_TO.join(",") + "?subject=" + encodeURIComponent(draft.subject) + "&body=" + encodeURIComponent(draft.body.replace(/\n/g, "\r\n"));
    pilotStatus.textContent = "Your email app should now show the draft. If nothing opened, use Copy message and send it to " + pilotToText + ".";
    try { window.location.href = url; } catch (err) { /* the copy option covers this */ }
  }
  function pilotCopyMessage() {
    if (!pilotForm.reportValidity()) { return; }
    var draft = pilotDraft();
    var text = "To: " + PILOT_TO.join(", ") + "\nSubject: " + draft.subject + "\n\n" + draft.body;
    function manual() {
      pilotCopy.hidden = false;
      pilotCopyText.value = text;
      pilotCopyText.focus();
      pilotCopyText.select();
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (err) { ok = false; }
      pilotStatus.textContent = ok ? "Copied. Paste it into an email to " + pilotToText + "." : "Select the text below, copy it, and send it to " + pilotToText + ".";
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () {
        pilotStatus.textContent = "Copied. Paste it into an email to " + pilotToText + ".";
      }, manual);
    } else { manual(); }
  }
  if (pilotDialog && pilotDialog.showModal) {
    document.querySelectorAll('a[href="#pilot"]').forEach(function (a) {
      a.addEventListener("click", function (e) {
        e.preventDefault();
        pilotStatus.textContent = "";
        pilotCopy.hidden = true;
        if (!pilotDialog.open) { pilotDialog.showModal(); }
      });
    });
    document.getElementById("pilot-close").addEventListener("click", function () { pilotDialog.close(); });
    pilotDialog.addEventListener("click", function (e) { if (e.target === pilotDialog) { pilotDialog.close(); } });
    pilotForm.addEventListener("submit", function (e) { e.preventDefault(); pilotSend(); });
    document.getElementById("pilot-send").addEventListener("click", function (e) { e.preventDefault(); pilotSend(); });
    document.getElementById("pilot-copy-btn").addEventListener("click", pilotCopyMessage);
  }

  /* ---------- Shared helpers ---------- */
  function byId(id) { return document.getElementById(id); }
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }
  function switcher(root, onChange) {
    var buttons = root.querySelectorAll("[data-show]"), panels = root.querySelectorAll("[data-panel]");
    function set(name) {
      each(buttons, function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-show") === name)); });
      each(panels, function (p) { p.hidden = p.getAttribute("data-panel") !== name; });
      root.setAttribute("data-current", name);
      if (onChange) { onChange(name); }
    }
    each(buttons, function (b) { b.addEventListener("click", function () { set(b.getAttribute("data-show")); }); });
    return set;
  }

  /* ---------- Pages: one view per #name ---------- */
  var views = Array.prototype.slice.call(document.querySelectorAll(".view"));
  var routes = {}, current = null;
  var MULTI = views.length === 1; /* one page per URL when deployed; hash views in the single-file build */
  views.forEach(function (v) { routes[v.getAttribute("data-view")] = v; });
  var productRoutes = { "autonomy-map": 1, "diagnosis": 1, "fix-and-pr": 1, "frontier": 1, "monitoring": 1 };
  var productBtn = byId("product-btn"), productMenu = byId("product-menu");
  var menuBtn = byId("menu-btn"), mobileMenu = byId("mobile-menu");

  function toTop() {
    try { window.scrollTo({ top: 0, left: 0, behavior: "instant" }); } catch (err) { window.scrollTo(0, 0); }
  }
  function setMega(open) { productMenu.hidden = !open; productBtn.setAttribute("aria-expanded", String(open)); }
  function setMobile(open) {
    mobileMenu.hidden = !open;
    menuBtn.setAttribute("aria-expanded", String(open));
    menuBtn.textContent = open ? "Close" : "Menu";
    document.documentElement.style.overflow = open ? "hidden" : "";
  }
  function show(name, moveFocus) {
    if (!routes[name]) { return; }
    setMega(false); setMobile(false);
    if (name === current) { toTop(); return; }
    current = name;
    views.forEach(function (v) { v.hidden = v !== routes[name]; });
    if (!MULTI) { document.title = name === "home" ? "ExoBound website" : routes[name].getAttribute("data-title") + " | ExoBound"; }
    each(document.querySelectorAll(".nav-main a.nav-link, .mobile-menu a, .mega a"), function (a) {
      if (a.getAttribute("data-route") === name) { a.setAttribute("aria-current", "page"); } else { a.removeAttribute("aria-current"); }
    });
    if (productRoutes[name]) { productBtn.setAttribute("aria-current", "page"); } else { productBtn.removeAttribute("aria-current"); }
    if (!MULTI) { toTop(); }
    if (name === "autonomy-map") {
      var scroller = routes[name].querySelector(".graph-scroll");
      if (scroller && scroller.scrollWidth > scroller.clientWidth) { scroller.scrollLeft = scroller.scrollWidth; }
    }
    if (moveFocus) {
      var heading = routes[name].querySelector("h1");
      if (heading) { try { heading.focus({ preventScroll: true }); } catch (err) { heading.focus(); } }
    }
  }
  function routeFromHash() { return location.hash.replace(/^#/, ""); }
  if (!MULTI) { window.addEventListener("hashchange", function () { show(routeFromHash() || "home", true); }); }
  document.addEventListener("click", function (e) {
    var link = e.target.closest ? e.target.closest("a[data-route]") : null;
    if (link && !MULTI && link.getAttribute("data-route") === current) { show(current, false); }
    if (link) { setMobile(false); }
    if (!e.target.closest || !e.target.closest(".nav-item")) { setMega(false); }
  });
  show(MULTI ? views[0].getAttribute("data-view") : (routes[routeFromHash()] ? routeFromHash() : "home"), false);

  /* Product menu: click or hover to open, Escape to close */
  var megaTimer = null;
  var megaByHover = false;
  productBtn.addEventListener("click", function () {
    if (megaByHover && !productMenu.hidden) { megaByHover = false; return; }
    setMega(productMenu.hidden);
  });
  var navItem = productBtn.parentNode;
  if (window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    navItem.addEventListener("mouseenter", function () { window.clearTimeout(megaTimer); if (productMenu.hidden) { megaByHover = true; setMega(true); } });
    navItem.addEventListener("mouseleave", function () { megaTimer = window.setTimeout(function () { megaByHover = false; setMega(false); }, 180); });
  }
  menuBtn.addEventListener("click", function () { setMobile(mobileMenu.hidden); });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      if (!productMenu.hidden) { setMega(false); productBtn.focus(); }
      if (!mobileMenu.hidden) { setMobile(false); menuBtn.focus(); }
    }
  });

  /* Search palette */
  var palette = byId("palette"), paletteInput = byId("palette-input"), paletteEmpty = byId("palette-empty");
  var paletteLinks = Array.prototype.slice.call(palette.querySelectorAll("a"));
  var paletteBtn = byId("palette-btn");
  var isMac = /Mac|iPhone|iPad/.test(navigator.platform || "");
  if (isMac) { paletteBtn.querySelector("kbd").textContent = "⌘ K"; }
  function paletteVisible() { return paletteLinks.filter(function (a) { return !a.parentNode.hidden; }); }
  function paletteMark(link) { paletteLinks.forEach(function (a) { a.classList.toggle("is-active", a === link); }); if (link && link.scrollIntoView) { link.scrollIntoView({ block: "nearest" }); } }
  function paletteFilter() {
    var q = paletteInput.value.trim().toLowerCase();
    paletteLinks.forEach(function (a) { a.parentNode.hidden = q !== "" && a.getAttribute("data-name").indexOf(q) === -1; });
    var visible = paletteVisible();
    paletteEmpty.hidden = visible.length > 0;
    paletteMark(visible[0] || null);
  }
  function openPalette() {
    if (!palette.showModal || palette.open) { return; }
    setMega(false);
    paletteInput.value = ""; paletteFilter();
    palette.showModal();
  }
  paletteBtn.addEventListener("click", openPalette);
  paletteInput.addEventListener("input", paletteFilter);
  paletteInput.addEventListener("keydown", function (e) {
    var visible = paletteVisible(), at = -1;
    visible.forEach(function (a, i) { if (a.classList.contains("is-active")) { at = i; } });
    if (e.key === "ArrowDown") { e.preventDefault(); paletteMark(visible[(at + 1) % visible.length] || null); }
    else if (e.key === "ArrowUp") { e.preventDefault(); paletteMark(visible[(at - 1 + visible.length) % visible.length] || null); }
    else if (e.key === "Enter") { e.preventDefault(); if (visible[at]) { visible[at].click(); } }
  });
  palette.addEventListener("click", function (e) { if (e.target === palette || e.target.closest("a")) { palette.close(); } });
  document.addEventListener("keydown", function (e) {
    if ((e.key === "k" || e.key === "K") && (e.metaKey || e.ctrlKey)) { e.preventDefault(); if (palette.open) { palette.close(); } else { openPalette(); } }
  });

  /* ---------- Page widgets ---------- */
  var stepsDemo = byId("steps-demo"), stepsPlay = byId("steps-play"), stepsTimer = null;
  each(document.querySelectorAll("[data-switch]"), function (root) {
    if (root === stepsDemo) { return; }
    switcher(root);
  });

  (function () {
    if (!byId("steps-demo")) { return; }
  /* How it works: stepper with an optional autoplay */
  var stepButtons = Array.prototype.slice.call(stepsDemo.querySelectorAll(".step-btn"));
  var setStep = switcher(stepsDemo, function (name) {
    var at = Number(name.slice(1));
    stepButtons.forEach(function (b, i) { b.classList.toggle("is-past", i + 1 < at); });
  });
  function stopSteps() {
    window.clearInterval(stepsTimer); stepsTimer = null;
    stepsPlay.setAttribute("aria-pressed", "false");
    stepsPlay.querySelector("span").textContent = "Play the loop";
  }
  stepButtons.forEach(function (b) { b.addEventListener("click", stopSteps); });
  stepsPlay.addEventListener("click", function () {
    if (stepsTimer) { stopSteps(); return; }
    stepsPlay.setAttribute("aria-pressed", "true");
    stepsPlay.querySelector("span").textContent = "Pause";
    stepsTimer = window.setInterval(function () {
      if (current !== "how-it-works") { stopSteps(); return; }
      var at = Number((stepsDemo.getAttribute("data-current") || "s1").slice(1));
      setStep("s" + (at % stepButtons.length + 1));
    }, 2400);
  });
  setStep("s1");
  })();

  (function () {
    if (!byId("graph-demo")) { return; }
  /* Autonomy Map: action graph */
  var graphDemo = byId("graph-demo"), graphDetail = byId("g-detail");
  var graphNodes = Array.prototype.slice.call(graphDemo.querySelectorAll(".node"));
  var graphPicked = "gate";
  var graphText = {
    request: ["Repair requested", "A customer asks for a routine repair."],
    job: ["Find the job", "The agent finds the job."],
    tech: ["Find a technician", "The agent finds a technician with an open slot."],
    gate: { current: ["Certification unknown", "No certification evidence, so the agent escalates. 63 candidate cases in the sample."], candidate: ["Read certification", "The patch calls get_technician_skills() before the decision."] },
    book: { current: ["Book the job", "Out of reach for these cases until the agent can see certification."], candidate: ["Book the job", "Only when certification, slot, tenant, price and policy checks all pass."] },
    hand: { current: ["Hand off", "Cases without certification evidence wait for a dispatcher. 147 handoffs mapped in the sample."], candidate: ["Hand off", "Still the path for emergencies, expired certificates and missing reads."] }
  };
  function graphRender() {
    var mode = graphDemo.getAttribute("data-mode"), entry = graphText[graphPicked];
    if (!Array.isArray(entry)) { entry = entry[mode]; }
    graphDetail.textContent = "";
    var title = document.createElement("b"); title.textContent = entry[0];
    graphDetail.appendChild(title); graphDetail.appendChild(document.createTextNode(entry[1]));
    graphNodes.forEach(function (n) { n.setAttribute("aria-pressed", String(n.getAttribute("data-node") === graphPicked)); });
    each(graphDemo.querySelectorAll(".gc"), function (g) { g.classList.toggle("is-active", g.getAttribute("data-col") === mode); });
    byId("g-current").setAttribute("aria-pressed", String(mode === "current"));
    byId("g-candidate").setAttribute("aria-pressed", String(mode === "candidate"));
  }
  graphNodes.forEach(function (n) {
    function pick() { graphPicked = n.getAttribute("data-node"); graphRender(); }
    n.addEventListener("click", pick);
    n.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(); } });
  });
  byId("g-current").addEventListener("click", function () { graphDemo.setAttribute("data-mode", "current"); graphRender(); });
  byId("g-candidate").addEventListener("click", function () { graphDemo.setAttribute("data-mode", "candidate"); graphRender(); });
  graphRender();
  })();

  (function () {
    if (!byId("twin-demo")) { return; }
  /* Handoff diagnosis: reveal the read that separates two states */
  var twinDemo = byId("twin-demo"), twinBtn = byId("twin-btn");
  twinBtn.addEventListener("click", function () {
    var on = twinDemo.classList.toggle("is-revealed");
    twinBtn.textContent = on ? "Hide the read" : "Run the certification read";
  });
  })();

  (function () {
    if (!byId("code-demo")) { return; }
  /* Automatic fix and PR: copy the visible tab */
  var codeDemo = byId("code-demo"), codeCopy = byId("code-copy"), codeCopyTimer = null;
  codeCopy.addEventListener("click", function () {
    var panel = codeDemo.querySelector("[data-panel]:not([hidden])");
    var text = panel.tagName === "PRE" ? Array.prototype.map.call(panel.children, function (s) { return s.textContent; }).join("\n") : (panel.innerText || panel.textContent);
    function said(word) {
      codeCopy.querySelector("span").textContent = word;
      window.clearTimeout(codeCopyTimer);
      codeCopyTimer = window.setTimeout(function () { codeCopy.querySelector("span").textContent = "Copy"; }, 1800);
    }
    function manual() {
      var range = document.createRange(); range.selectNodeContents(panel);
      var sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(range);
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (err) { ok = false; }
      said(ok ? "Copied" : "Selected");
    }
    if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(text).then(function () { said("Copied"); }, manual); } else { manual(); }
  });
  })();

  (function () {
    if (!byId("fr-range")) { return; }
  /* Autonomy Frontier: move the limit, see the recommendation change */
  var frRange = byId("fr-range"), frLine = byId("fr-line"), frZone = byId("fr-zone"), frLimit = byId("fr-limit");
  var frPoints = Array.prototype.slice.call(byId("frontier-demo").querySelectorAll(".pt"));
  function frontierRender() {
    var x = Number(frRange.value);
    frLine.setAttribute("x1", x); frLine.setAttribute("x2", x);
    frZone.setAttribute("x", x); frZone.setAttribute("width", Math.max(0, 696 - x));
    if (x > 600) { frLimit.setAttribute("x", x - 8); frLimit.setAttribute("text-anchor", "end"); } else { frLimit.setAttribute("x", x + 8); frLimit.setAttribute("text-anchor", "start"); }
    frPoints.forEach(function (p) { p.classList.toggle("is-out", Number(p.getAttribute("data-x")) > x); });
    var pill = byId("fr-pill"), name = byId("fr-name"), why = byId("fr-why");
    var halos = byId("frontier-demo").querySelectorAll(".halo");
    if (x >= 400) {
      pill.className = "pill is-proceed"; pill.textContent = "Best supported choice";
      name.textContent = "Tested candidate, 72%";
      why.textContent = x >= 618 ? "The idea beyond it fits the limit but stays blocked: insufficient evidence." : "Highest tested completion inside your limit.";
      halos[0].setAttribute("opacity", "0"); halos[1].setAttribute("opacity", "1");
    } else if (x >= 210) {
      pill.className = "pill is-ask"; pill.textContent = "Keep the current agent";
      name.textContent = "Current agent, 61%";
      why.textContent = "No tested candidate fits this limit.";
      halos[0].setAttribute("opacity", "1"); halos[1].setAttribute("opacity", "0");
    } else {
      pill.className = "pill is-ask"; pill.textContent = "Nothing fits";
      name.textContent = "No supported choice";
      why.textContent = "Even the current agent is outside this limit.";
      halos[0].setAttribute("opacity", "0"); halos[1].setAttribute("opacity", "0");
    }
    frRange.setAttribute("aria-valuetext", name.textContent);
  }
  frRange.addEventListener("input", frontierRender);
  frontierRender();
  })();

  (function () {
    if (!byId("reg-btn")) { return; }
  /* Monitoring and registry: a dependency change queues revalidation */
  var regBtn = byId("reg-btn"), regOn = false, regTimers = [];
  var regAfter = Array.prototype.slice.call(byId("registry-demo").querySelectorAll("[data-after]"));
  regBtn.addEventListener("click", function () {
    regOn = !regOn;
    regTimers.forEach(window.clearTimeout); regTimers = [];
    var evidence = byId("reg-evidence"), status = byId("reg-status");
    if (regOn) {
      regAfter.forEach(function (li, i) { if (reduceMotion) { li.hidden = false; } else { regTimers.push(window.setTimeout(function () { li.hidden = false; }, i * 420)); } });
      evidence.className = "pill is-ask"; evidence.textContent = "Stale";
      status.className = "pill is-ask"; status.textContent = "Revalidation queued";
      regBtn.textContent = "Reset";
    } else {
      regAfter.forEach(function (li) { li.hidden = true; });
      evidence.className = "pill is-proceed"; evidence.textContent = "Current";
      status.className = "pill is-proceed"; status.textContent = "Approved version live";
      regBtn.textContent = "Simulate a dependency change";
    }
  });
  })();


  /* ---------- Motion layer: scroll entrances, counters and quiet loops ---------- */
  function countTo(el, target, suffix) {
    suffix = suffix || "%";
    var from = parseInt(el.textContent, 10);
    if (reduceMotion || isNaN(from) || from === target) { el.textContent = target + suffix; return; }
    var start = null, dur = 650;
    if (el._countRaf) { window.cancelAnimationFrame(el._countRaf); }
    function step(t) {
      if (start === null) { start = t; }
      var k = Math.min(1, (t - start) / dur), e = 1 - Math.pow(1 - k, 3);
      el.textContent = Math.round(from + (target - from) * e) + suffix;
      if (k < 1) { el._countRaf = window.requestAnimationFrame(step); } else { el._countRaf = 0; }
    }
    el._countRaf = window.requestAnimationFrame(step);
  }
  (function () {
    if (reduceMotion) { return; }
    var root = document.documentElement;
    root.classList.add("motion");
    var io = "IntersectionObserver" in window ? new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        var el = en.target;
        if (en.isIntersecting) { el.classList.add("is-in"); if (el._onIn) { el._onIn(); } }
        if (el._loop) { el._loop(en.isIntersecting); }
        if (en.isIntersecting && !el._loop) { io.unobserve(el); }
      });
    }, { threshold: 0.25, rootMargin: "0px 0px -40px 0px" }) : null;
    function watch(el) { if (io) { io.observe(el); } else { el.classList.add("is-in"); if (el._onIn) { el._onIn(); } } }
    function index(list) { each(list, function (c, i) { c.style.setProperty("--i", i); }); }

    each(document.querySelectorAll(".tiles, .outcome-tiles, .scope"), function (g) {
      g.classList.add("a-stagger"); index(g.children);
      each(g.children, function (c) { var b = c.querySelector(".ico-box"); if (b) { b.style.setProperty("--i", c.style.getPropertyValue("--i")); } });
      watch(g);
    });
    each(document.querySelectorAll(".bars"), function (g) {
      var labels = g.querySelectorAll(".mono");
      var targets = Array.prototype.map.call(labels, function (m) { return parseInt(m.textContent, 10); });
      each(labels, function (m) { m.textContent = "0% correct"; });
      g._onIn = function () { each(labels, function (m) { m.textContent = "0% correct"; }); each(labels, function (m, i) { window.setTimeout(function () { countTo(m, targets[i], "% correct"); }, 250 * i + 300); }); };
      watch(g);
    });
    each(document.querySelectorAll(".diff, .code[data-panel=\"patch\"]"), function (g) {
      g.classList.add("a-type"); index(g.children); watch(g);
    });
    each(document.querySelectorAll(".kv"), function (g) {
      var kids = g.children;
      each(kids, function (c, i) { c.style.setProperty("--i", Math.floor(i / 2)); });
      watch(g);
    });
    each(document.querySelectorAll(".mini-plot"), function (g) { index(g.querySelectorAll(".mp-pt")); watch(g); });
    each(document.querySelectorAll(".plot"), function (g) { index(g.querySelectorAll(".pt")); watch(g); });
    each(document.querySelectorAll(".record dl"), function (g) { index(g.children); watch(g); });
    each(document.querySelectorAll(".events"), function (g) { watch(g); });

    /* loops: only run while the element is on screen and the tab is visible */
    function looper(el, fn, ms) {
      var timer = 0, on = false;
      el._loop = function (visible) {
        on = visible;
        if (visible && !timer && !document.hidden) { fn(); timer = window.setInterval(fn, ms); }
        if (!visible && timer) { window.clearInterval(timer); timer = 0; }
      };
      document.addEventListener("visibilitychange", function () {
        if (document.hidden && timer) { window.clearInterval(timer); timer = 0; }
        else if (!document.hidden && on) { el._loop(true); }
      });
      watch(el);
    }
    each(document.querySelectorAll(".reasons"), function (g) {
      var items = g.querySelectorAll(".reason"), at = -1;
      looper(g, function () { at = (at + 1) % items.length; each(items, function (r, i) { r.classList.toggle("is-scan", i === at); }); }, 1500);
    });
  })();

  /* ---------- Interaction layer ---------- */
  var finePointer = window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine)").matches;

  /* Cursor spotlight on cards, tiles and panels; a slight tilt on the home cards */
  if (finePointer) {
    each(document.querySelectorAll("a.card, .tile, .outcome-tile, .panel"), function (el) {
      el.classList.add("spot");
      var tilt = !reduceMotion && el.matches("a.card");
      if (tilt) { el.classList.add("tilt"); }
      el.addEventListener("pointermove", function (e) {
        var r = el.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
        el.style.setProperty("--mx", x + "px"); el.style.setProperty("--my", y + "px");
        el.classList.add("is-hot");
        if (tilt) {
          el.style.setProperty("--ry", ((x / r.width - 0.5) * 5).toFixed(2) + "deg");
          el.style.setProperty("--rx", ((0.5 - y / r.height) * 5).toFixed(2) + "deg");
        }
      });
      el.addEventListener("pointerleave", function () {
        el.classList.remove("is-hot");
        el.style.setProperty("--rx", "0deg"); el.style.setProperty("--ry", "0deg");
      });
    });
  }

  /* Home cards: pointing at a card plays its picture again */
  if (!reduceMotion) {
    each(document.querySelectorAll("a.card"), function (card) {
      var art = card.querySelector(".bars, .diff, .mini-plot, .kv"), last = 0;
      var reasons = card.querySelector(".reasons");
      card.addEventListener("pointerenter", function () {
        var now = Date.now();
        if (reasons) {
          var items = reasons.querySelectorAll(".reason");
          each(items, function (r, i) { window.setTimeout(function () { each(items, function (x, j) { x.classList.toggle("is-scan", j === i); }); }, i * 160); });
        }
        if (!art || now - last < 2500 || !art.classList.contains("is-in")) { return; }
        last = now;
        art.classList.add("no-tr"); art.classList.remove("is-in");
        void art.offsetWidth;
        art.classList.remove("no-tr");
        window.requestAnimationFrame(function () { art.classList.add("is-in"); if (art._onIn) { art._onIn(); } });
      });
    });
  }

  /* Home step rail: choose a step to read it; it walks on its own until someone chooses */
  (function () {
    var rail = document.querySelector(".rail"), cap = byId("rail-cap");
    if (!rail || !cap) { return; }
    var items = rail.querySelectorAll("li"), btns = rail.querySelectorAll(".rail-btn"), at = 0, pausedUntil = 0, hold = 0;
    function set(i) {
      at = i;
      each(items, function (li, j) { li.classList.toggle("is-past", j < i); li.classList.toggle("is-active", j === i); });
      each(btns, function (b, j) { b.setAttribute("aria-pressed", String(j === i)); });
      var b = btns[i];
      cap.innerHTML = "";
      var t = document.createElement("b"); t.textContent = b.querySelector(".num").textContent + " " + b.querySelector(".rail-name").textContent + ".";
      var d = document.createElement("span"); d.textContent = b.getAttribute("data-cap");
      cap.appendChild(t); cap.appendChild(document.createTextNode(" ")); cap.appendChild(d);
    }
    each(btns, function (b, i) {
      function choose() { pausedUntil = Date.now() + 9000; set(i); }
      b.addEventListener("click", choose);
      b.addEventListener("focus", choose);
      if (finePointer) { b.addEventListener("pointerenter", choose); }
    });
    set(0);
    if (reduceMotion) { return; }
    var timer = 0, visible = false;
    function tick() {
      if (Date.now() < pausedUntil) { return; }
      if (at === items.length - 1 && hold < 2) { hold++; return; }
      hold = 0; set((at + 1) % items.length);
    }
    function run(on) {
      visible = on;
      if (on && !timer && !document.hidden) { timer = window.setInterval(tick, 1800); }
      if ((!on || document.hidden) && timer) { window.clearInterval(timer); timer = 0; }
    }
    document.addEventListener("visibilitychange", function () { run(visible); });
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (en) { run(en[0].isIntersecting); }, { threshold: 0.3 }).observe(rail);
    } else { run(true); }
  })();

  /* Hero comparison: point at a case to see it in both runs (sample data) */
  (function () {
    var compare = byId("compare"), demo = byId("map-demo");
    if (!compare || !demo) { return; }
    var tip = document.createElement("div"); tip.className = "dot-tip"; tip.hidden = true; tip.setAttribute("role", "status");
    compare.appendChild(tip);
    var hint = document.createElement("p"); hint.className = "field-hint"; hint.textContent = finePointer ? "Point at any case to compare both runs." : "Tap any case to compare both runs.";
    compare.parentNode.insertBefore(hint, compare.nextSibling);
    var reasons = ["an emergency, so a person decides", "the slot is gone at commit", "the price is above the agent's authority", "the job belongs to another tenant"];
    var lit = [];
    function describe(i) {
      if (i < 61) { return ["Both runs complete it correctly."]; }
      if (i < 72) { return ["Current: hands off, certification unknown.", "Candidate: reads certification, books the job."]; }
      return ["Both hand off: " + reasons[i % reasons.length] + "."];
    }
    function show(dot) {
      var i = Number(dot.getAttribute("data-i"));
      lit.forEach(function (d) { d.classList.remove("is-twin"); });
      lit = Array.prototype.slice.call(compare.querySelectorAll('.dot[data-i="' + i + '"]'));
      lit.forEach(function (d) { d.classList.add("is-twin"); });
      tip.innerHTML = "";
      var b = document.createElement("b"); b.textContent = "Case " + (i + 1) + " · sample"; tip.appendChild(b);
      describe(i).forEach(function (line) { var s = document.createElement("span"); s.textContent = line; tip.appendChild(s); });
      var cr = compare.getBoundingClientRect(), r = dot.getBoundingClientRect();
      var x = Math.min(Math.max(r.left + r.width / 2 - cr.left, 120), cr.width - 120);
      tip.style.left = x + "px"; tip.style.top = (r.top - cr.top) + "px"; tip.hidden = false;
    }
    function hide() { lit.forEach(function (d) { d.classList.remove("is-twin"); }); lit = []; tip.hidden = true; }
    compare.addEventListener("pointerover", function (e) { if (e.target.classList && e.target.classList.contains("dot")) { show(e.target); } });
    compare.addEventListener("pointerleave", hide);
    compare.addEventListener("click", function (e) { if (e.target.classList && e.target.classList.contains("dot")) { show(e.target); } });
    document.addEventListener("pointerdown", function (e) { if (!compare.contains(e.target)) { hide(); } });
  })();

  /* Booking example: show what changes for this case, next to the current agent */
  (function () {
    var verdict = byId("verdict"), impact = byId("vs-impact");
    if (!verdict || !impact) { return; }
    var num = impact.querySelector(".vs-impact-num"), text = impact.querySelector(".vs-impact-text");
    function render() {
      var gain = verdict.getAttribute("data-state") === "proceed";
      impact.setAttribute("data-state", gain ? "gain" : "same");
      num.textContent = gain ? "1" : "0";
      text.textContent = gain ? "handoff removed for this case" : "handoffs removed. This case still needs a person.";
      impact.classList.remove("is-pop"); void impact.offsetWidth; impact.classList.add("is-pop");
    }
    new MutationObserver(render).observe(verdict, { attributes: true, attributeFilter: ["data-state"] });
    render();
  })();

  /* Frontier: show the gain while the candidate is inside the limit */
  (function () {
    var range = byId("fr-range"), gain = byId("fr-gain"), chip = byId("fr-delta");
    if (!range || !gain || !chip) { return; }
    function render() { var on = Number(range.value) >= 400; gain.classList.toggle("is-off", !on); chip.hidden = !on; }
    range.addEventListener("input", render); render();
  })();

  /* Frontier: drag the limit straight on the chart */
  (function () {
    var range = byId("fr-range"), demo = byId("frontier-demo");
    if (!range || !demo) { return; }
    var svg = demo.querySelector(".plot"), line = byId("fr-line"), NS = "http://www.w3.org/2000/svg";
    var grip = document.createElementNS(NS, "rect");
    grip.setAttribute("id", "fr-grip"); grip.setAttribute("width", "18"); grip.setAttribute("height", "30"); grip.setAttribute("rx", "5");
    grip.setAttribute("fill", "#9A4F06"); grip.setAttribute("y", "157");
    svg.appendChild(grip);
    function place() { grip.setAttribute("x", Number(range.value) - 9); }
    range.addEventListener("input", place); place();
    function toSvgX(e) { var pt = svg.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY; return pt.matrixTransform(svg.getScreenCTM().inverse()).x; }
    function setX(x) {
      var min = Number(range.min), max = Number(range.max);
      range.value = String(Math.round(Math.min(max, Math.max(min, x)) / 2) * 2);
      range.dispatchEvent(new Event("input", { bubbles: true }));
    }
    var dragging = false;
    svg.addEventListener("pointerdown", function (e) {
      var x = toSvgX(e);
      if (x < 72 || x > 700) { return; }
      if (e.pointerType === "touch" && Math.abs(x - Number(range.value)) > 30) { return; }
      dragging = true; svg.setPointerCapture(e.pointerId); setX(x); e.preventDefault();
    });
    svg.addEventListener("pointermove", function (e) {
      var x = toSvgX(e);
      svg.classList.toggle("is-drag-zone", x >= 72 && x <= 700);
      if (dragging) { setX(x); }
    });
    function stop() { dragging = false; }
    svg.addEventListener("pointerup", stop); svg.addEventListener("pointercancel", stop);
    var hint = document.createElement("p"); hint.className = "plot-hint"; hint.textContent = "Drag the orange limit on the chart, or use the slider.";
    var row = demo.querySelector(".limit-row"); row.parentNode.insertBefore(hint, row);
    void line;
  })();

  /* Patch: point at or focus a line to read why it changed */
  (function () {
    var pre = document.querySelector('#code-demo .code[data-panel="patch"]');
    if (!pre) { return; }
    var notes = [
      "The booking decision the agent already makes.",
      "Before: every routine booking escalated, because certification was never read.",
      "After: read certification first, from the authoritative source.",
      "Check that the technician's certificate is current for this job.",
      "Expired or missing certification still goes to a person.",
      "Book only when every boundary check passes."
    ];
    var note = document.createElement("div"); note.className = "code-note"; note.setAttribute("aria-live", "polite");
    var label = document.createElement("b"), text = document.createElement("span");
    note.appendChild(label); note.appendChild(text);
    pre.parentNode.insertBefore(note, pre.nextSibling);
    var lines = pre.querySelectorAll("span");
    function pick(i) {
      each(lines, function (l, j) { l.classList.toggle("is-note", j === i); });
      label.textContent = "Line " + (i + 1); text.textContent = notes[i] || "";
    }
    function idle() { each(lines, function (l) { l.classList.remove("is-note"); }); label.textContent = "Tip"; text.textContent = "Point at a line, or tab to it, to see why it changed."; }
    each(lines, function (l, i) {
      l.setAttribute("tabindex", "0");
      l.addEventListener("pointerenter", function () { pick(i); });
      l.addEventListener("focus", function () { pick(i); });
      l.addEventListener("click", function () { pick(i); });
    });
    pre.addEventListener("pointerleave", idle);
    idle();
    new MutationObserver(function () { note.hidden = pre.hidden; }).observe(pre, { attributes: true, attributeFilter: ["hidden"] });
  })();
  (function () {
    if (!document.getElementById("map-demo")) { return; }
  /* Autonomy Map demo: current agent and tested candidate side by side, 100 sample cases each */
  (function () {
    var CURRENT = 61, CANDIDATE = 72, NS = "http://www.w3.org/2000/svg";
    var demo = document.getElementById("map-demo");
    var fieldCur = document.getElementById("field-cur"), fieldCand = document.getElementById("field");
    if (!demo || !fieldCur || !fieldCand) { return; }
    var numCur = document.getElementById("readout-cur"), numCand = document.getElementById("readout-num");
    var deltaNum = document.getElementById("delta-num"), compare = document.getElementById("compare");
    function build(svg) {
      var list = [];
      for (var i = 0; i < 100; i++) {
        var c = i % 10, r = Math.floor(i / 10);
        var dot = document.createElementNS(NS, "circle");
        dot.setAttribute("cx", String(10 + c * 20)); dot.setAttribute("cy", String(10 + r * 20)); dot.setAttribute("r", "7");
        dot.setAttribute("class", "dot"); dot.setAttribute("data-i", String(i));
        svg.appendChild(dot); list.push(dot);
      }
      return list;
    }
    var cur = build(fieldCur), cand = build(fieldCand), timers = [];
    function finalState() {
      cur.forEach(function (d, i) { d.setAttribute("class", "dot" + (i < CURRENT ? " is-done" : i < CANDIDATE ? " is-lost" : "")); });
      cand.forEach(function (d, i) { d.setAttribute("class", "dot" + (i < CURRENT ? " is-done" : i < CANDIDATE ? " is-new" : "")); });
      numCur.textContent = CURRENT + "%"; numCand.textContent = CANDIDATE + "%"; deltaNum.textContent = "+" + (CANDIDATE - CURRENT);
      compare.classList.add("is-done");
    }
    function later(fn, ms) { timers.push(window.setTimeout(fn, ms)); }
    function play() {
      timers.forEach(window.clearTimeout); timers = [];
      if (reduceMotion) { finalState(); return; }
      compare.classList.remove("is-done");
      cur.concat(cand).forEach(function (d) { d.setAttribute("class", "dot"); });
      numCur.textContent = "0%"; numCand.textContent = "0%"; deltaNum.textContent = "+0";
      for (var i = 0; i < CURRENT; i++) {
        (function (i) { later(function () { cur[i].setAttribute("class", "dot is-done"); cand[i].setAttribute("class", "dot is-done"); }, 200 + i * 14); })(i);
      }
      later(function () { countTo(numCur, CURRENT); countTo(numCand, CURRENT); }, 200);
      var t0 = 200 + CURRENT * 14 + 350;
      later(function () { for (var j = CURRENT; j < CANDIDATE; j++) { cur[j].setAttribute("class", "dot is-lost"); } }, t0);
      for (var k = CURRENT; k < CANDIDATE; k++) {
        (function (k) { later(function () { cand[k].setAttribute("class", "dot is-new is-pop"); deltaNum.textContent = "+" + (k - CURRENT + 1); numCand.textContent = (k + 1) + "%"; }, t0 + 600 + (k - CURRENT) * 110); })(k);
      }
      later(function () { compare.classList.add("is-done"); }, t0 + 600 + (CANDIDATE - CURRENT) * 110 + 100);
    }
    document.getElementById("cmp-replay").addEventListener("click", play);
    finalState();
    if (!reduceMotion && "IntersectionObserver" in window) {
      var seen = false;
      new IntersectionObserver(function (en, obs) { if (en[0].isIntersecting && !seen) { seen = true; play(); obs.disconnect(); } }, { threshold: 0.35 }).observe(compare);
    }
    demo._cases = { cur: cur, cand: cand, CURRENT: CURRENT, CANDIDATE: CANDIDATE };
  })();

  })();
  (function () {
    if (!document.getElementById("sim")) { return; }
  /* Boundary check simulator */
  var sim = document.getElementById("sim");
  var verdict = document.getElementById("verdict");
  var verdictTitle = document.getElementById("verdict-title");
  var verdictWhy = document.getElementById("verdict-why");
  var checks = document.getElementById("checks");
  var rules = [
    { name: "request", ok: function (v) { return v === "routine"; }, why: { emergency: "Emergencies always go to a person. This boundary does not move." } },
    { name: "cert", ok: function (v) { return v === "current"; }, why: { expired: "The certificate is expired, so the agent keeps the handoff.", missing: "No certification evidence came back, so the agent keeps the handoff." } },
    { name: "slot", ok: function (v) { return v === "open"; }, why: { full: "The slot is gone. The write rechecks availability at commit." } },
    { name: "tenant", ok: function (v) { return v === "match"; }, why: { mismatch: "The job belongs to another tenant, so the agent cannot act on it." } },
    { name: "price", ok: function (v) { return v === "within"; }, why: { over: "The price is above the agent's authority, so a person decides." } }
  ];
  function runSim() {
    var firstFail = null;
    rules.forEach(function (rule) {
      var value = sim.elements[rule.name].value;
      var ok = rule.ok(value);
      var row = checks.querySelector('[data-check="' + rule.name + '"]');
      row.setAttribute("data-ok", String(ok));
      row.querySelector(".state").textContent = ok ? "pass" : "stop";
      if (!ok && !firstFail) { firstFail = rule.why[value]; }
    });
    if (firstFail) {
      verdict.setAttribute("data-state", "ask");
      verdictTitle.textContent = "Escalates to a person";
      verdictWhy.textContent = firstFail;
    } else {
      verdict.setAttribute("data-state", "proceed");
      verdictTitle.textContent = "Books the job";
      verdictWhy.textContent = "Every boundary check passes, so no dispatcher is needed.";
    }
  }
  sim.addEventListener("change", runSim);
  runSim();
  })();
})();

/* Case flow: the product drawn as a live background.
   Each lane is a stream of cases moving left to right through an agent. Left of the decision
   boundary the agent completes them, so they lean forward and move fast. Right of it they wait
   on a person, so they stand upright, slow down and bunch into a queue. The boundary is an
   S-curve taken from the gap in the ExoBound mark. It follows the pointer: move it right and
   the queue clears in green; move it left and the cases stall in amber. A click sends a ripple.
   Decorative only; one still frame under reduced motion. */
(function () {
  "use strict";
  if (!window.requestAnimationFrame || !document.createElement("canvas").getContext) { return; }
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var PI = Math.PI;
  var LEAN = -50 * PI / 180, UPRIGHT = -PI / 2;

  function mix(a, b, t) { return "rgb(" + Math.round(a[0] + (b[0] - a[0]) * t) + "," + Math.round(a[1] + (b[1] - a[1]) * t) + "," + Math.round(a[2] + (b[2] - a[2]) * t) + ")"; }
  function arc(from, to) { var d = to - from; return d - PI * Math.round(d / PI); }
  function noise(n) { var v = Math.sin(n * 12.9898 + 4.1414) * 43758.5453; return v - Math.floor(v); }

  function caseFlow(host, opts) {
    var canvas = document.createElement("canvas");
    canvas.className = "bg-field";
    canvas.setAttribute("aria-hidden", "true");
    host.insertBefore(canvas, host.firstChild);
    var ctx = canvas.getContext("2d");
    var lanesLayer = document.createElement("canvas");
    var LANE = 66, FAST = 56, SLOW = 12, EVERY = 4.6, REACH = 140, RIPPLE_LIFE = 1.5, RIPPLE_SPEED = 460;
    var w = 0, h = 0, dpr = 1, lanes = 0, oy = 0, count = 0;
    var laneY, lanePace, laneEdge, tx, tlane, tside, tflash, tkind, tangle;
    var quiet = [], floor = opts.calm;
    var first = true, center = null, running = false, lastT = 0, t0 = performance.now();
    var pointer = { x: 0, y: 0, active: false };
    var ripples = [];
    var inkCss = mix(opts.ink, opts.ink, 0), waitCss = mix(opts.wait, opts.wait, 0);

    function calmAt(x, y) {
      var m = 1;
      for (var q = 0; q < quiet.length; q++) {
        var dx = Math.max(quiet[q][0] - x, 0, x - quiet[q][2]), dy = Math.max(quiet[q][1] - y, 0, y - quiet[q][3]);
        m = Math.min(m, floor + (1 - floor) * Math.min(1, Math.sqrt(dx * dx + dy * dy) / 56));
      }
      return m;
    }
    function shape() { return { slant: Math.min(0.32, 0.45 * w / Math.max(h, 1)), amp: Math.min(58, w * 0.075) }; }

    function measure() {
      var rect = host.getBoundingClientRect();
      var nw = Math.round(rect.width), nh = Math.round(rect.height);
      if (nw < 2 || nh < 2 || (nw === w && nh === h)) { return; }
      w = nw; h = nh;
      floor = w < 720 ? opts.calm * 0.6 : opts.calm;
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = lanesLayer.width = Math.max(1, Math.round(w * dpr));
      canvas.height = lanesLayer.height = Math.max(1, Math.round(h * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      quiet = [];
      Array.prototype.forEach.call(host.querySelectorAll(opts.quiet), function (el) {
        var r = el.getBoundingClientRect();
        if (r.width && r.height) { quiet.push([r.left - rect.left - 12, r.top - rect.top - 12, r.right - rect.left + 12, r.bottom - rect.top + 12]); }
      });

      lanes = Math.max(1, Math.floor((h - 20) / LANE) + 1);
      oy = (h - (lanes - 1) * LANE) / 2;
      laneY = new Float32Array(lanes); lanePace = new Float32Array(lanes); laneEdge = new Float32Array(lanes);
      var sh = shape(), baseCenter = w * opts.base(), perLane = [], l, i;
      count = 0;
      for (l = 0; l < lanes; l++) {
        laneY[l] = oy + l * LANE;
        lanePace[l] = 0.78 + noise(l + 31) * 0.5;
        var e = Math.min(w, Math.max(0, baseCenter + sh.slant * (h / 2 - laneY[l]) + sh.amp * Math.sin((laneY[l] / h) * 5.6)));
        var n = Math.max(3, Math.round((e / FAST + (w - e) / SLOW) / EVERY));
        perLane.push([n, e]); count += n;
      }
      tx = new Float32Array(count); tlane = new Uint16Array(count); tside = new Uint8Array(count);
      tflash = new Float32Array(count); tkind = new Uint8Array(count); tangle = new Float32Array(count);
      var k = 0;
      for (l = 0; l < lanes; l++) {
        var num = perLane[l][0], eb = perLane[l][1], total = eb / FAST + (w - eb) / SLOW, lead = noise(l + 97);
        for (i = 0; i < num; i++) {
          var at = ((i + lead) / num) * total;
          tx[k] = at < eb / FAST ? at * FAST : eb + (at - eb / FAST) * SLOW;
          tlane[k] = l; tangle[k] = UPRIGHT; k++;
        }
      }

      var lc = lanesLayer.getContext("2d");
      lc.setTransform(dpr, 0, 0, dpr, 0, 0);
      lc.clearRect(0, 0, w, h);
      lc.strokeStyle = inkCss; lc.lineWidth = 1;
      for (l = 0; l < lanes && opts.lane > 0; l++) {
        for (var x = 0; x < w; x += 17) {
          lc.globalAlpha = opts.lane * calmAt(x + 8, laneY[l]);
          lc.beginPath(); lc.moveTo(x, laneY[l]); lc.lineTo(Math.min(w, x + 17), laneY[l]); lc.stroke();
        }
      }

      first = true;
      if (center === null) { center = reduce ? baseCenter : -0.2 * w; }
      if (reduce || !running) { render(performance.now(), 0); }
    }

    function render(now, dt) {
      var t = (now - t0) / 1000, sh = shape();
      var target = pointer.active ? pointer.x - sh.slant * (h / 2 - pointer.y) : w * (opts.base() + (reduce ? 0 : 0.045 * Math.sin(t * 0.38)));
      if (reduce) { center = target; } else { center += (target - center) * (1 - Math.exp(-dt * (pointer.active ? 5.5 : 1.4))); }
      var phase = reduce ? 0 : t * 0.22;
      var turn = reduce || first ? 1 : 1 - Math.exp(-dt * 7);
      function edge(y) { return center + sh.slant * (h / 2 - y) + sh.amp * Math.sin((y / h) * 5.6 + phase); }
      var l, k, r, dx, dy;

      for (r = ripples.length - 1; r >= 0; r--) { if (now - ripples[r].t > RIPPLE_LIFE * 1000) { ripples.splice(r, 1); } }

      ctx.clearRect(0, 0, w, h);
      ctx.globalAlpha = 1;
      ctx.drawImage(lanesLayer, 0, 0, w, h);

      /* The boundary: a hairline, with one decision gate where it crosses each lane. */
      ctx.strokeStyle = inkCss; ctx.lineWidth = 1;
      for (var ly = -12; ly < h + 12; ly += 12) {
        ctx.globalAlpha = opts.line * calmAt(edge(ly + 6), ly + 6);
        ctx.beginPath(); ctx.moveTo(edge(ly), ly); ctx.lineTo(edge(ly + 12), ly + 12); ctx.stroke();
      }
      ctx.lineWidth = 1.3;
      for (l = 0; l < lanes; l++) {
        laneEdge[l] = edge(laneY[l]);
        ctx.globalAlpha = Math.min(1, opts.line * 2.6) * calmAt(laneEdge[l], laneY[l]);
        ctx.fillStyle = opts.ground;
        ctx.beginPath(); ctx.arc(laneEdge[l], laneY[l], 2.2, 0, 6.2832); ctx.fill(); ctx.stroke();
      }
      if (w >= 720 && opts.label > 0) {
        var topY = oy + LANE / 2, ex = edge(topY);
        ctx.font = "500 10.5px \"IBM Plex Mono\", ui-monospace, monospace";
        ctx.textBaseline = "middle"; ctx.fillStyle = inkCss; ctx.globalAlpha = opts.label;
        ctx.textAlign = "right"; ctx.fillText("AGENT COMPLETES", ex - 16, topY);
        ctx.fillStyle = waitCss; ctx.globalAlpha = Math.min(1, opts.label * 1.25);
        ctx.textAlign = "left"; ctx.fillText("WAITS ON A PERSON", ex + 16, topY);
      }

      /* The cases. */
      ctx.lineCap = "butt";
      for (k = 0; k < count; k++) {
        l = tlane[k];
        var y = laneY[l], bx = laneEdge[l], x = tx[k];
        var s = x < bx ? 1 : 0;
        if (!first && s !== tside[k]) { tflash[k] = 1; tkind[k] = s; }
        tside[k] = s;
        var near = 0;
        if (pointer.active) {
          dx = x - pointer.x; dy = y - pointer.y;
          var d2 = dx * dx + dy * dy;
          if (d2 < REACH * REACH) { near = 1 - Math.sqrt(d2) / REACH; }
        }
        var push = 0;
        for (r = 0; r < ripples.length; r++) {
          var age = (now - ripples[r].t) / 1000;
          dx = x - ripples[r].x; dy = y - ripples[r].y;
          var off = Math.abs(Math.sqrt(dx * dx + dy * dy) - age * RIPPLE_SPEED);
          if (off < 24) {
            var boost = (1 - off / 24) * (1 - age / RIPPLE_LIFE);
            push += boost;
            if (boost * 0.85 > tflash[k]) { tflash[k] = boost * 0.85; tkind[k] = 1; }
          }
        }
        var f = tflash[k];
        var want = s ? LEAN : UPRIGHT + arc(UPRIGHT, LEAN) * Math.min(1, near * 0.9 + push);
        var a = tangle[k] + arc(tangle[k], want) * turn;
        tangle[k] = a;

        var alpha = (s ? opts.on : opts.off) + near * 0.16;
        var len = (s ? 9 : 6) + near * 2;
        ctx.lineWidth = s ? 1.5 : 1.2;
        if (f > 0) {
          alpha += (0.6 - alpha) * f; len += f * 2;
          ctx.strokeStyle = mix(s ? opts.ink : opts.wait, tkind[k] ? opts.gain : opts.loss, Math.min(1, f * 1.6));
          f -= dt * (tkind[k] ? 0.8 : 1.6);
          tflash[k] = f > 0 ? f : 0;
        } else {
          ctx.strokeStyle = s ? inkCss : waitCss;
        }
        alpha *= calmAt(x, y);
        if (alpha > 0.012 && x > -8 && x < w + 8) {
          var hx = Math.cos(a) * len / 2, hy = Math.sin(a) * len / 2;
          ctx.globalAlpha = alpha > 1 ? 1 : alpha;
          ctx.beginPath(); ctx.moveTo(x - hx, y - hy); ctx.lineTo(x + hx, y + hy); ctx.stroke();
        }

        if (dt > 0) {
          x += (s ? FAST : SLOW) * lanePace[l] * (1 + push * 2.5) * dt;
          if (x > w + 12) { x = -12; tside[k] = x < bx ? 1 : 0; tflash[k] = 0; }
          tx[k] = x;
        }
      }
      ctx.globalAlpha = 1;
      first = false;
    }

    function frame(now) {
      if (!running) { return; }
      var dt = Math.min((now - lastT) / 1000, 0.05);
      lastT = now;
      render(now, dt);
      window.requestAnimationFrame(frame);
    }
    function start() { if (running || reduce) { return; } running = true; lastT = performance.now(); window.requestAnimationFrame(frame); }
    function stop() { running = false; }

    measure();
    if (window.ResizeObserver) { new ResizeObserver(measure).observe(host); } else { window.addEventListener("resize", measure); }
    if (document.fonts && document.fonts.ready) { document.fonts.ready.then(function () { w = 0; measure(); }); }
    if (reduce) { return; }

    function local(e) { var r = canvas.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
    function ignored(e) { return opts.ignore && e.target && e.target.closest && e.target.closest(opts.ignore); }
    host.addEventListener("pointermove", function (e) {
      if (e.pointerType === "touch" || ignored(e)) { pointer.active = false; return; }
      var p = local(e); pointer.x = p.x; pointer.y = p.y; pointer.active = true;
    });
    host.addEventListener("pointerleave", function () { pointer.active = false; });
    host.addEventListener("pointerdown", function (e) {
      if (ignored(e)) { return; }
      var p = local(e);
      ripples.push({ x: p.x, y: p.y, t: performance.now() });
      if (ripples.length > 3) { ripples.shift(); }
    });
    if (window.IntersectionObserver) {
      new IntersectionObserver(function (entries) { if (entries[0].isIntersecting) { start(); } else { stop(); } }, { rootMargin: "80px" }).observe(host);
    } else { start(); }
  }

  var demo = document.getElementById("map-demo");
  Array.prototype.forEach.call(document.querySelectorAll(".hero"), function (hero) {
    var sub = hero.classList.contains("hero-sub");
    caseFlow(hero, {
      ink: [14, 15, 17], wait: [154, 79, 6], gain: [10, 116, 88], loss: [154, 79, 6], ground: "#F5F6F3",
      on: 0.26, off: 0.22, lane: 0, line: 0.12, label: 0, calm: 0.12,
      quiet: ".hero-copy, .sub-copy", ignore: "#map-demo",
      base: sub ? function () { return 0.64; } : function () { return demo && demo.getAttribute("data-mode") === "candidate" ? 0.44 : 0.3; }
    });
  });
  var close = document.querySelector(".close");
  if (close) {
    caseFlow(close, {
      ink: [255, 255, 255], wait: [232, 160, 74], gain: [69, 201, 160], loss: [232, 160, 74], ground: "#0E0F11",
      on: 0.3, off: 0.26, lane: 0, line: 0.14, label: 0, calm: 0.12,
      quiet: "h2, .lead, .close-actions, .bring", ignore: null,
      base: function () { return 0.62; }
    });
  }
})();

