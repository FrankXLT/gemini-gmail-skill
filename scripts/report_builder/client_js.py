# SPDX-License-Identifier: MIT
"""Zero-dependency ES5-safe interactive client JS for Quiet UI v3.5.1 reports.

Provides single-source JSON hydration, tab/horizon switching, dynamic SVG
time-domain re-rendering, unified legend pill filtering, Sankey upstream/
downstream path tracing, Chord intersection highlighting, sandbox-safe copy,
and Steering Queue reply building with zero innerHTML usage.
"""

from __future__ import annotations

REPORT_JS: str = r"""(function () {
  'use strict';

  var SVG_NS = 'http://www.w3.org/2000/svg';
  var TABS = ['ALL', 'Promotions', 'Updates', 'Social', 'Forums', 'Primary'];
  var TAB_Q = { ALL: '', Promotions: 'category:promotions', Updates: 'category:updates', Social: 'category:social', Forums: 'category:forums', Primary: 'category:primary' };
  var HINTS = {
    td: 'Click any legend pill, bar slice, or week label to inspect volume and Gmail query.',
    flow: 'Click any node or ribbon to trace upstream and downstream routing paths.',
    chord: 'Click any arc or ribbon to inspect cross-axis intersections.',
    reply: 'Select Approve, Move, or Hold above to build a copy-ready Gemini reply.'
  };

  var docEl = document.documentElement;
  if (docEl && docEl.classList) { docEl.classList.remove('no-js'); docEl.classList.add('js'); }
  var dataEl = document.getElementById('nexus-report-data');
  if (!dataEl) return;
  var DATA;
  try { DATA = JSON.parse(dataEl.textContent || '{}'); } catch (err) { return; }

  var META = DATA.report_meta || {}, KPI = DATA.kpi_posture || {}, HORIZONS = DATA.horizons || [];
  var WEEKS_ALL = DATA.weeks || [], TABS_DATA = DATA.tabs || [], QUEUE = DATA.steering_queue || [];
  var DOMAINS = DATA.domain_series || [], QUEUE_BY_RANK = {}, tipTimers = {}, tipLastMsg = {};
  for (var qi = 0; qi < QUEUE.length; qi++) QUEUE_BY_RANK[String(QUEUE[qi].rank)] = QUEUE[qi];

  function byId(id) { return document.getElementById(id); }
  function qsa(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function attr(el, k) { return el.getAttribute(k); }
  function clearEl(el) { while (el && el.firstChild) el.removeChild(el.firstChild); }
  function setText(id, val) { var el = byId(id); if (el) el.textContent = val; }
  function hasCls(el, c) { return !!(el && el.classList && el.classList.contains(c)); }
  function addCls(el, c) { if (el && el.classList) el.classList.add(c); }
  function remCls(el, c) { if (el && el.classList) el.classList.remove(c); }
  function setHl(el, on) { remCls(el, on ? 'is-dim' : 'is-hl'); addCls(el, on ? 'is-hl' : 'is-dim'); }
  function onClick(id, fn) { var el = byId(id); if (el) el.addEventListener('click', fn); }
  function slug(s) { return String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '') || 'item'; }
  function fit(s, n) { var t = String(s || ''); return t.length <= n ? t : t.slice(0, n - 1).replace(/\s+$/, '') + '\u2026'; }
  function fmtNum(n) { var v = Number(n); return isFinite(v) ? String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g, ',') : String(n == null ? 0 : n); }
  function fmtPct(n) { if (n == null) return '0.0%'; var v = Number(n); return isFinite(v) ? v.toFixed(1) + '%' : String(n); }
  function gmailUrl(q) { return 'https://mail.google.com/mail/u/0/#search/' + encodeURIComponent(q || ''); }
  function tabLbl(t) { return t === 'ALL' ? 'All tabs' : t; }
  function joinQ(parts) {
    var out = [];
    for (var i = 0; i < parts.length; i++) { var p = parts[i] ? String(parts[i]).trim() : ''; if (p) out.push(p); }
    return out.join(' ');
  }
  function mkSvg(tag, attrs, text) {
    var n = document.createElementNS(SVG_NS, tag);
    if (attrs) for (var k in attrs) if (Object.prototype.hasOwnProperty.call(attrs, k) && attrs[k] != null) n.setAttribute(k, String(attrs[k]));
    if (text != null) n.textContent = String(text);
    return n;
  }
  function closestMatch(node, sel) {
    for (var cur = node; cur && cur.nodeType === 1; cur = cur.parentNode) {
      var fn = cur.matches || cur.msMatchesSelector || cur.webkitMatchesSelector;
      if (fn && fn.call(cur, sel)) return cur;
    }
    return null;
  }
  function niceMax(raw) {
    if (raw <= 0) return 4;
    var exp = Math.pow(10, Math.floor(Math.log(raw) / Math.LN10 + 1e-12)), m = [1, 2, 2.5, 4, 5, 6, 8, 10];
    for (var i = 0; i < m.length; i++) { var c = Math.ceil(m[i] * exp); if (c >= raw && c >= 2) return c % 2 === 0 ? c : c + 1; }
    var top = Math.ceil(raw);
    return top % 2 === 0 ? top : top + 1;
  }
  function canonTab(raw) {
    var s = String(raw || '').toLowerCase().replace(/^nx-tab-/, '');
    if (s === 'all' || s === '') return 'ALL';
    for (var i = 1; i < TABS.length; i++) if (TABS[i].toLowerCase() === s) return TABS[i];
    return 'ALL';
  }
  function readCheckedTab() {
    var r = document.querySelector('input[name="nx-tab"]:checked');
    return r ? canonTab(attr(r, 'data-tab') || r.value || r.id) : 'ALL';
  }

  var state = {
    tab: readCheckedTab(), horizonId: META.default_horizon || (HORIZONS[0] ? HORIZONS[0].id : '12w'),
    legendByAxis: { 1: null, 2: null, 3: null }, lastLegendAxis: null,
    segSel: null, weekSel: null, skSel: null, chSel: null, decisions: {}
  };

  function getHorizon(id) {
    for (var i = 0; i < HORIZONS.length; i++) if (HORIZONS[i].id === id) return HORIZONS[i];
    return HORIZONS[0] || { id: id || '12w', label: id || '12w', week_start: 0, range: '', gmail_query: '-in:sent -in:chat' };
  }
  function getSlicedWeeks() { var ws = Number(getHorizon(state.horizonId).week_start || 0); return WEEKS_ALL.slice(Math.max(0, isFinite(ws) ? ws : 0)); }
  function baseQuery() { return joinQ([TAB_Q[state.tab] || '', getHorizon(state.horizonId).gmail_query || '-in:sent -in:chat']); }
  function legendQuery() {
    var terms = [], tq = TAB_Q[state.tab] || '';
    for (var a = 1; a <= 3; a++) { var qt = state.legendByAxis[a] && state.legendByAxis[a].qterm; if (qt && terms.indexOf(qt) === -1) terms.push(qt); }
    if (tq && terms.indexOf(tq) === -1) terms.push(tq);
    terms.push(getHorizon(state.horizonId).gmail_query || '-in:sent -in:chat');
    return joinQ(terms);
  }
  function hasActiveFilter() {
    return !!(state.segSel || state.weekSel || state.skSel || state.chSel || state.legendByAxis[1] || state.legendByAxis[2] || state.legendByAxis[3]);
  }
  function setQueryBar(q) {
    var fq = (q && String(q).trim()) ? String(q).trim() : baseQuery();
    var c = byId('nx-query-code') || byId('nx-query-text'); if (c) c.textContent = fq;
    var o = byId('nx-open-gmail-link') || byId('nx-open-gmail-btn') || byId('nx-open-gmail') || document.querySelector('.nx-open-gmail');
    if (o) o.setAttribute('href', gmailUrl(fq));
    var rst = byId('nx-reset-query-btn'); if (rst) rst.hidden = !hasActiveFilter();
  }
  function setStrip(prefix, text, q) {
    setText(prefix + '-text', text);
    var act = byId(prefix + '-actions'), link = byId(prefix + '-gmail');
    if (act) act.hidden = !q;
    if (link && q) link.setAttribute('href', gmailUrl(q));
  }
  function setKpiVal(id, val) { var el = byId(id); if (el) (el.querySelector('.nx-kpi-val') || el).textContent = val; }
  function setCounter(id, label, count) {
    var n = byId(id + '-n'); if (n) { n.textContent = fmtNum(count); return; }
    var el = byId(id); if (!el) return;
    var inner = el.querySelector('.nx-cnt-num');
    if (inner) inner.textContent = fmtNum(count); else el.textContent = label + ': ' + fmtNum(count);
  }

  function hydrateHeaderAndKpis() {
    var hz = getHorizon(state.horizonId), lastW = WEEKS_ALL.length ? WEEKS_ALL[WEEKS_ALL.length - 1] : {};
    var vol7d = KPI.volume_7d != null ? KPI.volume_7d : (lastW.total || 0);
    var gray = KPI.gray_zone_count != null ? KPI.gray_zone_count : (META.gray_zone_count || 0);
    setText('nx-range-label', hz.range || ''); setText('nx-hdr-total', fmtNum(vol7d) + ' threads (7d)');
    setText('nx-hdr-gray', fmtNum(gray) + ' gray-zone'); setText('nx-hdr-queue', fmtNum(QUEUE.length) + ' steering items');
    setKpiVal('nx-kpi-vol', fmtNum(vol7d));
    setKpiVal('nx-kpi-hit', fmtPct(KPI.filter_hit_rate_active_pct) + ' \u2192 ' + fmtPct(KPI.filter_hit_rate_projected_pct));
    setKpiVal('nx-kpi-gray', fmtNum(gray)); setKpiVal('nx-kpi-prot', fmtNum(KPI.protected_signals_count || 0));
    setKpiVal('nx-kpi-split', fmtNum(KPI.split_tab_review_count || 0) + ' review \u00B7 ' + fmtNum(KPI.split_tab_cleaned_count || 0) + ' cleaned');
    setKpiVal('nx-kpi-unread', fmtNum(KPI.unread_backlog_14d || 0));
    var totals = { ALL: 0 }, i;
    for (i = 0; i < TABS_DATA.length; i++) { totals[TABS_DATA[i].tab] = Number(TABS_DATA[i].total_7d || 0); totals.ALL += totals[TABS_DATA[i].tab]; }
    if (!TABS_DATA.length) totals.ALL = Number(vol7d || 0);
    for (i = 0; i < TABS.length; i++) {
      var tn = TABS[i], cEl = document.querySelector('label[for="nx-tab-' + tn.toLowerCase() + '"] .nx-tab-count');
      if (cEl && totals[tn] != null) {
        var cur = cEl.textContent || '', ns = fmtNum(totals[tn]);
        cEl.textContent = (cur.charAt(0) === '(' && cur.charAt(cur.length - 1) === ')') ? '(' + ns + ')' : ns;
      }
    }
  }

  function announceTip(tipEl, msg) {
    if (!tipEl) return;
    var key = tipEl.id || 'default';
    if (tipTimers[key]) clearTimeout(tipTimers[key]);
    var out = (tipLastMsg[key] === msg) ? msg + '\u00A0' : msg;
    tipLastMsg[key] = out; tipEl.textContent = out; addCls(tipEl, 'is-visible');
    tipTimers[key] = setTimeout(function () { remCls(tipEl, 'is-visible'); }, 2000);
  }
  function fallbackCopy(text) {
    var prev = document.activeElement, ta = document.createElement('textarea');
    ta.setAttribute('readonly', 'readonly'); ta.value = text;
    ta.style.cssText = 'position:fixed;top:-9999px;left:-9999px;opacity:0;';
    document.body.appendChild(ta); ta.select();
    if (ta.setSelectionRange) ta.setSelectionRange(0, text.length);
    var ok = false; try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    if (prev && typeof prev.focus === 'function') { try { prev.focus({ preventScroll: true }); } catch (e2) { try { prev.focus(); } catch (e3) {} } }
    return ok;
  }
  function copyText(text, tipEl) {
    if (!text) return;
    if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
      try {
        navigator.clipboard.writeText(text).then(function () { announceTip(tipEl, 'Copied'); }, function () { announceTip(tipEl, fallbackCopy(text) ? 'Copied' : 'Copy failed'); });
        return;
      } catch (e) {}
    }
    announceTip(tipEl, fallbackCopy(text) ? 'Copied' : 'Copy failed');
  }

  function getTimeSvg(axis) {
    var el = byId('nx-td-svg-' + axis);
    if (el && el.tagName && el.tagName.toLowerCase() === 'svg') return el;
    return (el && el.querySelector('svg')) || document.querySelector('svg.nx-td-svg[data-axis="' + axis + '"]');
  }
  function getAxisSeries(axis, tab, weeks) {
    var isAll = tab === 'ALL', out = [], i, j, it, vals;
    if (axis === 1 && DATA.axis1_series && DATA.axis1_series.length) {
      for (i = 0; i < DATA.axis1_series.length; i++) {
        it = DATA.axis1_series[i];
        var isUnc = it.name === 'Open Uncategorized' || it.qterm === 'has:nouserlabels';
        if (!isAll && !isUnc && it.name !== tab) continue;
        vals = [];
        for (j = 0; j < weeks.length; j++) vals.push(Number(isUnc ? (isAll ? (weeks[j].uncat_total || 0) : ((weeks[j].uncat_by_tab || {})[tab] || 0)) : ((weeks[j].cat_by_tab || {})[it.name] || 0)));
        out.push({ sid: slug(it.name), name: it.name, qterm: it.qterm || '', color: it.color || '#334155', stroke: it.stroke || '#1e293b', values: vals });
      }
      return out;
    }
    if (axis === 1) {
      var meta = {}, cv = [], uv = [];
      for (i = 0; i < TABS_DATA.length; i++) if (TABS_DATA[i].tab === tab) meta = TABS_DATA[i];
      for (j = 0; j < weeks.length; j++) { cv.push(Number(isAll ? (weeks[j].cat_total || 0) : ((weeks[j].cat_by_tab || {})[tab] || 0))); uv.push(Number(isAll ? (weeks[j].uncat_total || 0) : ((weeks[j].uncat_by_tab || {})[tab] || 0))); }
      return [
        { sid: 'cat', name: 'Categorized', qterm: '-has:nouserlabels', color: isAll ? '#334155' : (meta.color || '#334155'), stroke: isAll ? '#1e293b' : (meta.stroke || '#1e293b'), values: cv },
        { sid: 'uncat', name: 'Uncategorized', qterm: 'has:nouserlabels', color: isAll ? '#d97706' : (meta.uncat_color || '#d97706'), stroke: isAll ? '#b45309' : (meta.uncat_stroke || '#b45309'), values: uv }
      ];
    }
    var list = axis === 2 ? (DATA.domain_series || []) : (DATA.signal_series || []), field = axis === 2 ? 'domains_by_tab' : 'signals_by_tab';
    for (i = 0; i < list.length; i++) {
      it = list[i]; vals = [];
      for (j = 0; j < weeks.length; j++) {
        var b = (weeks[j][field] || {})[it.name] || {}, sum = 0;
        if (isAll) for (var tk in b) if (Object.prototype.hasOwnProperty.call(b, tk)) sum += Number(b[tk] || 0);
        vals.push(isAll ? sum : Number(b[tab] || 0));
      }
      out.push({ sid: slug(it.name), name: it.name, qterm: it.qterm || '', color: it.color || '#64748b', stroke: it.stroke || '#475569', values: vals });
    }
    return out;
  }

  function buildTimePane(axis, tab, weeks, seriesList) {
    var padL = 42, plotW = 862, padT = 12, plotH = 104, yBase = 116, i, j;
    var g = mkSvg('g', { 'data-tab-pane': tab, 'class': tab === state.tab ? 'is-active' : '' });
    if (!weeks.length) { g.appendChild(mkSvg('text', { x: 460, y: 74, 'text-anchor': 'middle', 'font-size': 11, fill: '#6b7280' }, 'No weekly data')); return g; }
    var totals = [], maxTot = 0;
    for (i = 0; i < weeks.length; i++) {
      var tot = 0; for (j = 0; j < seriesList.length; j++) tot += seriesList[j].values[i];
      totals.push(tot); if (tot > maxTot) maxTot = tot;
    }
    var ymax = niceMax(maxTot), grid = [[0, 0, '#cbd5e1'], [0.5, Math.floor(ymax / 2), '#eef2f7'], [1, ymax, '#eef2f7']];
    for (i = 0; i < grid.length; i++) {
      var gy = yBase - grid[i][0] * plotH;
      g.appendChild(mkSvg('line', { x1: padL.toFixed(1), y1: gy.toFixed(1), x2: (padL + plotW).toFixed(1), y2: gy.toFixed(1), stroke: grid[i][2], 'stroke-width': 1 }));
      g.appendChild(mkSvg('text', { x: (padL - 6).toFixed(1), y: (gy + 3.5).toFixed(1), 'text-anchor': 'end', 'font-size': 9.5, fill: '#64748b' }, grid[i][1]));
    }
    var slotW = plotW / weeks.length, barW = Math.min(56, Math.max(18, slotW * 0.62)), tabQ = TAB_Q[tab] || '';
    for (i = 0; i < weeks.length; i++) {
      var w = weeks[i], bx = padL + i * slotW + (slotW - barW) / 2, wLbl = String(w.label || w.key || ('W' + (i + 1)));
      var dateQ = joinQ([w.after ? 'after:' + w.after : '', w.before ? 'before:' + w.before : '']), yCur = yBase;
      for (j = 0; j < seriesList.length; j++) {
        var s = seriesList[j], val = s.values[i]; if (val <= 0) continue;
        var segY = Math.max(padT, yCur - (val / ymax) * plotH), segQ = joinQ([s.qterm, tabQ, '-in:sent -in:chat', dateQ]);
        var isUnc = s.qterm === 'has:nouserlabels' || s.name === 'Open Uncategorized' || s.name === 'Uncategorized';
        var note = (axis === 1 && w.has_full_census === false) ? (isUnc ? ' (uncategorized backlog)' : ' (normalized baseline)') : '';
        var tip = wLbl + ' \u00B7 ' + s.name + ': ' + val + note;
        var rect = mkSvg('rect', {
          'class': 'nx-td-seg', x: bx.toFixed(1), y: segY.toFixed(1), width: barW.toFixed(1), height: Math.max(0.8, yCur - segY).toFixed(1),
          rx: 1, fill: s.color, stroke: s.stroke, 'stroke-width': 0.4, 'data-sid': s.sid, 'data-axis': axis,
          'data-series': s.name, 'data-week': i, 'data-val': val, 'data-label': tip, 'data-query': segQ, 'data-url': gmailUrl(segQ)
        });
        rect.appendChild(mkSvg('title', null, tip)); g.appendChild(rect); yCur = segY;
      }
      var xt = mkSvg('text', { 'class': 'nx-td-xdate', x: (bx + barW / 2).toFixed(1), y: 132, 'text-anchor': 'middle', 'font-size': 9, fill: '#475569', 'data-axis': axis, 'data-week': i, 'data-label': wLbl, 'data-query': joinQ(['-in:sent -in:chat', tabQ, dateQ]) }, fit(wLbl, 14));
      xt.insertBefore(mkSvg('title', null, wLbl + ' (' + totals[i] + ' threads)'), xt.firstChild);
      g.appendChild(xt);
    }
    return g;
  }

  function renderTimeCharts() {
    var weeks = getSlicedWeeks();
    for (var axis = 1; axis <= 3; axis++) {
      var svg = getTimeSvg(axis); if (!svg) continue;
      svg.setAttribute('data-horizon', state.horizonId); clearEl(svg);
      for (var t = 0; t < TABS.length; t++) svg.appendChild(buildTimePane(axis, TABS[t], weeks, getAxisSeries(axis, TABS[t], weeks)));
    }
    syncTimeHighlights();
  }
  function sumPaneSegs(axis, sel) {
    var svg = getTimeSvg(axis), pane = svg ? svg.querySelector('[data-tab-pane].is-active') : null;
    var segs = pane ? qsa(sel, pane) : [], tot = 0;
    for (var i = 0; i < segs.length; i++) tot += Number(attr(segs[i], 'data-val') || 0);
    return tot;
  }
  function syncTimeHighlights() {
    var pills = qsa('.nx-leg-pill'), i;
    for (i = 0; i < pills.length; i++) {
      var p = pills[i], ax = Number(attr(p, 'data-axis') || 0), sid = attr(p, 'data-sid') || slug(attr(p, 'data-series'));
      p.setAttribute('aria-pressed', (state.legendByAxis[ax] && state.legendByAxis[ax].sid === sid) ? 'true' : 'false');
    }
    for (var axis = 1; axis <= 3; axis++) {
      var svg = getTimeSvg(axis), pane = svg ? svg.querySelector('[data-tab-pane].is-active') : null; if (!pane) continue;
      var leg = state.legendByAxis[axis], segs = qsa('.nx-td-seg', pane);
      var segM = state.segSel && state.segSel.axis === axis ? state.segSel : null;
      var wkM = state.weekSel && state.weekSel.axis === axis ? state.weekSel : null;
      for (i = 0; i < segs.length; i++) {
        var el = segs[i]; remCls(el, 'is-dim'); remCls(el, 'is-active');
        if (segM) addCls(el, (attr(el, 'data-sid') === segM.sid && Number(attr(el, 'data-week')) === segM.week) ? 'is-active' : 'is-dim');
        else if (wkM) addCls(el, Number(attr(el, 'data-week')) === wkM.week ? 'is-active' : 'is-dim');
        else if (leg) addCls(el, attr(el, 'data-sid') === leg.sid ? 'is-active' : 'is-dim');
      }
    }
    if (state.segSel) { setStrip('nx-td-strip', state.segSel.label + ' (' + tabLbl(state.tab) + ')', state.segSel.query); return; }
    if (state.weekSel) { setStrip('nx-td-strip', state.weekSel.label + ' \u00B7 ' + fmtNum(sumPaneSegs(state.weekSel.axis, '.nx-td-seg[data-week="' + state.weekSel.week + '"]')) + ' threads (' + tabLbl(state.tab) + ')', state.weekSel.query); return; }
    var actAx = (state.lastLegendAxis && state.legendByAxis[state.lastLegendAxis]) ? state.lastLegendAxis : null;
    if (!actAx) for (var a = 1; a <= 3; a++) if (state.legendByAxis[a]) { actAx = a; break; }
    if (actAx) {
      var l = state.legendByAxis[actAx];
      setStrip('nx-td-strip', l.name + ' \u00B7 ' + fmtNum(sumPaneSegs(actAx, '.nx-td-seg[data-sid="' + l.sid + '"]')) + ' threads across ' + getHorizon(state.horizonId).id + ' (' + tabLbl(state.tab) + ')', legendQuery());
      return;
    }
    setStrip('nx-td-strip', HINTS.td, '');
  }

  function clearGraph(wrapId, sel, stripId, hint, resetQ) {
    var els = qsa(sel, byId(wrapId) || document);
    for (var i = 0; i < els.length; i++) { remCls(els[i], 'is-hl'); remCls(els[i], 'is-dim'); }
    setStrip(stripId, hint, ''); if (resetQ) setQueryBar(legendQuery());
  }
  function clearSankey(resetQ) { state.skSel = null; clearGraph('nx-sankey-wrap', '.nx-sk-node, .nx-sk-link', 'nx-flow-strip', HINTS.flow, resetQ); }
  function clearChord(resetQ) { state.chSel = null; clearGraph('nx-chord-wrap', '.nx-ch-arc, .nx-ch-ribbon', 'nx-chord-strip', HINTS.chord, resetQ); }
  function clearTime(resetQ) { state.legendByAxis = { 1: null, 2: null, 3: null }; state.lastLegendAxis = null; state.segSel = null; state.weekSel = null; syncTimeHighlights(); if (resetQ) setQueryBar(baseQuery()); }
  function clearAll(resetQ) { clearTime(false); clearSankey(false); clearChord(false); if (resetQ) setQueryBar(baseQuery()); }

  function traceSankey(pane, startNodes, seedLink, isLink) {
    var links = qsa('.nx-sk-link', pane), nodes = qsa('.nx-sk-node', pane), outAdj = {}, inAdj = {}, hlN = {}, hlL = {}, i;
    for (i = 0; i < links.length; i++) {
      var s = attr(links[i], 'data-src'), t = attr(links[i], 'data-tgt');
      (outAdj[s] = outAdj[s] || []).push(links[i]); (inAdj[t] = inAdj[t] || []).push(links[i]);
    }
    if (seedLink) hlL[attr(seedLink, 'data-lkey')] = true;
    function walk(seeds, adj, nextAttr) {
      var q = seeds.slice(), seen = {}, k, e;
      for (k = 0; k < q.length; k++) { seen[q[k]] = true; hlN[q[k]] = true; }
      while (q.length) {
        var edges = adj[q.shift()] || [];
        for (e = 0; e < edges.length; e++) {
          hlL[attr(edges[e], 'data-lkey')] = true;
          var nxt = attr(edges[e], nextAttr);
          if (nxt && !seen[nxt]) { seen[nxt] = true; hlN[nxt] = true; q.push(nxt); }
        }
      }
    }
    walk(isLink ? [startNodes[0]] : startNodes, inAdj, 'data-src');
    walk(isLink ? [startNodes[1]] : startNodes, outAdj, 'data-tgt');
    for (i = 0; i < nodes.length; i++) setHl(nodes[i], !!hlN[attr(nodes[i], 'data-node-id')]);
    for (i = 0; i < links.length; i++) setHl(links[i], !!hlL[attr(links[i], 'data-lkey')]);
  }
  function handleSankeyClick(e) {
    var wrap = byId('nx-sankey-wrap'), pane = wrap ? wrap.querySelector('[data-tab-pane].is-active') : null; if (!pane) return;
    var nodeEl = closestMatch(e.target, '.nx-sk-node'), lnkEl = closestMatch(e.target, '.nx-sk-link');
    var el = (nodeEl && closestMatch(nodeEl, '[data-tab-pane]') === pane) ? nodeEl : ((lnkEl && closestMatch(lnkEl, '[data-tab-pane]') === pane) ? lnkEl : null);
    if (!el) { if (closestMatch(e.target, 'svg')) clearSankey(true); return; }
    var isNode = el === nodeEl, key = attr(el, isNode ? 'data-node-id' : 'data-lkey'), q = attr(el, 'data-query') || baseQuery();
    var kind = isNode ? 'node' : 'link';
    if (state.skSel && state.skSel.kind === kind && state.skSel.key === key) { clearSankey(true); return; }
    state.skSel = { kind: kind, key: key, query: q };
    traceSankey(pane, isNode ? [key] : [attr(el, 'data-src'), attr(el, 'data-tgt')], isNode ? null : el, !isNode);
    setStrip('nx-flow-strip', (attr(el, 'data-label') || key) + ' \u00B7 ' + fmtNum(attr(el, 'data-val')) + ' threads' + (isNode ? ' (upstream & downstream)' : ''), q);
    setQueryBar(q);
  }
  function handleChordClick(e) {
    var wrap = byId('nx-chord-wrap'), pane = wrap ? wrap.querySelector('[data-tab-pane].is-active') : null; if (!pane) return;
    var arcs = qsa('.nx-ch-arc', pane), ribbons = qsa('.nx-ch-ribbon', pane), i;
    var arcEl = closestMatch(e.target, '.nx-ch-arc'), ribEl = closestMatch(e.target, '.nx-ch-ribbon');
    var el = (arcEl && closestMatch(arcEl, '[data-tab-pane]') === pane) ? arcEl : ((ribEl && closestMatch(ribEl, '[data-tab-pane]') === pane) ? ribEl : null);
    if (!el) { if (closestMatch(e.target, 'svg')) clearChord(true); return; }
    var isArc = el === arcEl, kind = isArc ? 'arc' : 'ribbon', key = attr(el, isArc ? 'data-carc' : 'data-rkey'), q = attr(el, 'data-query') || baseQuery();
    if (state.chSel && state.chSel.kind === kind && state.chSel.key === key) { clearChord(true); return; }
    var hl = {}, conn = 0, rS = isArc ? '' : attr(el, 'data-src'), rT = isArc ? '' : attr(el, 'data-tgt');
    if (isArc) hl[key] = true; else { hl[rS] = true; hl[rT] = true; }
    for (i = 0; i < ribbons.length; i++) {
      var hit = isArc ? (attr(ribbons[i], 'data-src') === key || attr(ribbons[i], 'data-tgt') === key) : (ribbons[i] === el);
      if (isArc && hit) { hl[attr(ribbons[i], 'data-src')] = true; hl[attr(ribbons[i], 'data-tgt')] = true; conn++; }
      setHl(ribbons[i], hit);
    }
    for (i = 0; i < arcs.length; i++) setHl(arcs[i], !!hl[attr(arcs[i], 'data-carc')]);
    state.chSel = { kind: kind, key: key, query: q };
    setStrip('nx-chord-strip', (attr(el, 'data-label') || key) + ' \u00B7 ' + fmtNum(attr(el, 'data-val')) + ' threads' + (isArc ? ' (' + conn + ' links)' : ''), q);
    setQueryBar(q);
  }

  function syncHorizonUI() {
    var btns = qsa('.nx-hz-btn[data-horizon]'), hz = getHorizon(state.horizonId), catSum = 0, i;
    var gray = KPI.gray_zone_count != null ? KPI.gray_zone_count : (META.gray_zone_count || 0);
    for (i = 0; i < btns.length; i++) btns[i].setAttribute('aria-pressed', attr(btns[i], 'data-horizon') === state.horizonId ? 'true' : 'false');
    for (i = 0; i < TABS_DATA.length; i++) catSum += Number(TABS_DATA[i].cat_7d || 0);
    if (!TABS_DATA.length) catSum = Math.max(0, Number(KPI.volume_7d || 0) - Number(gray || 0));
    var hzWin = { '12w': '12-week rolling window', '30d': '30-day rolling window', '7d': '7-day window' };
    setText('nx-range-label', hz.range || '');
    setText('nx-kpi-vol-sub', fmtNum(catSum) + ' labeled \u00B7 ' + fmtNum(gray) + ' open' + (state.horizonId === '7d' ? '' : ' (7d)'));
    setText('nx-td-window-sub', hzWin[state.horizonId] || (hz.label + ' window'));
  }
  function applyTab(tab) {
    state.tab = canonTab(tab);
    var labels = qsa('label[for^="nx-tab-"]'), panes = qsa('[data-tab-pane]'), l1 = state.legendByAxis[1], i;
    for (i = 0; i < labels.length; i++) if (canonTab(attr(labels[i], 'for')) === state.tab) addCls(labels[i], 'is-active'); else remCls(labels[i], 'is-active');
    for (i = 0; i < panes.length; i++) if (attr(panes[i], 'data-tab-pane') === state.tab) addCls(panes[i], 'is-active'); else remCls(panes[i], 'is-active');
    if (state.tab !== 'ALL' && l1 && l1.qterm !== 'has:nouserlabels' && l1.name !== 'Open Uncategorized' && canonTab(l1.name) !== state.tab) { state.legendByAxis[1] = null; if (state.lastLegendAxis === 1) state.lastLegendAxis = null; }
    state.segSel = null; state.weekSel = null; clearSankey(false); clearChord(false);
    renderTimeCharts(); setQueryBar(legendQuery());
  }
  function applyHorizon(hzId) { state.horizonId = hzId; syncHorizonUI(); state.segSel = null; state.weekSel = null; clearSankey(false); clearChord(false); renderTimeCharts(); setQueryBar(legendQuery()); }

  function ensureMoveOptions() {
    var sels = qsa('.nx-move-select[data-rank]');
    for (var i = 0; i < sels.length; i++) {
      if (sels[i].options.length > 0) continue;
      for (var d = 0; d < DOMAINS.length; d++) { var o = document.createElement('option'); o.value = DOMAINS[d].name; o.textContent = DOMAINS[d].name; sels[i].appendChild(o); }
    }
  }
  function updateDecisionUI() {
    var app = 0, mov = 0, hld = 0, total = QUEUE.length || qsa('.nx-steer-item').length, i;
    var btns = qsa('.nx-dec-btn[data-rank][data-action]'), sels = qsa('.nx-move-select[data-rank]');
    for (i = 0; i < btns.length; i++) { var c = state.decisions[attr(btns[i], 'data-rank')]; btns[i].setAttribute('aria-pressed', (c && c.action === attr(btns[i], 'data-action')) ? 'true' : 'false'); }
    for (i = 0; i < sels.length; i++) { var sd = state.decisions[attr(sels[i], 'data-rank')]; sels[i].hidden = !(sd && sd.action === 'move'); }
    var ranks = Object.keys(state.decisions).sort(function (a, b) { return Number(a) - Number(b); }), lines = [];
    for (i = 0; i < ranks.length; i++) {
      var r = ranks[i], dec = state.decisions[r], item = QUEUE_BY_RANK[r] || { domain: 'item-' + r };
      if (!dec || !dec.action) continue;
      if (dec.action === 'approve') {
        app++; var tags = [], sec = item.proposed_secondary || [];
        if (item.proposed_primary) tags.push(item.proposed_primary);
        for (var k = 0; k < sec.length; k++) if (sec[k] && sec[k] !== item.action_type) tags.push(sec[k]);
        lines.push('#' + r + ' APPROVE ' + item.domain + (tags.length ? ' (' + tags.join(' + ') + ')' : ''));
      } else if (dec.action === 'hold') { hld++; lines.push('#' + r + ' HOLD ' + item.domain); }
      else if (dec.action === 'move') { mov++; lines.push('#' + r + ' MOVE ' + item.domain + ' -> ' + (dec.target || (DOMAINS[0] ? DOMAINS[0].name : 'Other'))); }
    }
    setCounter('nx-cnt-approved', 'Approved', app); setCounter('nx-cnt-move', 'Move', mov);
    setCounter('nx-cnt-hold', 'Hold', hld); setCounter('nx-cnt-pending', 'Pending', Math.max(0, total - app - mov - hld));
    var lastW = WEEKS_ALL.length ? WEEKS_ALL[WEEKS_ALL.length - 1] : {};
    var period = lastW.label || String(getHorizon('7d').range || '').replace(/,\s*\d{4}$/, '') || 'Current week';
    setText('nx-reply-text', lines.length ? 'Steering Decisions (' + period + '): ' + lines.join('; ') : HINTS.reply);
  }

  function handleGlobalClick(e) {
    var hz = closestMatch(e.target, '.nx-hz-btn[data-horizon]');
    if (hz) { applyHorizon(attr(hz, 'data-horizon')); return; }
    var leg = closestMatch(e.target, '.nx-leg-pill[data-axis]');
    if (leg) {
      var ax = Number(attr(leg, 'data-axis')), name = attr(leg, 'data-series') || (leg.textContent || '').trim(), sid = attr(leg, 'data-sid') || slug(name), qt = attr(leg, 'data-qterm') || '';
      state.segSel = null; state.weekSel = null;
      if (ax === 1 && state.tab !== 'ALL' && name !== 'Open Uncategorized' && qt !== 'has:nouserlabels') {
        var tTab = canonTab(name);
        if (tTab !== 'ALL' && tTab !== state.tab) {
          var rad = byId('nx-tab-' + tTab.toLowerCase()); if (rad) rad.checked = true;
          state.legendByAxis[1] = { sid: sid, name: name, qterm: qt }; state.lastLegendAxis = 1; applyTab(tTab); return;
        }
      }
      if (state.legendByAxis[ax] && state.legendByAxis[ax].sid === sid) { state.legendByAxis[ax] = null; if (state.lastLegendAxis === ax) state.lastLegendAxis = null; }
      else { state.legendByAxis[ax] = { sid: sid, name: name, qterm: qt }; state.lastLegendAxis = ax; }
      syncTimeHighlights(); setQueryBar(legendQuery()); return;
    }
    var seg = closestMatch(e.target, '.nx-td-seg');
    if (seg) {
      var sAx = Number(attr(seg, 'data-axis')), sWk = Number(attr(seg, 'data-week')), sId = attr(seg, 'data-sid');
      var sameS = state.segSel && state.segSel.axis === sAx && state.segSel.week === sWk && state.segSel.sid === sId;
      var sq = sameS ? legendQuery() : (attr(seg, 'data-query') || baseQuery());
      state.weekSel = null; state.segSel = sameS ? null : { axis: sAx, week: sWk, sid: sId, label: attr(seg, 'data-label') || sId, query: sq };
      syncTimeHighlights(); setQueryBar(sq); return;
    }
    var xd = closestMatch(e.target, '.nx-td-xdate');
    if (xd) {
      var wAx = Number(attr(xd, 'data-axis')), wIdx = Number(attr(xd, 'data-week'));
      var sameW = state.weekSel && state.weekSel.axis === wAx && state.weekSel.week === wIdx;
      var wq = sameW ? legendQuery() : (attr(xd, 'data-query') || baseQuery());
      state.segSel = null; state.weekSel = sameW ? null : { axis: wAx, week: wIdx, label: attr(xd, 'data-label') || ('Week ' + (wIdx + 1)), query: wq };
      syncTimeHighlights(); setQueryBar(wq); return;
    }
    var dec = closestMatch(e.target, '.nx-dec-btn[data-rank][data-action]');
    if (dec) {
      var dr = attr(dec, 'data-rank'), da = attr(dec, 'data-action');
      if (state.decisions[dr] && state.decisions[dr].action === da) delete state.decisions[dr];
      else {
        var selEl = null, mSels = qsa('.nx-move-select[data-rank]');
        for (var mi = 0; mi < mSels.length; mi++) if (attr(mSels[mi], 'data-rank') === dr) { selEl = mSels[mi]; break; }
        var defTgt = selEl && selEl.value ? selEl.value : (DOMAINS[0] ? DOMAINS[0].name : '');
        state.decisions[dr] = { action: da, target: (state.decisions[dr] && state.decisions[dr].target) || defTgt };
      }
      updateDecisionUI();
    }
  }

  function wireEvents() {
    document.addEventListener('change', function (e) {
      var t = e.target;
      if (t && t.name === 'nx-tab') { applyTab(attr(t, 'data-tab') || t.value || t.id); return; }
      if (t && hasCls(t, 'nx-move-select')) { var mr = attr(t, 'data-rank'); if (state.decisions[mr]) state.decisions[mr].target = t.value; updateDecisionUI(); }
    });
    document.addEventListener('click', handleGlobalClick);
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' || e.keyCode === 27) clearAll(true); });
    onClick('nx-sankey-wrap', handleSankeyClick); onClick('nx-chord-wrap', handleChordClick);
    onClick('nx-copy-query-btn', function () { var c = byId('nx-query-code') || byId('nx-query-text'); copyText(c ? (c.textContent || '').trim() : baseQuery(), byId('nx-copy-query-status')); });
    onClick('nx-copy-reply-btn', function () { var tip = byId('nx-copy-reply-status'), r = byId('nx-reply-text'); if (Object.keys(state.decisions).length === 0) { announceTip(tip, 'Pick an action first'); return; } copyText(r ? (r.textContent || '').trim() : '', tip); });
    onClick('nx-reset-query-btn', function () { clearAll(true); });
    onClick('nx-clear-decisions-btn', function () { state.decisions = {}; var s = qsa('.nx-move-select[data-rank]'); for (var i = 0; i < s.length; i++) { s[i].selectedIndex = 0; s[i].hidden = true; } updateDecisionUI(); });
    onClick('nx-td-strip-clear', function () { clearTime(true); });
    onClick('nx-flow-strip-clear', function () { clearSankey(true); });
    onClick('nx-chord-strip-clear', function () { clearChord(true); });
  }

  hydrateHeaderAndKpis(); ensureMoveOptions(); updateDecisionUI(); syncHorizonUI(); wireEvents(); applyTab(state.tab);
})();
"""
