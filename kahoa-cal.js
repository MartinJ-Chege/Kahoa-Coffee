/* Kahoa booking calendar client: one shared calendar for the coffee cart and events.
   Bookings go by the hour: up to `capacity` carts can be out at once, and each booking holds its
   cart from `buffer.before` minutes before the start to `buffer.after` minutes after the end.
   attach(dateId, { timeId, minutes }) turns the start-time box into a list of open start times
   for the chosen package length; hold() then sends that start time and length automatically. */
(function () {
  var BASE = 'https://kahoa-checkoutout.chegekibuthu1.workers.dev/cal/';
  var cache = null, loading = null, attached = [];
  function post(path, body) {
    return fetch(BASE + path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body || {}) })
      .then(function (r) { return r.json().then(function (d) { return { http: r.status, d: d }; }); });
  }
  function today() {
    try { return new Date().toLocaleDateString('en-CA', { timeZone: 'America/Chicago' }); }
    catch (e) { return new Date().toISOString().slice(0, 10); }
  }
  function load(force) {
    if (cache && !force) return Promise.resolve(cache);
    if (loading && !force) return loading;
    loading = post('availability', { from: today(), to: '2099-12-31' }).then(function (r) {
      cache = r.d && r.d.capacity ? r.d : null; loading = null; refreshAll(); return cache;
    }).catch(function () { loading = null; return null; });
    return loading;
  }
  function plusDays(ymd, n) { var d = new Date(ymd + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); }

  /* ---- time maths (minutes after midnight) ---- */
  var DAY = 1440;
  function hm(v) { var m = /^(\d{1,2}):(\d{2})/.exec(String(v || '')); return m ? (+m[1]) * 60 + (+m[2]) : null; }
  function hhmm(m) { return String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'); }
  function label(m) { var h = Math.floor(m / 60) % 24, mi = m % 60; return (h % 12 || 12) + ':' + String(mi).padStart(2, '0') + (h < 12 ? ' AM' : ' PM'); }
  function buf(a) { return (a && a.buffer) || { before: 120, after: 60 }; }
  function starts(a) { return (a && a.starts) || { first: 420, last: 1200 }; }
  function peak(spans, x, y) {
    var pts = [x], best = 0;
    spans.forEach(function (s) { if (s[0] > x && s[0] < y) pts.push(s[0]); });
    pts.forEach(function (t) { var n = 0; spans.forEach(function (s) { if (s[0] <= t && t < s[1]) n += s[2]; }); if (n > best) best = n; });
    return best;
  }
  function fits(a, date, start, mins) {
    if (!a) return true;
    if ((a.closed || []).indexOf(date) !== -1) return false;
    var spans = (a.busy || {})[date] || [], b = buf(a);
    var x = start == null ? 0 : Math.max(0, start - b.before), y = start == null ? DAY : Math.min(DAY, start + mins + b.after);
    return peak(spans, x, y) + 1 <= a.capacity;
  }
  function openStarts(a, date, mins) {
    var s = starts(a), out = [];
    for (var t = s.first; t <= s.last; t += 30) if (fits(a, date, t, mins)) out.push(t);
    return out;
  }

  function status(date, lead, opt) {
    if (!date) return Promise.resolve('none');
    if (date < today()) return Promise.resolve('past');
    if (lead && date < plusDays(today(), lead)) return Promise.resolve('soon');
    return load().then(function (a) {
      if (!a) return 'unknown';
      if ((a.closed || []).indexOf(date) !== -1) return 'closed';
      if (opt && opt.minutes) return openStarts(a, date, opt.minutes()).length ? 'open' : 'full';
      var spans = (a.busy || {})[date] || [], n = peak(spans, 0, DAY);
      if (n >= a.capacity) return 'full';
      if (n === a.capacity - 1) return 'last';
      return 'open';
    });
  }
  var MSG = {
    open: ['#2a7a3b', '✓ This date is available.'],
    last: ['#2a7a3b', '✓ Available. One spot left on this date.'],
    full: ['#b3261e', 'This date is fully booked. Please choose another date, or email info@kahoa.shop to join the waitlist.'],
    closed: ['#b3261e', 'We are not taking bookings on this date. Please choose another date.'],
    past: ['#b3261e', 'Please choose a future date.'],
    soon: ['#b3261e', 'This date is too close to book online. Send us a quote request or email info@kahoa.shop and we will check if we can make it.'],
    unknown: ['#7a5a3a', ''], none: ['', '']
  };

  /* the start-time list that replaces a time box */
  function makeSelect(input) {
    if (input.tagName === 'SELECT') return input;
    var sel = document.createElement('select'), cs = window.getComputedStyle(input);
    sel.id = input.id; sel.className = input.className; sel.setAttribute('aria-label', input.getAttribute('aria-label') || 'Start time');
    if (input.required) sel.required = true;
    sel.style.cssText = input.style.cssText;
    ['backgroundColor', 'color', 'borderTop', 'borderRight', 'borderBottom', 'borderLeft', 'borderRadius', 'padding', 'fontFamily', 'fontSize', 'fontWeight', 'height', 'minHeight', 'width', 'boxSizing'].forEach(function (k) { if (cs[k]) sel.style[k] = cs[k]; });
    sel.dataset.prev = input.value || '';
    input.parentNode.replaceChild(sel, input);
    return sel;
  }
  function fillTimes(t) {
    var a = cache, d = t.dateEl.value, mins = t.opts.minutes ? t.opts.minutes() : 120, sel = t.sel;
    var keep = sel.value || sel.dataset.prev || '', s = starts(a), html = '<option value="">' + (d ? 'Choose a start time' : 'Pick a date first') + '</option>', any = false;
    for (var m = s.first; m <= s.last; m += 30) {
      var free = !d || fits(a, d, m, mins); if (free && d) any = true;
      html += '<option value="' + hhmm(m) + '"' + (free ? '' : ' disabled') + '>' + label(m) + (free ? '' : ' (booked)') + '</option>';
    }
    var sig = d + '|' + mins + '|' + (a ? JSON.stringify((a.busy || {})[d] || []) : '');
    if (sig !== t.sig) { sel.innerHTML = html; t.sig = sig; }
    var opt = keep && sel.querySelector('option[value="' + keep + '"]');
    sel.value = opt && !opt.disabled ? keep : '';
    sel.dataset.prev = '';
    t.tmsg.textContent = d && a && !any ? 'No start times are open on this date for this package. Please choose another date.' : (d && sel.value ? '✓ ' + label(hm(sel.value)) + ' start is available (we arrive about 2 hours early to set up).' : '');
    t.tmsg.style.color = d && a && !any ? '#b3261e' : (t.opts.okColor || '#2a7a3b');
  }
  function refreshAll() { attached.forEach(function (t) { if (t.sel) fillTimes(t); if (t.upd) t.upd(); }); }

  function attach(inputId, opts) {
    opts = opts || {};
    var el = document.getElementById(inputId);
    if (!el || el.dataset.kcal) return;
    el.dataset.kcal = '1';
    el.min = today();
    var m = document.createElement('div');
    m.className = 'kahoa-cal-msg';
    m.style.cssText = 'font-size:12.5px;font-weight:600;margin:6px 0 0;line-height:1.45;' + (opts.style || '');
    el.insertAdjacentElement('afterend', m);
    var t = { dateEl: el, opts: opts };
    if (opts.timeId && document.getElementById(opts.timeId)) {
      t.sel = makeSelect(document.getElementById(opts.timeId));
      t.tmsg = document.createElement('div');
      t.tmsg.className = 'kahoa-cal-msg';
      t.tmsg.style.cssText = m.style.cssText;
      t.sel.insertAdjacentElement('afterend', t.tmsg);
      t.sel.addEventListener('change', function () { fillTimes(t); });
    }
    function upd() {
      var d = el.value;
      status(d, opts.leadDays, t.sel ? opts : null).then(function (s) {
        if (el.value !== d) return;
        var x = s === 'soon' && opts.soonMsg ? ['#b3261e', opts.soonMsg] : (MSG[s] || MSG.none);
        if (s === 'open' && t.sel) x = ['#2a7a3b', '✓ This date has open start times. Pick a start time.'];
        m.style.color = (opts.okColor && x[0] === '#2a7a3b') ? opts.okColor : x[0];
        m.textContent = x[1];
        if ((s === 'soon' || s === 'full' || s === 'closed') && opts.quote) {
          var a = document.createElement('a');
          a.textContent = ' ' + (opts.quote.text || 'Request a quote \u2192');
          a.href = opts.quote.href || '#';
          a.style.cssText = 'color:inherit;text-decoration:underline;font-weight:700;cursor:pointer;white-space:nowrap';
          if (opts.quote.onclick) a.addEventListener('click', function (e) { e.preventDefault(); opts.quote.onclick(); });
          m.appendChild(a);
        }
        el.dataset.calStatus = s;
      });
    }
    t.upd = upd;
    attached.push(t);
    function both() { if (t.sel) fillTimes(t); upd(); }
    el.addEventListener('change', both); el.addEventListener('input', both);
    if (t.sel) { // package or extra hours changed: refresh the open start times
      var last = null;
      document.addEventListener('change', function () { var n = opts.minutes ? opts.minutes() : 0; if (n !== last) { last = n; both(); } }, true);
      document.addEventListener('click', function () { setTimeout(function () { var n = opts.minutes ? opts.minutes() : 0; if (n !== last) { last = n; both(); } }, 0); }, true);
      fillTimes(t);
    }
    load().then(both);
  }
  function hold(info) {
    info = Object.assign({}, info);
    attached.forEach(function (t) {
      if (t.sel && t.dateEl.value === info.date && t.sel.value) { info.start = t.sel.value; info.minutes = t.opts.minutes ? t.opts.minutes() : 120; }
    });
    return post('hold', info).then(function (r) {
      if (r.d && r.d.ok) return { ok: true, hold_id: r.d.hold_id };
      if (r.d && r.d.reason) { load(true); return { ok: false, reason: r.d.reason }; }
      return { ok: false, offline: true };
    }).catch(function () { return { ok: false, offline: true }; });
  }
  function confirm(holdId, paymentId) {
    if (!holdId) return Promise.resolve(false);
    return post('confirm', { hold_id: holdId, payment_id: paymentId || '' }).then(function (r) { return !!(r.d && r.d.ok); }).catch(function () { return false; });
  }
  function release(holdId) {
    if (!holdId) return Promise.resolve(false);
    return post('release', { hold_id: holdId }).then(function (r) { return !!(r.d && r.d.ok); }).catch(function () { return false; });
  }
  function reasonText(reason) {
    return reason === 'soon' ? 'That date is too close to book online. Send us a quote request or email info@kahoa.shop and we will check if we can make it. Your card was not charged.'
      : reason === 'closed' ? 'Sorry, we are not taking bookings on that date. Please choose another date. Your card was not charged.'
      : reason === 'invalid' ? 'Please choose a future date and a start time between 7:00 AM and 8:00 PM. Your card was not charged.'
      : 'Sorry, that time just filled up. Please choose another start time or date. Your card was not charged.';
  }
  window.KahoaCal = { plusDays: plusDays, attach: attach, status: status, hold: hold, confirm: confirm, release: release, reasonText: reasonText, load: load, today: today };
})();
