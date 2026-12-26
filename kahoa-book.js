/* Kahoa booking helpers for the coffee cart and event booking pages (vip-cart.html, events.html).
   Same look; just easier on a phone:
   - 16px text in the boxes on phones (stops iPhones zooming in), number keypad for guests.
   - Remembers name, email, phone and venue on this device and fills them in next time.
   - Marks the empty boxes in red when a "please fill in" message shows, and shows pop-up messages
     inside the page next to the button instead.
   - A help line under the pay buttons: call or text Martin. */
(function () {
  var HELP_TEL = '+15129564807', HELP_SHOW = '(512) 956-4807', KEY = 'kahoa_book_details', RED = '#c0392b';
  var REMEMBER = ['cb-name', 'cb-email', 'cb-phone', 'cb-location', 'rs-fname', 'rs-lname', 'rs-company', 'rs-email', 'rs-phone', 'rs-location',
                  'ev-fname', 'ev-lname', 'ev-company', 'ev-email', 'ev-phone', 'cc-fname', 'cc-lname', 'cc-email', 'cc-phone'];
  var REQUIRED = {
    'cb-err': ['cb-name', 'cb-email', 'cb-location', 'cb-date', 'cb-time'],
    'rs-err': ['rs-fname', 'rs-lname', 'rs-company', 'rs-email', 'rs-phone', 'rs-date', 'rs-time', 'rs-guests', 'rs-location']
  };
  function $(id) { return document.getElementById(id); }
  var css = '@media (hover:none) and (pointer:coarse){input,select,textarea{font-size:16px!important}}' +
    '.kb-help{text-align:center;margin:12px 0 0;font-size:12px;line-height:1.6;opacity:.85;font-family:Montserrat,sans-serif}' +
    '.kb-help a{color:#D4A843;font-weight:700;text-decoration:none;white-space:nowrap}' +
    '.kb-err{color:#a3463b;background:#fdecea;margin:0 0 10px;padding:10px 12px;font-family:Montserrat,sans-serif;font-size:13px;line-height:1.5;display:none}';
  function addCss() { var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st); }

  /* remember details */
  function load() { try { return JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { return {}; } }
  function save() { var d = load(); REMEMBER.forEach(function (id) { var el = $(id); if (el && el.value.trim()) d[id] = el.value.trim(); }); try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {} }
  function prefill() {
    var d = load();
    // the same person: share name/email/phone between the two forms
    var alias = { 'cb-email': ['rs-email', 'ev-email'], 'rs-email': ['cb-email', 'ev-email'], 'ev-email': ['cb-email', 'rs-email'], 'cb-phone': ['rs-phone', 'ev-phone'], 'rs-phone': ['cb-phone', 'ev-phone'], 'ev-phone': ['cb-phone', 'rs-phone'], 'rs-company': ['ev-company'], 'ev-company': ['rs-company'] };
    REMEMBER.forEach(function (id) {
      var el = $(id); if (!el || el.value) return;
      var v = d[id]; if (!v && alias[id]) alias[id].some(function (a) { return (v = d[a]); });
      if (!v && id === 'cb-name' && (d['rs-fname'] || d['ev-fname'])) v = ((d['rs-fname'] || d['ev-fname']) + ' ' + (d['rs-lname'] || d['ev-lname'] || '')).trim();
      if (v) { el.value = v; try { el.dispatchEvent(new Event('input', { bubbles: true })); } catch (e) {} }
    });
  }

  /* problems next to the boxes */
  function isRed(el) { return !!el && /192, 57, 43|#c0392b/i.test(el.style.borderColor || ''); }
  function markEmpty(ids) { var first = null; ids.forEach(function (id) { var el = $(id); if (el && !String(el.value || '').trim()) { el.style.borderColor = RED; if (!first) first = el; } }); return first; }
  function watchErr(errId) {
    var box = $(errId); if (!box) return;
    new MutationObserver(function () {
      if (box.style.display === 'none' || !/fill in|please (choose|enter)/i.test(box.textContent)) return;
      var first = markEmpty(REQUIRED[errId] || []);
      try { (first || box).scrollIntoView({ behavior: 'smooth', block: 'center' }); } catch (e) {}
    }).observe(box, { attributes: true, childList: true, characterData: true, subtree: true });
  }
  document.addEventListener('input', function (e) { var el = e.target; if (isRed(el) && String(el.value || '').trim()) el.style.borderColor = ''; if (el && REMEMBER.indexOf(el.id) >= 0) { clearTimeout(save._t); save._t = setTimeout(save, 400); } }, true);

  var lastBtn = null;
  document.addEventListener('click', function (e) { var b = e.target.closest && e.target.closest('button'); if (b) lastBtn = b; }, true);
  var nativeAlert = window.alert;
  window.alert = function (msg) {
    var b = lastBtn; if (!b || !b.parentNode || b.offsetParent === null) return nativeAlert.apply(window, arguments);
    var box = b.previousElementSibling && b.previousElementSibling.classList && b.previousElementSibling.classList.contains('kb-err') ? b.previousElementSibling : null;
    if (!box) { box = document.createElement('div'); box.className = 'kb-err'; box.setAttribute('role', 'alert'); b.parentNode.insertBefore(box, b); }
    box.textContent = String(msg || ''); box.style.display = 'block';
    var form = b.closest('section,form,.cc-form,div[id]') || document;
    var first = null;
    if (/fill in|marked \*/i.test(String(msg))) {
      [].forEach.call(form.querySelectorAll('input,select,textarea'), function (el) {
        var lab = (el.closest('label,.field,div') || {}).textContent || '';
        if ((el.required || /\*/.test(lab.slice(0, 60))) && !String(el.value || '').trim() && el.type !== 'checkbox' && el.offsetParent !== null) { el.style.borderColor = RED; if (!first) first = el; }
      });
    }
    try { (first || box).scrollIntoView({ behavior: 'smooth', block: 'center' }); } catch (e) {}
  };

  /* help line */
  function help(afterEl) {
    if (!afterEl || (afterEl.nextElementSibling && afterEl.nextElementSibling.classList.contains('kb-help'))) return;
    var p = document.createElement('p'); p.className = 'kb-help';
    p.innerHTML = 'Questions, or want to book by phone? Call or text Martin at <a href="tel:' + HELP_TEL + '">' + HELP_SHOW + '</a>';
    afterEl.parentNode.insertBefore(p, afterEl.nextSibling);
  }

  function init() {
    addCss(); prefill(); watchErr('cb-err'); watchErr('rs-err');
    ['cb-guests', 'rs-guests', 'ev-guests'].forEach(function (id) { var el = $(id); if (el) el.setAttribute('inputmode', 'numeric'); });
    help($('cb-pay-btn')); help($('rs-pay'));
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
