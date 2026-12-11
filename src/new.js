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
  var graphDemo = byId("graph-demo"), graphDetail = byId("g-detail"), graphReadout = byId("g-readout");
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
    countTo(graphReadout, mode === "candidate" ? 72 : 61);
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
      g._onIn = function () { each(labels, function (m, i) { window.setTimeout(function () { countTo(m, targets[i], "% correct"); }, 250 * i + 300); }); };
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
    each(document.querySelectorAll(".rail"), function (g) {
      var items = g.querySelectorAll("li"), at = -1, hold = 0;
      looper(g, function () {
        if (at === items.length - 1 && hold < 2) { hold++; return; }
        hold = 0; at = (at + 1) % items.length;
        each(items, function (li, i) { li.classList.toggle("is-past", i < at); li.classList.toggle("is-active", i === at); });
      }, 900);
    });
  })();
