/* gz-analytics.js — lightweight behavioral tracking, no deps, <5KB
   R450 2026-08-22 23:30 CST: cron + watchdog fix (sort -u removed). EP -> vegetable-newspaper-allergy-iii.trycloudflare.com
  2026-07-15 fix (kanban t_401d13d9): tools BI ingestion dead since 2026-07-12
                  because EP was still pointing at trycloudflare.com tunnel despite
                  2026-07-05 comment saying "PERMANENT BI endpoint at bi.gamezipper.com".
                  Bug introduced when t_113fdea6 (2026-07-15 20:18) rotated the dead
                  gale-algorithms-conf-total tunnel to sail-surrounding-icon-bathrooms
                  — but that tunnel ALSO died within hours. tools.gamezipper.com has
                  0 events since 2026-07-12. Switching EP to bi.gamezipper.com/api/collect
                  (HTTP 204 confirmed 2026-07-15 22:13 CST). Permanent fix; no more tunnel.
  2026-07-05 fix: PERMANENT BI endpoint at bi.gamezipper.com (behind Cloudflare,
                  resolves to 172.67.195.76 / 104.21.92.154, cf-cache-status:
                  DYNAMIC, allow: POST). Replaces the rotating trycloudflare.com
                  tunnel URL that the watchdog swapped every few hours — CDN cache
                  couldn't keep up, so browsers kept loading stale gz-analytics.js
                  with a dead tunnel EP, dropping ALL BI events. Permanent URL
                  is stable indefinitely; CDN cache will settle.
  Previous 7d history (rotating trycloudflare.com tunnels):
   - garden-cricket-aged-depends (2026-06-16 20:45 CST)
   - cursor-encourages / nearest-region-beside-locks (2026-06-09)
   - accepted-thumbnails (2026-06-09)
   - emma-somehow-fan-them (c0bc06e57, 2026-07-04 12:28 — DEAD 530)
   - cornwall-bigger-charges-sought (f53cb3408, 2026-07-05 01:15 — live 405 on GET)
  Events flow: gz-analytics → bi.gamezipper.com (Cloudflare) → BI server (10.10.29.67:8090)
  localStorage archive kept as fallback (gz_aa). */
(function() {
  var SITE = location.hostname;   // use real hostname so tools.gamezipper.com works too
  // PERMANENT BI endpoint = sail-surrounding trycloudflare tunnel (active since 2026-07-15 07:16 CST).
  // Verified alive 2026-07-15 22:56 CST (kanban t_de988703 round 2):
  //   GET /api/health → HTTP 200, POST /api/collect → HTTP 200, event lands in DB ✓
  // 2026-07-15 22:55 FINDING: bi.gamezipper.com (Cloudflare Pages) is a STUB.
  //   It returns HTTP 204 to POST /api/collect but does NOT persist anything
  //   (openapi.json shows DIFFERENT endpoints — GameZipper BI with /puzzle/* routes,
  //   NOT the local FastAPI on 10.10.29.67:8090 with /api/gsc/* routes).
  //   Comment in earlier versions claiming "bi.gamezipper.com is permanent BI endpoint"
  //   is FALSE — that endpoint silently drops events.
  // The systemd cloudflared-bi.service (RestartSec=5, --retries -1) auto-restarts
  //   on failure. New trycloudflare URL printed to journal after restart. Update this
  //   var EP after each restart by running:
  //     journalctl -u cloudflared-bi -n 30 --no-pager | grep trycloudflare.com
  // 2026-12-12 seo-daily: superior-tears quick tunnel (started Dec01) edge-died
  //   ~12-07 during the osaka proxy outage; tools.gamezipper.com ingest = 0
  //   events/day since 12-08 while gz site kept flowing via its own chain.
  //   "204-stub" warning below is STALE: 2026-12-12 00:04Z probe POST
  //   /api/collect to bi.gamezipper.com returned HTTP 200 + event persisted
  //   in analytics.db (row id 1645273, vid=cors-test-20261212). CapRover
  //   captain.conf /api/ proxy -> live quick tunnel -> :8090 is healthy.
  //   Switching to the stable domain to stop future rotation-dependent blackouts.
  var EP = 'https://bi.gamezipper.com/api/collect';
  // 2026-10-23: expose the watchdog-rotated endpoint so adsterra-manager.js and
  // shared/common.js resolve it lazily. Parity with gamezipper.com/gz-analytics.js.
  // Without this, tools hardcoded a dead trycloudflare host and every fallback
  // channel beaconed into NXDOMAIN.
  try { window.__GZ_COLLECT_EP = EP; } catch (e) {}
  var BK = 'gz_ab';   // batch buffer (cleared on flush)
  var AR = 'gz_aa';   // long-term archive (capped at 500 events)
  var T = 30000;
  var P = location.pathname;
  var N = navigator;

  // Visitor/session/device metadata — generated once per page load, attached to every event
  // (BI Server /api/collect reads these as top-level fields for UV/session/device split)
  var VID_KEY = 'gz_vid';
  var SID_KEY = 'gz_sid';
  function uuidV4() {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
      var r = Math.random() * 16 | 0, v = c === 'x' ? r : (r & 0x3 | 0x8);
      return v.toString(16);
    });
  }
  var VID = '';
  try { VID = localStorage.getItem(VID_KEY) || ''; } catch(e) {}
  if (!VID) { VID = uuidV4(); try { localStorage.setItem(VID_KEY, VID); } catch(e) {} }
  var SID = '';
  try { SID = sessionStorage.getItem(SID_KEY) || ''; } catch(e) {}
  if (!SID) { SID = Math.random().toString(36).slice(2, 12); try { sessionStorage.setItem(SID_KEY, SID); } catch(e) {} }
  var UA = (N && N.userAgent) || '';
  // R1219 (2026-11-27): crawler UA gate — parity with gamezipper.com R1215. FB
  // meta-webindexer/meta-externalagent execute page JS and their UA lacks 'bot',
  // so BI queries' NOT LIKE '%bot%' misses them. tools-side measured 418 events/24h
  // (2026-11-27, all site=tools.gamezipper.com). Drop at ps() choke point.
  var _crawlerUA = /(meta-webindexer|meta-externalagent|googleother|bingpreview|yandexbot|bytespider|petalbot|ahrefsbot|semrushbot|dotbot|barkruptbot)/i.test(UA);
  var DEVICE = /Mobi|Android|iPhone|iPad|iPod/i.test(UA) ? 'Mobile'
              : /Tablet|iPad/i.test(UA) ? 'Tablet' : 'Desktop';
  var SCREEN = (window.innerWidth || 0) + 'x' + (window.innerHeight || 0);
  var BROWSER = UA;
  var OS = (N && N.platform) || '';
  var REFERRER = document.referrer || '';

  function gB() {
    try { return JSON.parse(localStorage.getItem(BK) || '[]'); } catch(e) { return []; }
  }
  function sB(b) {
    try { localStorage.setItem(BK, JSON.stringify(b)); } catch(e) {}
  }
  function archive(p) {
    // Long-term archive: keep last 500 events across all sessions
    try {
      var a = JSON.parse(localStorage.getItem(AR) || '[]');
      a = a.concat(p);
      if (a.length > 500) a = a.slice(a.length - 500);
      localStorage.setItem(AR, JSON.stringify(a));
    } catch(e) {}
  }
  // Strip undefined values so JSON.stringify on the batch doesn't bloat with nulls
  function base() {
    return {
      site: SITE, path: P,
      vid: VID, sid: SID,
      device: DEVICE, screen: SCREEN, browser: BROWSER, os: OS, referrer: REFERRER
    };
  }
  function ps(n, d) {
    if (_crawlerUA) return;  // R1219 crawler drop (HeadlessChrome kept: synthetic monitors use it)
    var b = gB();
    var ev = base();
    ev.e = n; ev.d = d || {}; ev.t = Date.now();
    b.push(ev);
    sB(b);
  }
  function snd(p) {
    // Send to Vercel serverless endpoint; archive locally as backup
    if (!p || !p.length) return;
    archive(p);  // always archive locally as fallback
    var d = JSON.stringify(p);
    // Use fetch with keepalive for reliable delivery on page unload
    fS(d);
  }
  // gz-analytics — network enabled (2026-06-06: /api/collect.js now forwards to BI server at 95.40.105.27:8090)
  var EP_AVAILABLE = true;
  function fS(d) {
    // Send to Vercel serverless endpoint; archive locally as backup
    if (!EP_AVAILABLE) return;  // localStorage-only fallback
    var url = EP + '?v=' + Date.now();
    if (navigator.sendBeacon) { navigator.sendBeacon(url, d); }
    else { fetch(url, { method: 'POST', body: d, keepalive: true, headers: { 'Content-Type': 'application/json' } }).catch(function(){}); }
  }

  setInterval(function() {
    var b = gB();
    if (b.length) { snd(b); sB([]); }
  }, T);

  window.addEventListener('visibilitychange', function() {
    if (document.visibilityState === 'hidden') {
      var b = gB();
      if (b.length) { snd(b); sB([]); }
    }
  });
  window.addEventListener('pagehide', function() {
    var b = gB();
    if (b.length) { snd(b); sB([]); }
  });

  var st = { fC: 0, mS: 0, en: 0, gL: false, gS: false, gE: false };
  var milestones = { m25: false, m50: false, m75: false, m100: false };
  var timeMilestones = { t30: false, t60: false };

  document.addEventListener('click', function() {
    if (!st.fC) {
      st.fC = Date.now() - t0;
      ps('u_click', { u: P, ev: 'first_click', ms: st.fC });
    }
  }, { passive: true });

  var tk = false;
  function updS() {
    if (tk) return;
    tk = true;
    requestAnimationFrame(function() {
      var sM = Math.max(document.body.scrollHeight - window.innerHeight, 0);
      var dp = sM > 0 ? Math.round((window.scrollY / sM) * 100) : 0;
      if (dp > st.mS) { st.mS = dp; ps('u_scroll', { u: P, d: dp }); }
      // Scroll depth milestone tracking (25/50/75/100%)
      if (dp >= 25 && !milestones.m25) { milestones.m25 = true; ps('scroll_milestone', { u: P, m: 25 }); }
      if (dp >= 50 && !milestones.m50) { milestones.m50 = true; ps('scroll_milestone', { u: P, m: 50 }); }
      if (dp >= 75 && !milestones.m75) { milestones.m75 = true; ps('scroll_milestone', { u: P, m: 75 }); }
      if (dp >= 95 && !milestones.m100) { milestones.m100 = true; ps('scroll_milestone', { u: P, m: 100 }); }
      tk = false;
    });
  }
  window.addEventListener('scroll', updS, { passive: true });

  var t0 = Date.now();

  // Page view (BI overview aggregates on event='page_view', not 'u_enter')
  ps('page_view', { u: P, ref: REFERRER });

  // Time-based engagement milestones (30s and 60s)
  setTimeout(function() {
    if (!timeMilestones.t30) { timeMilestones.t30 = true; ps('engaged_time', { u: P, s: 30 }); }
  }, 30000);
  setTimeout(function() {
    if (!timeMilestones.t60) { timeMilestones.t60 = true; ps('engaged_time', { u: P, s: 60 }); }
  }, 60000);
  ps('u_enter', { u: P });

  window.addEventListener('visibilitychange', function() {
    if (document.visibilityState === 'hidden') {
      st.en = Date.now() - t0;
      ps('u_stay', { u: P, ms: st.en });
    }
  });

  document.addEventListener('visibilitychange', function() {
    ps('v_chg', { u: P, st: document.visibilityState });
  });

  // 2026-06-30: enrich exit_mouse meta with clientY/dwellMs (parity with gz.com).
  document.addEventListener('mouseout', function(e) {
    var f = e ? e.relatedTarget || e.toElement : null;
    if (!f) {
      var dwell = Date.now() - t0;
      var cy = (e && typeof e.clientY === 'number') ? e.clientY : -1;
      ps('exit_mouse', { u: P, cy: cy, dwell: dwell });
    }
  });

  var pObs = window.PerformanceObserver || window.MozPerformanceObserver || window.webkitPerformanceObserver;
  if (pObs) {
    (function() {
      var pd = {};
      function obsH(list) {
        for (var i = 0; i < list.getEntries().length; i++) {
          var e = list.getEntries()[i];
          if (e.entryType === 'navigation') {
            pd.tf = e.responseStart - e.requestStart;
            pd.dn = e.domainLookupEnd - e.domainLookupStart;
            pd.tc = e.connectEnd - e.connectStart;
            pd.fb = e.responseEnd - e.requestStart;
            pd.dl = e.domContentLoadedEventEnd - e.startTime;
            pd.lo = e.loadEventEnd - e.startTime;
            ps('perf', { u: P, ttfb: pd.tf, dns: pd.dn, tcp: pd.tc, fb: pd.fb, dl: pd.dl, lo: pd.lo });
          } else if (e.entryType === 'paint' && e.name === 'first-contentful-paint') {
            pd.fc = e.startTime;
            ps('perf', { u: P, fcp: pd.fc });
          } else if (e.entryType === 'largest-contentful-paint') {
            pd.lc = e.startTime;
            ps('perf', { u: P, lcp: pd.lc });
          } else if (e.entryType === 'layout-shift' && !e.hadRecentInput) {
            pd.cls = (pd.cls || 0) + e.value;
          }
        }
      }
      var o = new pObs(obsH);
      o.observe({ entryTypes: ['navigation', 'paint', 'largest-contentful-paint', 'layout-shift'] });
      window.addEventListener('visibilitychange', function() {
        if (document.visibilityState === 'hidden' && pd.cls) {
          ps('perf', { u: P, cls: pd.cls });
        }
      });
      function chkFS() {
        if (document.readyState === 'complete') {
          ps('perf', { u: P, fcp: Date.now() - t0 });
        } else {
          window.addEventListener('load', function() {
            ps('perf', { u: P, fcp: Date.now() - t0 });
          }, { once: true });
        }
      }
      if (document.readyState === 'loading') {
        window.addEventListener('DOMContentLoaded', chkFS, { once: true });
      } else {
        chkFS();
      }
    })();
  }

  /* INP Observer: Core Web Vitals 2025 */
  (function(){
    try {
      var _po2 = window.PerformanceObserver || window.webkitPerformanceObserver;
      if (_po2) {
        var _inpWorst = 0;
        var _inpObs = new _po2(function(list) {
          var entries = list.getEntries();
          for (var i = 0; i < entries.length; i++) {
            var e = entries[i];
            if (e.duration > _inpWorst) {
              _inpWorst = Math.round(e.duration);
            }
          }
        });
        _inpObs.observe({ type: 'event', buffered: true, durationThreshold: 100 });
        document.addEventListener('visibilitychange', function() {
          if (document.visibilityState === 'hidden' && _inpWorst > 0) {
            ps('inp_worst', { u: P, dur: _inpWorst });
          }
        });
      }
    } catch(e) {}
  })();

  /* Active engagement time: measure real user focus time */
  (function(){
    var _aeStart = Date.now();
    var _aeTotal = 0;
    var _aeVisible = !document.hidden;
    document.addEventListener('visibilitychange', function() {
      if (document.visibilityState === 'hidden') {
        if (_aeVisible) { _aeTotal += Date.now() - _aeStart; }
        _aeVisible = false;
      } else {
        _aeStart = Date.now();
        _aeVisible = true;
      }
    });
    window.addEventListener('beforeunload', function() {
      if (_aeVisible) { _aeTotal += Date.now() - _aeStart; }
      if (_aeTotal > 0) { ps('active_time', { u: P, ms: _aeTotal }); }
    });
  })();

  /* Web Vitals Rating: classify LCP/CLS/INP as good/needs-improvement/poor
     Thresholds (Google official 2024-2026):
     LCP:  good <=2500ms, poor >4000ms
     CLS:  good <=0.1,   poor >0.25
     INP:  good <=200ms,  poor >500ms                                       */
  (function(){
    function rate(metric, value) {
      if (value == null) return null;
      if (metric === 'lcp') return value <= 2500 ? 'good' : value <= 4000 ? 'needs-improvement' : 'poor';
      if (metric === 'cls') return value <= 0.1  ? 'good' : value <= 0.25 ? 'needs-improvement' : 'poor';
      if (metric === 'inp') return value <= 200  ? 'good' : value <= 500  ? 'needs-improvement' : 'poor';
      if (metric === 'fcp') return value <= 1800 ? 'good' : value <= 3000 ? 'needs-improvement' : 'poor';
      if (metric === 'ttfb')return value <= 800  ? 'good' : value <= 1800 ? 'needs-improvement' : 'poor';
      return null;
    }
    var reported = { lcp: false, cls: false, inp: false };
    var pObs2 = window.PerformanceObserver || window.webkitPerformanceObserver;
    if (!pObs2) return;
    try {
      // LCP
      new pObs2(function(list){
        var entries = list.getEntries();
        var last = entries[entries.length - 1];
        if (last && !reported.lcp) { reported.lcp = true; ps('vitals_rating', { u: P, metric: 'lcp', v: Math.round(last.startTime), r: rate('lcp', last.startTime) }); }
      }).observe({ type: 'largest-contentful-paint', buffered: true });
      // CLS — sum all shifts, report on hide
      var clsSum = 0;
      new pObs2(function(list){
        for (var i = 0; i < list.getEntries().length; i++) {
          if (!list.getEntries()[i].hadRecentInput) clsSum += list.getEntries()[i].value;
        }
      }).observe({ type: 'layout-shift', buffered: true });
      document.addEventListener('visibilitychange', function(){
        if (document.visibilityState === 'hidden' && !reported.cls && clsSum) {
          reported.cls = true;
          ps('vitals_rating', { u: P, metric: 'cls', v: Math.round(clsSum * 1000) / 1000, r: rate('cls', clsSum) });
        }
      });
      // INP — use existing _inpWorst logic
      var inpW = 0;
      new pObs2(function(list){
        for (var i = 0; i < list.getEntries().length; i++) {
          if (list.getEntries()[i].duration > inpW) inpW = Math.round(list.getEntries()[i].duration);
        }
      }).observe({ type: 'event', buffered: true, durationThreshold: 16 });
      document.addEventListener('visibilitychange', function(){
        if (document.visibilityState === 'hidden' && !reported.inp && inpW > 0) {
          reported.inp = true;
          ps('vitals_rating', { u: P, metric: 'inp', v: inpW, r: rate('inp', inpW) });
        }
      });
    } catch(e) {}
  })();

  /* Rage Click Detection: user rapidly clicks same spot 3+ times in 1s
     — strong signal of broken UI / dead buttons / no feedback              */
  (function(){
    var _rcLastTarget = null;
    var _rcLastTime = 0;
    var _rcCount = 0;
    var _rcLastX = 0, _rcLastY = 0;
    document.addEventListener('click', function(e){
      var now = Date.now();
      var x = e.clientX || 0, y = e.clientY || 0;
      var sameArea = Math.abs(x - _rcLastX) < 30 && Math.abs(y - _rcLastY) < 30;
      if (e.target === _rcLastTarget && now - _rcLastTime < 1000 && sameArea) {
        _rcCount++;
        if (_rcCount >= 3) {
          ps('rage_click', { u: P, tag: e.target.tagName, cls: (e.target.className||'').toString().slice(0,50), x: x, y: y, n: _rcCount });
          _rcCount = 0; // reset, report once per burst
        }
      } else {
        _rcCount = 1;
      }
      _rcLastTarget = e.target;
      _rcLastTime = now;
      _rcLastX = x; _rcLastY = y;
    }, true);
  })();

  /* Dead Click Detection: user clicks but no visual feedback / state change within 1s
     — signals non-interactive element that LOOKS clickable (UX confusion)     */
  (function(){
    // Snapshot of element state before click; if no state change after 1.5s → dead
    document.addEventListener('click', function(e){
      var t = e.target;
      var tag = t.tagName;
      // Only flag suspicious elements: divs/spans/labels that aren't links
      if (tag === 'DIV' || tag === 'SPAN' || tag === 'LABEL' || tag === 'LI' || tag === 'IMG' || tag === 'SVG' || tag === 'P') {
        var lookClickable = t.getAttribute('role') === 'button'
          || t.onclick
          || (t.style && t.style.cursor === 'pointer')
          || (t.className && /click|card|btn|tile|thumb|seg/i.test(t.className.toString()));
        if (lookClickable) {
          var clickedAt = Date.now();
          var sel = (t.tagName || '?') + '.' + (t.className||'').toString().slice(0,40);
          // Snapshot element class/aria-expanded/style to detect any visual change
          var snapClass = t.className.toString();
          var snapAria = t.getAttribute('aria-expanded') || '';
          var snapInline = t.getAttribute('style') || '';
          // After 1.5s, check if any state changed (= onclick worked = NOT dead)
          setTimeout(function(){
            if (location.pathname === P && Date.now() - clickedAt >= 1400) {
              var nowClass = t.className.toString();
              var nowAria = t.getAttribute('aria-expanded') || '';
              var nowInline = t.getAttribute('style') || '';
              var stateChanged = (snapClass !== nowClass) || (snapAria !== nowAria) || (snapInline !== nowInline);
              /* R1056 (2026-11-05): rapid re-click ack-overlap false positive.
                 When a re-click lands while a PREVIOUS click's transient ack class
                 is still on the element, the capture-phase snapshot already contains
                 that ack. classList.add is idempotent + hold timers re-arm, so the
                 same class is present at the 1.5s check → snap==now → reported dead
                 although the user watched the element visibly react <1.7s ago.
                 Observed sel strings carrying a live ack: kakuro DIV.ctrl-btn
                 gz-pressed (4, 11-05), 8-ball DIV.tutorial-card tut-press (8,
                 11-05, local repro reproduces 1/5 rapid clicks), kakuro
                 DIV.tier-btn tier-clicked0 (7, 11-04), word-conn gz-dead-btn.
                 Fix lives HERE (not per-page ack rotation) because every R381-family
                 page is exposed. Guard is token-scoped to the transient-feedback
                 class family shipped by rounds R381-R1053; persistent state classes
                 (active/selected/open) are NOT exempted. */
              var _gzAckLive = /(?:^|\s)[\w-]*(?:pressed|press|tapped|clicked|ack|rej|shake|bump)[\w-]*(?:\s|$)/i;
              if (!stateChanged && !_gzAckLive.test(snapClass)) {
                ps('dead_click', { u: P, sel: sel });
              }
            }
          }, 1500);
        }
      }
    }, true);
  })();

  window.gzAnalytics = {
    gameLoaded: function() { if (st.gL) return; st.gL = true; ps('g_loaded', { u: P }); },
    gameStart:  function() { if (st.gS) return; st.gS = true; ps('g_start',  { u: P }); },
    gameEnd:    function(sc) { if (st.gE) return; st.gE = true; ps('g_end', { u: P, sc: sc || null }); },
    // 2026-06-10: exposed for monetag-manager.js to push ad events to BI server.
    // Each event becomes row with event='gz_ad_event' in BI; meta JSON includes type/network/zoneId/ab_variant.
    sendAd: function(type, data) {
      try { ps('gz_ad_event', Object.assign({ t: type }, data || {})); } catch(e) {}
    }
  };

  if (requestIdleCallback) {
    requestIdleCallback(function() {
      var b = gB();
      if (b.length) { snd(b); sB([]); }
    }, { timeout: 5000 });
  }
})();
