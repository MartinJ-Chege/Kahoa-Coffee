/* Kahoa easy checkout: small helpers that make the checkout easier on a phone, without changing its look.
   - Remembers the customer's details on this device and fills them in next time ("Clear" removes them).
   - Shows problems inside the checkout, next to the right boxes, instead of a pop-up.
   - 16px text in the boxes on phones (stops iPhones zooming in), number keypad for ZIP, bigger + / - buttons.
   - "Step 1 of 2 / Step 2 of 2" at the top of each checkout step.
   - A help line: call or text Martin.
   - "Order again" links: kahoa.shop/shop.html?reorder=nyeri.whole.2,dark.lb5.1 puts those items in the cart.
     The order confirmation email gets a reorder_url value for this (the EmailJS template shows it once a button is added). */
(function () {
  var HELP_TEL = '+15129564807', HELP_SHOW = '(512) 956-4807';
  var SAVE_KEY = 'kahoa_details';
  var FIELDS = ['sq-fname', 'sq-lname', 'sq-phone', 'sq-email', 'sq-address', 'sq-address2', 'sq-city', 'sq-state', 'sq-zip'];
  var REQUIRED = ['sq-fname', 'sq-lname', 'sq-phone', 'sq-email', 'sq-address', 'sq-city', 'sq-state', 'sq-zip'];
  var BORDER = 'rgba(168,110,60,0.22)', RED = '#c0392b';
  function $(id) { return document.getElementById(id); }
  function shown(el) { if (!el) return false; for (var e = el; e && e.nodeType === 1; e = e.parentElement) { if (getComputedStyle(e).display === 'none') return false; } return true; }

  /* ---------- look-neutral CSS ---------- */
  var css = '' +
    '@media (hover:none) and (pointer:coarse){' +
    'input:not([type=checkbox]):not([type=radio]),select,textarea{font-size:16px!important}' +
    '#squareModal button[aria-label$="quantity"]{width:40px!important;height:40px!important}#squareModal #qty-display{height:40px!important}}' +
    '.ke-step{letter-spacing:2px;text-transform:uppercase;color:var(--caramel,#C07A2A);text-align:center;margin:0 0 10px;font-size:10px;font-weight:600;font-family:Montserrat,sans-serif}' +
    '.ke-help{color:var(--text-light,#8B6040);text-align:center;margin:12px 0 0;font-size:12px;line-height:1.6;font-family:Montserrat,sans-serif}' +
    '.ke-help a{color:var(--caramel,#C07A2A);font-weight:600;text-decoration:none;white-space:nowrap}' +
    '.ke-err{color:#a3463b;background:#fdecea;margin:0 0 14px;padding:10px 12px;font-family:Montserrat,sans-serif;font-size:13px;line-height:1.5;display:none}' +
    '.ke-saved{color:var(--text-light,#8B6040);font-size:11px;margin:0 0 10px;font-family:Montserrat,sans-serif}' +
    'body.ke-modal #kahoa-proof-popup,body.ke-modal #kahoa-help-tip,body.ke-modal #kahoa-help-btn{display:none!important}' +
    '.ke-saved button{background:none;border:0;padding:0 0 0 4px;color:var(--caramel,#C07A2A);font:inherit;font-weight:600;cursor:pointer;text-decoration:underline}';
  /* hide the 'recent order' popup and help bubble while a checkout or form window is open, so they never cover a button */
  setInterval(function () { try { var open = ['squareModal','subPickModal','subscribeModal','wholesaleModal','kahoa-notify-modal'].some(function (id) { var m = $(id); return m && getComputedStyle(m).display !== 'none' && m.getBoundingClientRect().height > 0; }); document.body.classList.toggle('ke-modal', open); } catch (e) {} }, 400);
  function addCss() { if ($('ke-css')) return; var st = document.createElement('style'); st.id = 'ke-css'; st.textContent = css; document.head.appendChild(st); }

  /* ---------- remember details on this device ---------- */
  function readSaved() { try { return JSON.parse(localStorage.getItem(SAVE_KEY) || 'null'); } catch (e) { return null; } }
  function writeSaved() {
    var d = {}, any = false;
    FIELDS.forEach(function (id) { var el = $(id); if (el) { d[id] = (el.value || '').trim(); if (d[id]) any = true; } });
    try { if (any) localStorage.setItem(SAVE_KEY, JSON.stringify(d)); } catch (e) {}
  }
  function fire(el) { try { el.dispatchEvent(new Event('input', { bubbles: true })); el.dispatchEvent(new Event('change', { bubbles: true })); } catch (e) {} }
  function prefill() {
    var d = readSaved(); if (!d) return;
    var filled = false;
    FIELDS.forEach(function (id) { var el = $(id); if (el && !el.value && d[id]) { el.value = d[id]; filled = true; if (id !== 'sq-zip') fire(el); } });
    var z = $('sq-zip'); if (z && filled && z.value) fire(z); // updates shipping and Austin delivery
    var note = $('ke-saved');
    if (filled && !note) {
      var first = $('sq-fname'); var grid = first && first.closest('div[style*="grid"]');
      if (grid && grid.parentNode) {
        note = document.createElement('p'); note.id = 'ke-saved'; note.className = 'ke-saved';
        note.innerHTML = 'Filled in from your last order on this device.<button type="button">Clear</button>';
        grid.parentNode.insertBefore(note, grid);
        note.querySelector('button').addEventListener('click', function () {
          try { localStorage.removeItem(SAVE_KEY); } catch (e) {}
          FIELDS.forEach(function (id) { var el = $(id); if (el) { el.value = ''; fire(el); } });
          note.remove(); var f = $('sq-fname'); if (f) f.focus();
        });
      }
    }
  }

  /* ---------- problems shown inside the checkout ---------- */
  function errBox() {
    var step = $('sq-step1'); if (!step) return null;
    var b = $('ke-err');
    if (!b) { b = document.createElement('div'); b.id = 'ke-err'; b.className = 'ke-err'; b.setAttribute('role', 'alert'); var f = $('sq-fname'), grid = f && f.closest('div[style*="grid"]'); if (grid && grid.parentNode) grid.parentNode.insertBefore(b, grid); else { var st = step.querySelector('.ke-step'); step.insertBefore(b, st ? st.nextSibling : step.firstChild); } }
    return b;
  }
  function mark(id) { var el = $(id); if (el) el.style.borderColor = RED; return el; }
  function isRed(el) { return !!el && /192, 57, 43|#c0392b/i.test(el.style.borderColor || ''); }
  function clearMarks() { REQUIRED.forEach(function (id) { var el = $(id); if (isRed(el)) el.style.borderColor = BORDER; }); var b = $('ke-err'); if (b) b.style.display = 'none'; }
  var nativeAlert = window.alert;
  window.alert = function (msg) {
    var step = $('sq-step1');
    if (!shown($('squareModal')) || !shown(step)) return nativeAlert.apply(window, arguments);
    var text = String(msg || ''), firstBad = null;
    if (/fill in all required/i.test(text)) {
      var missing = [];
      REQUIRED.forEach(function (id) { var el = $(id); if (el && !(el.value || '').trim()) { mark(id); if (!firstBad) firstBad = el; missing.push(id); } });
      var names = { 'sq-fname': 'first name', 'sq-lname': 'last name', 'sq-phone': 'phone number', 'sq-email': 'email', 'sq-address': 'street address', 'sq-city': 'city', 'sq-state': 'state', 'sq-zip': 'ZIP code' };
      if (missing.length) text = 'Please add your ' + missing.map(function (m) { return names[m]; }).join(', ').replace(/, ([^,]*)$/, ' and $1') + '. The boxes are marked in red.';
    } else if (/valid email/i.test(text)) { firstBad = mark('sq-email'); text = 'Please check your email address. It should look like name@example.com.'; }
    else if (/austin/i.test(text) && /zip/i.test(text)) { firstBad = mark('sq-zip'); }
    var b = errBox(); if (!b) return nativeAlert.apply(window, arguments);
    b.textContent = text; b.style.display = 'block';
    try { b.scrollIntoView({ behavior: 'smooth', block: 'start' }); } catch (e) {}
    if (firstBad) setTimeout(function () { try { firstBad.focus({ preventScroll: true }); } catch (e) {} }, 350);
  };

  /* ---------- steps, help line, keypads ---------- */
  function helpLine() {
    var p = document.createElement('p'); p.className = 'ke-help';
    p.innerHTML = 'Need help, or want to order by phone? Call or text Martin at <a href="tel:' + HELP_TEL + '">' + HELP_SHOW + '</a>';
    return p;
  }
  function decorate() {
    var s1 = $('sq-step1'), rv = $('sq-review');
    if (s1 && !s1.querySelector('.ke-step')) {
      var a = document.createElement('p'); a.className = 'ke-step'; a.textContent = 'Step 1 of 2 \u00b7 Your details'; s1.insertBefore(a, s1.firstChild);
      var cancel = s1.querySelector('button[onclick="closeSquareModal()"]');
      if (cancel && cancel.parentNode) cancel.parentNode.insertBefore(helpLine(), cancel.nextSibling);
    }
    if (rv && !rv.querySelector('.ke-step')) {
      var b = document.createElement('p'); b.className = 'ke-step'; b.textContent = 'Step 2 of 2 \u00b7 Review and pay'; rv.insertBefore(b, rv.firstChild);
      var back = rv.querySelector('button[onclick="backToOrderForm()"]');
      if (back && back.parentNode) back.parentNode.insertBefore(helpLine(), back.nextSibling);
    }
    var z = $('sq-zip'); if (z) { z.setAttribute('inputmode', 'numeric'); z.setAttribute('pattern', '[0-9]*'); }
    var ph = $('sq-phone'); if (ph) ph.setAttribute('inputmode', 'tel');
    var em = $('sq-email'); if (em) { em.setAttribute('autocapitalize', 'off'); em.setAttribute('spellcheck', 'false'); }
    FIELDS.forEach(function (id) {
      var el = $(id); if (!el || el._ke) return; el._ke = 1;
      el.addEventListener('input', function () { if (isRed(el) && (el.value || '').trim()) el.style.borderColor = BORDER; var b = $('ke-err'); if (b && b.style.display !== 'none' && !REQUIRED.some(function (r) { return isRed($(r)); })) b.style.display = 'none'; writeSavedSoon(); });
    });
  }
  var t; function writeSavedSoon() { clearTimeout(t); t = setTimeout(writeSaved, 400); }

  /* ---------- when the checkout opens ---------- */
  function watch() {
    var m = $('squareModal'); if (!m || m._ke) return; m._ke = 1;
    var was = shown(m);
    new MutationObserver(function () {
      var now = m.style.display !== 'none';
      if (now && !was) { decorate(); clearMarks(); setTimeout(prefill, 60); }
      was = now;
    }).observe(m, { attributes: true, attributeFilter: ['style'] });
    var s1 = $('sq-step1');
    if (s1) new MutationObserver(function () { if (s1.style.display === 'none') writeSaved(); }).observe(s1, { attributes: true, attributeFilter: ['style'] });
  }

  /* ---------- order again ---------- */
  function reorderCode() {
    try {
      var items = (window._kahoaCartCheckoutMode && window._kahoaCartCheckoutItems) ? window._kahoaCartCheckoutItems : null;
      var list = [];
      if (items) items.forEach(function (i) { if (i && i.productKey && !i.bundleItem) list.push([i.productKey, i.grind || 'whole', i.qty || 1]); });
      else if (window.currentProduct) list.push([window.currentProduct, window.currentGrind || 'whole', window.currentQty || 1]);
      var ok = list.filter(function (x) { return /^[a-z0-9_-]+$/i.test(x[0]) && /^[a-z0-9_-]+$/i.test(String(x[1])); });
      return ok.length ? ok.map(function (x) { return x[0] + '.' + x[1] + '.' + Math.max(1, Math.min(20, parseInt(x[2], 10) || 1)); }).join(',') : '';
    } catch (e) { return ''; }
  }
  function wrapEmail() {
    var ej = window.emailjs; if (!ej || typeof ej.send !== 'function' || ej.send._ke) return;
    var orig = ej.send;
    var w = function (service, template, params) {
      try {
        if (params && !params.reorder_url && template && template === window.EMAILJS_ORDER_TMPL) {
          // The customer's confirmation gets their own items; every other email on this template gets the shop link, so the button is never empty.
          var c = /order confirmation/i.test(String(params.order_type || '')) ? reorderCode() : '';
          params = Object.assign({}, params, { reorder_url: c ? 'https://kahoa.shop/shop.html?reorder=' + c : 'https://kahoa.shop/shop.html' });
        }
      } catch (e) {}
      return orig.apply(ej, [service, template, params].concat([].slice.call(arguments, 3)));
    };
    w._ke = 1; var o = Object.create(ej); Object.defineProperty(o, 'send', { configurable: true, writable: true, value: w }); try { window.emailjs = o; } catch (e) {}
  }
  function handleReorder() {
    var q; try { q = new URLSearchParams(location.search).get('reorder'); } catch (e) { return; }
    if (!q || typeof window.kahoaCartGet !== 'function' || typeof window.kahoaCartSave !== 'function' || typeof window.squareProducts === 'undefined') return;
    var items = window.kahoaCartGet(), added = 0;
    q.split(',').slice(0, 12).forEach(function (part) {
      var a = part.split('.'), key = a[0], grind = a[1] || 'whole', qty = Math.max(1, Math.min(20, parseInt(a[2], 10) || 1));
      var P = window.squareProducts[key]; if (!P || !P.priceNum) return;
      var price, name = P.name, label;
      if (grind === 'lb5') { if (typeof window.K_BULK_PRICE === 'undefined') return; price = window.K_BULK_PRICE; name = P.name + ' \u00b7 5 lb Bag'; label = '5 lb \u00b7 Whole Bean'; }
      else { if (P.priceNum[grind] == null) grind = Object.keys(P.priceNum)[0]; price = P.priceNum[grind]; label = grind === 'whole' ? 'Whole Bean' : grind === 'ground' ? 'Ground' : (P.label || grind); }
      if (price == null) return;
      var ex = items.find(function (i) { return i.productKey === key && i.grind === grind; });
      if (ex) ex.qty = Math.max(ex.qty, qty); else items.push({ productKey: key, productName: name, grind: grind, grindLabel: label, unitPrice: price, qty: qty });
      added++;
    });
    try { var u = new URL(location.href); u.searchParams.delete('reorder'); history.replaceState(null, '', u.pathname + u.search + u.hash); } catch (e) {}
    if (!added) return;
    window.kahoaCartSave(items);
    if (typeof window.kahoaCartOpen === 'function') setTimeout(window.kahoaCartOpen, 300);
  }

  function init() { addCss(); decorate(); watch(); wrapEmail(); handleReorder(); setTimeout(wrapEmail, 2500); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
