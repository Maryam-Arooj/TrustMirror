(function () {
  "use strict";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  function $(id) { return document.getElementById(id); }

  /* sidebar on phones */
  var side = $("side"), menuBtn = $("menuBtn"), sideClose = $("sideClose");
  function setSide(open) {
    if (!side) { return; }
    side.classList.toggle("is-open", open);
    if (menuBtn) { menuBtn.setAttribute("aria-expanded", open ? "true" : "false"); }
    if (open && sideClose) { sideClose.focus(); }
  }
  if (menuBtn) { menuBtn.addEventListener("click", function () { setSide(true); }); }
  if (sideClose) { sideClose.addEventListener("click", function () { setSide(false); if (menuBtn) { menuBtn.focus(); } }); }
  document.addEventListener("click", function (e) {
    if (side && side.classList.contains("is-open") && !side.contains(e.target) && e.target !== menuBtn && !(menuBtn && menuBtn.contains(e.target))) { setSide(false); }
  });

  /* paste + scan form with agent steps */
  var urlInput = $("url"), pasteBtn = $("pasteBtn"), form = $("checkForm"), checking = $("checking"), err = $("urlError");
  if (pasteBtn && urlInput) {
    if (!(navigator.clipboard && navigator.clipboard.readText)) { pasteBtn.hidden = true; }
    pasteBtn.addEventListener("click", function (e) {
      e.preventDefault();
      navigator.clipboard.readText().then(function (txt) { urlInput.value = (txt || "").trim(); urlInput.focus(); }).catch(function () { urlInput.focus(); });
    });
  }
  if (form && urlInput) {
    urlInput.addEventListener("input", function () { if (err) { err.hidden = true; } });
    form.addEventListener("submit", function (e) {
      if (!urlInput.value.trim()) { e.preventDefault(); if (err) { err.hidden = false; } urlInput.focus(); return; }
      if (!checking || reduce) { return; }
      e.preventDefault();
      checking.hidden = false;
      var items = checking.querySelectorAll("li"), i = 0;
      (function step() {
        if (i > 0) { items[i - 1].className = "is-done"; }
        if (i < items.length) { items[i].className = "is-active"; i += 1; setTimeout(step, 520); } else { form.submit(); }
      })();
    });
  }
  document.querySelectorAll(".chip[href^='/scan']").forEach(function (a) {
    a.addEventListener("click", function (e) {
      if (!form || !checking || reduce) { return; }
      e.preventDefault();
      urlInput.value = decodeURIComponent(a.getAttribute("href").split("url=")[1] || "");
      if (form.requestSubmit) { form.requestSubmit(); } else { form.submit(); }
    });
  });

  /* gauge animation */
  if (!reduce) {
    document.querySelectorAll(".gauge--lg .gauge__bar").forEach(function (bar) {
      var target = bar.getAttribute("stroke-dashoffset"), full = bar.style.getPropertyValue("--full");
      if (!full) { return; }
      bar.setAttribute("stroke-dashoffset", full);
      requestAnimationFrame(function () { requestAnimationFrame(function () { bar.setAttribute("stroke-dashoffset", target); }); });
    });
    document.querySelectorAll(".gauge--lg [data-count]").forEach(function (el) {
      var end = parseInt(el.getAttribute("data-count"), 10) || 0, t0 = null;
      (function tick(ts) {
        if (ts) { if (!t0) { t0 = ts; } var p = Math.min(1, (ts - t0) / 1000); el.textContent = Math.round(end * (1 - Math.pow(1 - p, 3))); if (p >= 1) { return; } }
        requestAnimationFrame(tick);
      })();
    });
  }

  /* tabs (keyboard: arrows) */
  document.querySelectorAll("[data-tabs]").forEach(function (box) {
    var tabs = Array.prototype.slice.call(box.querySelectorAll("[role=tab]"));
    function select(tab) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.tabIndex = on ? 0 : -1;
        var p = $(t.getAttribute("aria-controls"));
        if (p) { p.hidden = !on; }
      });
    }
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () { select(t); });
      t.addEventListener("keydown", function (e) {
        var j = e.key === "ArrowRight" ? i + 1 : e.key === "ArrowLeft" ? i - 1 : null;
        if (j === null) { return; }
        e.preventDefault(); var n = tabs[(j + tabs.length) % tabs.length]; select(n); n.focus();
      });
    });
  });

  /* export PDF (browser print to PDF) + share */
  var printBtn = $("printBtn");
  if (printBtn) { printBtn.addEventListener("click", function () { window.print(); }); }
  var shareBtn = $("shareBtn");
  if (shareBtn) {
    shareBtn.addEventListener("click", function () {
      var url = shareBtn.getAttribute("data-url");
      if (navigator.share) { navigator.share({ title: "TrustMirror report", url: url }).catch(function () {}); return; }
      if (navigator.clipboard) {
        navigator.clipboard.writeText(url).then(function () {
          var old = shareBtn.innerHTML; shareBtn.textContent = shareBtn.getAttribute("data-copied");
          setTimeout(function () { shareBtn.innerHTML = old; }, 1800);
        });
      }
    });
  }

  /* impersonating domains: filters + detail drawer */
  var rows = $("rows"), dataEl = $("siteData");
  if (rows && dataEl) {
    var sites = JSON.parse(dataEl.textContent), txt = JSON.parse($("siteText").textContent);
    var fq = $("fq"), fb = $("fb"), fs = $("fs"), fo = $("fo"), shown = $("shown"), noMatch = $("noMatch");
    function apply() {
      var q = (fq.value || "").toLowerCase(), n = 0;
      Array.prototype.forEach.call(rows.querySelectorAll("tr"), function (tr) {
        var ok = (!q || tr.getAttribute("data-q").indexOf(q) > -1) && (!fb.value || tr.getAttribute("data-brand") === fb.value) &&
                 (!fs.value || tr.getAttribute("data-status") === fs.value) && (!fo.value || tr.getAttribute("data-source") === fo.value);
        tr.hidden = !ok; if (ok) { n += 1; }
      });
      shown.textContent = n; noMatch.hidden = n > 0;
    }
    [fq, fb, fs, fo].forEach(function (el) { el.addEventListener("input", apply); el.addEventListener("change", apply); });
    apply();

    var drawer = $("drawer"), lastFocus = null;
    function setText(id, v) { $(id).textContent = v || "—"; }
    function open(i) {
      var s = sites[i]; if (!s) { return; }
      lastFocus = document.activeElement;
      setText("dDomain", s.domain); setText("dTarget", s.target); setText("dOfficial", s.closest_official);
      setText("dFound", s.first_seen); setText("dSource", s.source); setText("dTld", s.platform ? "" : "." + s.tld);
      setText("dPlatform", s.platform || txt.own); setText("dSim", s.similarity + "%");
      var bar = $("dSimBar"); bar.className = "simbar" + (s.similarity < 80 ? " simbar--low" : ""); bar.firstElementChild.style.width = s.similarity + "%";
      $("dStatus").innerHTML = ""; var st = document.createElement("span"); st.className = "st st--" + s.status; st.textContent = txt[s.status]; $("dStatus").appendChild(st);
      var ul = $("dFactors"); ul.innerHTML = "";
      (s.factors.length ? s.factors : [{ severity: "low", text: txt.none }]).forEach(function (f) {
        var li = document.createElement("li"), dot = document.createElement("span");
        dot.className = "sev sev--" + f.severity; li.appendChild(dot); li.appendChild(document.createTextNode(f.text)); ul.appendChild(li);
      });
      setText("dNote", s.note);
      $("dScan").href = "/scan?url=" + encodeURIComponent(s.domain);
      var ev = $("dEvidence"); if (s.evidence_url) { ev.hidden = false; ev.href = s.evidence_url; } else { ev.hidden = true; }
      drawer.hidden = false; $("dClose").focus();
    }
    function close() { drawer.hidden = true; if (lastFocus) { lastFocus.focus(); } }
    rows.addEventListener("click", function (e) {
      if (e.target.closest("a")) { return; }
      var tr = e.target.closest("tr"); if (tr) { open(+tr.getAttribute("data-i")); }
    });
    rows.addEventListener("keydown", function (e) {
      if (e.key === "Enter" && e.target.tagName === "TR") { open(+e.target.getAttribute("data-i")); }
    });
    $("dClose").addEventListener("click", close);
    drawer.addEventListener("click", function (e) { if (e.target === drawer) { close(); } });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !drawer.hidden) { close(); } });
  }
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && side && side.classList.contains("is-open")) { setSide(false); } });

  /* review form */
  var msg = $("message"), count = $("count"), reviewForm = $("reviewForm"), formError = $("formError");
  if (msg && count) { msg.addEventListener("input", function () { count.textContent = msg.value.length + "/2000"; }); }
  if (reviewForm && formError) {
    reviewForm.addEventListener("submit", function (e) {
      var bad = Array.prototype.filter.call(reviewForm.querySelectorAll("[required]"), function (f) { return !f.checkValidity(); });
      if (bad.length) {
        e.preventDefault();
        formError.textContent = "Please fill: " + bad.map(function (f) { return f.labels && f.labels[0] ? f.labels[0].firstChild.textContent.trim() : f.name; }).join(", ");
        formError.hidden = false; bad[0].focus();
      }
    });
  }

  /* PWA */
  if ("serviceWorker" in navigator) { window.addEventListener("load", function () { navigator.serviceWorker.register("/sw.js").catch(function () {}); }); }
  var deferred = null, box = $("install");
  window.addEventListener("beforeinstallprompt", function (e) {
    e.preventDefault(); deferred = e;
    try { if (localStorage.getItem("tm_install_x")) { return; } } catch (x) {}
    if (box) { box.hidden = false; }
  });
  var ib = $("installBtn"), ix = $("installX");
  if (ib) { ib.addEventListener("click", function () { if (deferred) { deferred.prompt(); deferred = null; } box.hidden = true; }); }
  if (ix) { ix.addEventListener("click", function () { box.hidden = true; try { localStorage.setItem("tm_install_x", "1"); } catch (x) {} }); }
})();

/* live monitor (D-38): polls /api/live every 2.5 s */
(function () {
  "use strict";
  var feedEl = document.getElementById("feed");
  if (!feedEl) { return; }
  var lastId = 0, paused = false, mix = { high: 0, medium: 0, low: 0, official: 0, neutral: 0 };
  var txt = JSON.parse(document.getElementById("liveText").textContent);
  var pings = document.getElementById("pings"), SVGNS = "http://www.w3.org/2000/svg";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  function setNum(id, v) {
    var el = document.getElementById(id); if (!el) { return; }
    var from = parseInt(el.textContent, 10) || 0;
    if (reduce || from === v) { el.textContent = v; return; }
    var t0 = performance.now();
    (function step() {
      var p = Math.min(1, (performance.now() - t0) / 600);
      el.textContent = Math.round(from + (v - from) * p);
      if (p < 1) { requestAnimationFrame(step); }
    })();
  }
  function ping(pt) {
    if (!pings || !pt) { return; }
    var g = document.createElementNS(SVGNS, "g");
    var ring = document.createElementNS(SVGNS, "circle"); ring.setAttribute("cx", pt.x); ring.setAttribute("cy", pt.y); ring.setAttribute("r", 7); ring.setAttribute("class", "ping-ring ping-ring--" + pt.type);
    var dot = document.createElementNS(SVGNS, "circle"); dot.setAttribute("cx", pt.x); dot.setAttribute("cy", pt.y); dot.setAttribute("r", 3.6); dot.setAttribute("class", "ping ping--" + pt.type);
    g.appendChild(ring); g.appendChild(dot); pings.appendChild(g);
    while (pings.childNodes.length > 40) { pings.removeChild(pings.firstChild); }
  }
  function agentBusy(name, text) {
    var key = name === "Orchestrator" ? "Domain Agent" : name;
    var el = document.querySelector('.agent[data-agent="' + key + '"]'); if (!el) { return; }
    el.querySelector(".agent__last").textContent = text;
    el.classList.add("is-busy"); clearTimeout(el._t); el._t = setTimeout(function () { el.classList.remove("is-busy"); }, 1400);
  }
  function addEvent(e) {
    var li = document.createElement("li");
    var tm = document.createElement("span"); tm.className = "tm"; tm.textContent = e.time;
    var head = document.createElement("span");
    var ag = document.createElement("span"); ag.className = "ag"; ag.textContent = e.agent;
    head.appendChild(ag);
    if (e.domain) { var dm = document.createElement("span"); dm.className = "dm"; dm.textContent = " · " + e.domain; head.appendChild(dm); }
    if (e.level && e.level !== "info") { var lv = document.createElement("span"); lv.className = "lv lv--" + e.level; lv.textContent = e.level.toUpperCase(); head.appendChild(lv); }
    if (e.real) { var rl = document.createElement("span"); rl.className = "lv lv--real"; rl.textContent = txt.real; head.appendChild(rl); }
    var tx = document.createElement("span"); tx.className = "tx"; tx.textContent = e.text;
    li.appendChild(tm); li.appendChild(head); li.appendChild(tx);
    feedEl.insertBefore(li, feedEl.firstChild);
    while (feedEl.childNodes.length > 80) { feedEl.removeChild(feedEl.lastChild); }
    agentBusy(e.agent, (e.domain ? e.domain + " · " : "") + e.text);
    if (e.point) { ping(e.point); }
    if ((e.kind === "verdict" || e.real) && mix.hasOwnProperty(e.level)) { mix[e.level] += 1; }
  }
  function drawSeries(s) {
    var mx = Math.max.apply(null, s) * 1.15 || 1, w = 600, h = 180, n = s.length;
    var pts = s.map(function (v, i) { return [i * (w / (n - 1)), h - (v / mx) * (h - 12)]; });
    var d = "M" + pts.map(function (p) { return p[0].toFixed(1) + "," + p[1].toFixed(1); }).join(" L");
    document.getElementById("areaLine").setAttribute("d", d);
    document.getElementById("areaFill").setAttribute("d", d + " L" + w + "," + h + " L0," + h + " Z");
  }
  function drawMix() {
    var tot = 0, k; for (k in mix) { tot = Math.max(tot, mix[k]); }
    document.querySelectorAll("#mix li").forEach(function (li) {
      var v = mix[li.getAttribute("data-k")] || 0;
      li.querySelector(".fill").style.width = (tot ? 100 * v / tot : 0) + "%"; li.querySelector("b").textContent = v;
    });
  }
  function poll() {
    if (paused) { return; }
    fetch("/api/live?after=" + lastId, { credentials: "same-origin" }).then(function (r) { return r.json(); }).then(function (data) {
      var evs = data.events || [], i = 0;
      lastId = data.last_id || lastId;
      (function drip() {
        if (i >= evs.length) { return; }
        addEvent(evs[i]); i += 1; drawMix();
        setTimeout(drip, evs.length > 8 ? 60 : 380);
      })();
      setNum("sChecks", data.stats.checks); setNum("sHigh", data.stats.high); setNum("sWatch", data.stats.watch);
      drawSeries(data.series || []);
      document.getElementById("clock").textContent = data.server_time;
    }).catch(function () {});
  }
  var pb = document.getElementById("pauseBtn");
  if (pb) {
    pb.addEventListener("click", function () {
      paused = !paused;
      pb.querySelector("span").textContent = paused ? pb.getAttribute("data-resume") : pb.getAttribute("data-pause");
      pb.querySelector("i").className = "ti " + (paused ? "ti-player-play" : "ti-player-pause");
      if (!paused) { poll(); }
    });
  }
  setInterval(function () { var c = document.getElementById("clock"); if (c && !paused) { var d = new Date(Date.now() + (new Date().getTimezoneOffset() + 300) * 60000); c.textContent = d.toTimeString().slice(0, 8); } }, 1000);
  poll(); setInterval(poll, 2500);
})();

/* ===== D-39: network graph highlight ===== */
(function () {
  var svg = document.getElementById('netSvg');
  if (!svg) return;
  var info = document.getElementById('netInfo');
  var nodes = Array.prototype.slice.call(svg.querySelectorAll('.n'));
  var edges = Array.prototype.slice.call(svg.querySelectorAll('.e'));
  var byId = {};
  nodes.forEach(function (n) { byId[n.getAttribute('data-id')] = n; });
  var KIND = { 'd': 'Domain', 'b': 'Brand', 'h': 'Hosting', 'r': 'Registrar' };

  function clear() {
    svg.classList.remove('is-focus');
    nodes.concat(edges).forEach(function (el) { el.classList.remove('on'); });
    info.classList.remove('on');
    document.querySelectorAll('.camp.on').forEach(function (c) { c.classList.remove('on'); });
  }
  function focus(ids) {
    clear();
    svg.classList.add('is-focus');
    var set = {};
    ids.forEach(function (i) { set[i] = 1; });
    edges.forEach(function (e) {
      var a = e.getAttribute('data-a'), b = e.getAttribute('data-b');
      if (set[a] || set[b]) {
        e.classList.add('on');
        if (byId[a]) byId[a].classList.add('on');
        if (byId[b]) byId[b].classList.add('on');
      }
    });
    ids.forEach(function (i) { if (byId[i]) byId[i].classList.add('on'); });
  }
  function show(n) {
    var id = n.getAttribute('data-id');
    focus([id]);
    var links = edges.filter(function (e) { return e.getAttribute('data-a') === id || e.getAttribute('data-b') === id; }).length;
    var label = id.slice(2);
    info.innerHTML = '';
    var b = document.createElement('b'); b.textContent = label; info.appendChild(b);
    info.appendChild(document.createTextNode(KIND[id[0]] + ' · ' + links + ' link' + (links === 1 ? '' : 's')));
    info.classList.add('on');
  }
  nodes.forEach(function (n) {
    n.addEventListener('mouseenter', function () { show(n); });
    n.addEventListener('focus', function () { show(n); });
    n.addEventListener('click', function (ev) { ev.stopPropagation(); show(n); });
  });
  svg.addEventListener('mouseleave', clear);
  document.addEventListener('click', function (ev) { if (!ev.target.closest('.camp') && !ev.target.closest('#netSvg')) clear(); });
  document.querySelectorAll('.camp').forEach(function (c) {
    c.addEventListener('click', function () {
      var k = c.getAttribute('data-camp');
      var ids = nodes.filter(function (n) { return n.classList.contains('n--camp' + k); }).map(function (n) { return n.getAttribute('data-id'); });
      focus(ids);
      c.classList.add('on');
      svg.scrollIntoView({ behavior: 'smooth', block: 'center' });
    });
  });
})();
