/* Font detail pages: tabs, type tester, size waterfall, copy buttons and the
   character browser. Each page describes its font in
   <script type="application/json" id="font-config">. */
(function () {
  var config = JSON.parse(document.getElementById("font-config").textContent);
  var styles = config.styles || [{ name: "Regular", weight: 400, style: "normal" }];
  var axes = config.axes || [];
  var features = config.features || [];

  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  // ---------- tabs, with the open tab kept in the address (#glyphs, ...) ----------
  var tabs = Array.prototype.slice.call(document.querySelectorAll('[role="tab"]'));
  function select(tab, focus) {
    tabs.forEach(function (t) {
      var on = t === tab;
      t.setAttribute("aria-selected", on ? "true" : "false");
      t.tabIndex = on ? 0 : -1;
      $(t.getAttribute("aria-controls")).hidden = !on;
    });
    if (focus) tab.focus();
    if (tab.getAttribute("aria-controls") === "glyphs") loadGlyphs();
  }
  tabs.forEach(function (t, i) {
    t.addEventListener("click", function () {
      select(t);
      history.replaceState(null, "", "#" + t.getAttribute("aria-controls"));
    });
    t.addEventListener("keydown", function (e) {
      var n = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
      if (n) { e.preventDefault(); select(tabs[(i + n + tabs.length) % tabs.length], true); }
    });
  });
  function fromHash() {
    var t = tabs.filter(function (t) { return "#" + t.getAttribute("aria-controls") === location.hash; })[0];
    if (t) select(t);
  }
  window.addEventListener("hashchange", fromHash);

  // ---------- type tester ----------
  var text = $("testText"), styleSel = $("testStyle"), size = $("testSize"), sizeVal = $("testSizeVal");
  var rowsEl = $("testerRows"), axesEl = $("testAxes"), featEl = $("testFeatures"), waterEl = $("waterfall");
  var axisInputs = {};

  if (styles.length > 1) {
    styleSel.appendChild(new Option(config.allLabel || "All styles", "all", true, true));
  }
  styles.forEach(function (s, i) { styleSel.appendChild(new Option(s.name, String(i), styles.length === 1, styles.length === 1)); });
  if (axes.length) styleSel.appendChild(new Option("Custom", "custom"));
  if (styles.length === 1 && !axes.length) styleSel.hidden = true;

  axes.forEach(function (a) {
    var row = el("div", "axis");
    var id = "axis-" + a.tag;
    var label = el("label", null, a.name);
    label.htmlFor = id;
    var input = document.createElement("input");
    input.type = "range"; input.id = id; input.min = a.min; input.max = a.max; input.step = a.step || 1; input.value = a.value;
    var out = el("span", null, String(a.value));
    input.addEventListener("input", function () {
      out.textContent = input.value;
      if (a.tag === "wght" && styleSel.value !== "custom") styleSel.value = "custom";
      render();
    });
    row.appendChild(label); row.appendChild(input); row.appendChild(out);
    axesEl.appendChild(row);
    axisInputs[a.tag] = { input: input, row: row };
  });

  var featBoxes = [];
  if (features.length && featEl) {
    var det = el("details", "features");
    var sum = el("summary", null, "OpenType features ");
    var count = el("span", null, "");
    sum.appendChild(count);
    var list = el("div", "list");
    features.forEach(function (f) {
      var lab = document.createElement("label");
      var box = document.createElement("input");
      box.type = "checkbox"; box.value = f[0];
      box.addEventListener("change", function () { render(); });
      featBoxes.push(box);
      lab.appendChild(box);
      lab.appendChild(document.createTextNode(f[1] + " "));
      lab.appendChild(el("code", null, f[0]));
      list.appendChild(lab);
    });
    det.appendChild(sum); det.appendChild(list);
    featEl.appendChild(det);
    featEl._count = count;
  }

  function featureSettings() {
    var on = featBoxes.filter(function (b) { return b.checked; }).map(function (b) { return '"' + b.value + '" 1'; });
    if (featEl && featEl._count) featEl._count.textContent = on.length ? "(" + on.length + " on)" : "";
    return on.length ? on.join(", ") : "normal";
  }
  function variations(includeWeight) {
    var parts = [];
    axes.forEach(function (a) {
      if (a.tag === "wght" && !includeWeight) return;
      if (a.tag !== "wght") parts.push('"' + a.tag + '" ' + axisInputs[a.tag].input.value);
    });
    return parts.length ? parts.join(", ") : "normal";
  }
  function applyFace(node, s, custom) {
    node.style.fontFamily = "var(--font)";
    node.style.fontWeight = custom && axisInputs.wght ? axisInputs.wght.input.value : s.weight;
    node.style.fontStyle = s.style || "normal";
    node.style.fontVariationSettings = variations(custom);
    node.style.fontFeatureSettings = featureSettings();
  }
  function chosen() {
    var v = styleSel.value;
    if (v === "all") return styles.map(function (s) { return [s, false]; });
    if (v === "custom") return [[{ name: "Custom", weight: 400, style: "normal" }, true]];
    return [[styles[+v] || styles[0], false]];
  }
  function render() {
    var t = text.value.length ? text.value : "Type something above";
    if (axisInputs.wght) axisInputs.wght.row.classList.toggle("off", styleSel.value !== "custom");
    rowsEl.textContent = "";
    var picks = chosen();
    picks.forEach(function (p) {
      var s = p[0];
      var row = el("div", "tester-row");
      if (styles.length > 1 || axes.length) {
        row.appendChild(el("div", "label", p[1] ? (axisInputs.wght ? "Weight " + axisInputs.wght.input.value : "Custom") : s.name + (s.weight && styles.length > 2 ? " " + s.weight : "")));
      }
      var out = el("p", "out", t);
      applyFace(out, s, p[1]);
      out.style.fontSize = size.value + "px";
      row.appendChild(out);
      rowsEl.appendChild(row);
    });
    sizeVal.textContent = size.value + "px";
    if (waterEl) {
      waterEl.textContent = "";
      var first = picks[0];
      [12, 14, 16, 20, 24, 32, 40, 48, 64, 80].forEach(function (px) {
        var line = el("div", "line");
        line.appendChild(el("span", "px", px + "px"));
        var txt = el("span", "txt", t);
        applyFace(txt, first[0], first[1]);
        txt.style.fontSize = px + "px";
        line.appendChild(txt);
        waterEl.appendChild(line);
      });
    }
  }
  ["input", "change"].forEach(function (ev) {
    text.addEventListener(ev, render);
    styleSel.addEventListener(ev, render);
    size.addEventListener(ev, render);
  });
  render();

  // ---------- copy buttons ----------
  function copy(value, btn, label) {
    function done(ok) {
      btn.textContent = ok ? "Copied" : "Copy failed";
      setTimeout(function () { btn.textContent = label; }, 1500);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(value).then(function () { done(true); }, function () { done(false); });
    } else { done(false); }
  }
  Array.prototype.forEach.call(document.querySelectorAll(".code-wrap"), function (wrap) {
    var btn = el("button", "copy", "Copy");
    btn.type = "button";
    btn.addEventListener("click", function () { copy(wrap.querySelector("pre").textContent, btn, "Copy"); });
    wrap.appendChild(btn);
  });

  // ---------- character browser ----------
  var loaded = false, all = [], current = null;
  var blocksEl = $("glyphBlocks"), search = $("glyphSearch"), countEl = $("glyphCount");
  function hex(u) { var h = u.toString(16).toUpperCase(); while (h.length < 4) h = "0" + h; return h; }
  function face(item) { var ch = String.fromCodePoint(item.u); return item.mark ? "\u25CC" + ch : ch; }
  function show(item) {
    current = item;
    $("inspGlyph").textContent = face(item);
    $("inspName").textContent = item.name || "(no name)";
    $("inspCode").textContent = "U+" + hex(item.u);
    $("inspHtml").textContent = "&#x" + hex(item.u) + ";";
    $("inspBlock").textContent = item.block;
    Array.prototype.forEach.call(blocksEl.querySelectorAll("[aria-pressed]"), function (b) {
      b.setAttribute("aria-pressed", +b.getAttribute("data-u") === item.u ? "true" : "false");
    });
  }
  $("inspCopy").addEventListener("click", function () {
    if (current) copy(String.fromCodePoint(current.u), this, "Copy character");
  });
  var expanded = {};
  function renderGlyphs() {
    var raw = search.value.trim(), q = raw.toLowerCase();
    var qHex = q.replace(/^u\+/, "").replace(/^0x/, "");
    var isHex = /^[0-9a-f]{2,6}$/.test(qHex);
    var groups = [], byBlock = {}, shown = 0, CAP = 600;
    all.forEach(function (it) {
      var match = !q || String.fromCodePoint(it.u) === raw || it.name.toLowerCase().indexOf(q) !== -1 ||
        it.block.toLowerCase().indexOf(q) !== -1 || (isHex && parseInt(qHex, 16) === it.u);
      if (!match) return;
      if (!byBlock[it.block]) { byBlock[it.block] = []; groups.push(it.block); }
      byBlock[it.block].push(it);
      shown++;
    });
    var frag = document.createDocumentFragment();
    groups.forEach(function (name) {
      var sec = el("div", "block");
      var h = el("h3", null, name + " ");
      h.appendChild(el("small", null, String(byBlock[name].length)));
      var grid = el("div", "grid");
      var items = byBlock[name];
      var more = !q && !expanded[name] && items.length > CAP ? items.length - CAP : 0;
      if (more) items = items.slice(0, CAP);
      items.forEach(function (it) {
        var b = el("button", null, face(it));
        b.type = "button";
        b.title = "U+" + hex(it.u) + " " + it.name;
        b.setAttribute("aria-label", it.name || "U+" + hex(it.u));
        b.setAttribute("data-u", it.u);
        b.setAttribute("aria-pressed", current && current.u === it.u ? "true" : "false");
        b.addEventListener("click", function () { show(it); });
        grid.appendChild(b);
      });
      sec.appendChild(h); sec.appendChild(grid);
      if (more) {
        var btn = el("button", "copy show-more", "Show " + more.toLocaleString() + " more");
        btn.type = "button";
        btn.addEventListener("click", function () { expanded[name] = true; renderGlyphs(); });
        sec.appendChild(btn);
      }
      frag.appendChild(sec);
    });
    if (!shown) frag.appendChild(el("p", "muted", "No characters match that search."));
    blocksEl.textContent = "";
    blocksEl.appendChild(frag);
    countEl.textContent = shown.toLocaleString() + " of " + all.length.toLocaleString() + " characters";
  }
  var timer;
  search.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(renderGlyphs, 120); });
  // The page lists its characters as code-point ranges; names come from shared Unicode tables, fetched on first use.
  function hangulName(u) {
    var L = ["G","GG","N","D","DD","R","M","B","BB","S","SS","","J","JJ","C","K","T","P","H"],
        V = ["A","AE","YA","YAE","EO","E","YEO","YE","O","WA","WAE","OE","YO","U","WEO","WE","WI","YU","EU","YI","I"],
        T = ["","G","GG","GS","N","NJ","NH","D","L","LG","LM","LB","LS","LT","LP","LH","M","B","BS","S","SS","NG","J","C","K","T","P","H"];
    var s = u - 0xAC00;
    return "HANGUL SYLLABLE " + L[Math.floor(s / 588)] + V[Math.floor((s % 588) / 28)] + T[s % 28];
  }
  function algoName(u, block) {
    var hex = u.toString(16).toUpperCase();
    if (/^CJK Unified Ideographs/.test(block)) return "CJK UNIFIED IDEOGRAPH-" + hex;
    if (/^CJK Compatibility Ideographs/.test(block)) return "CJK COMPATIBILITY IDEOGRAPH-" + hex;
    if (block === "Hangul Syllables") return hangulName(u);
    if (/^Tangut( Supplement)?$/.test(block)) return "TANGUT IDEOGRAPH-" + hex;
    if (block === "Khitan Small Script") return "KHITAN SMALL SCRIPT CHARACTER-" + hex;
    if (block === "Nushu") return "NUSHU CHARACTER-" + hex;
    return "";
  }
  function getJSON(url) { return fetch(url).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }); }
  function loadGlyphs() {
    if (loaded) return;
    loaded = true;
    var cps = [];
    (config.chars || "").split(",").forEach(function (r) {
      if (!r) return;
      var p = r.split("-"), a = parseInt(p[0], 16), b = p[1] ? parseInt(p[1], 16) : a;
      for (var u = a; u <= b; u++) cps.push(u);
    });
    var pagesNeeded = {};
    cps.forEach(function (u) { pagesNeeded[u >> 12] = true; });
    var over = config.charNames || {};
    Promise.all([getJSON("assets/uni/blocks.json")].concat(Object.keys(pagesNeeded).map(function (k) {
      return getJSON("assets/uni/n" + (+k).toString(16) + ".json").then(function (d) { d.k = +k; return d; }, function () { return { k: +k, n: {}, m: [] }; });
    }))).then(function (res) {
      var blocks = res[0], names = {}, marks = {};
      res.slice(1).forEach(function (d) { for (var h in d.n) names[parseInt(h, 16)] = d.n[h]; d.m.forEach(function (u) { marks[u] = true; }); });
      var bi = 0;
      cps.forEach(function (u) {
        while (bi < blocks.length && blocks[bi][1] < u) bi++;
        var block = blocks[bi] && blocks[bi][0] <= u ? blocks[bi][2] : "No Block";
        var o = over[u.toString(16)];
        if (o) block = o[1];
        all.push({ u: u, name: o ? o[0] : (names[u] || algoName(u, block)), block: block, mark: !!marks[u] });
      });
      Array.prototype.forEach.call(document.querySelectorAll("[data-char-count]"), function (n) {
        n.textContent = all.length.toLocaleString();
      });
      renderGlyphs();
    }).catch(function () {
      loaded = false;
      blocksEl.textContent = "";
      blocksEl.appendChild(el("p", "muted", "The character list couldn\u2019t be loaded. Try reloading the page."));
    });
  }

  fromHash();
})();
