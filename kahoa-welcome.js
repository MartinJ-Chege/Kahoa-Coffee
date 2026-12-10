/* Kahoa WELCOME10: saved at sign-up and applied for the customer at checkout.
   It is for a first order only. Before the discount shows, the checkout worker checks the code
   against past orders by email and by delivery address, and it checks again when the card is charged. */
(function () {
  var KEY = 'kahoa_welcome', CODE = 'WELCOME10';
  function api() { return String(window.KAHOA_CHECKOUT_WORKER_URL || 'https://kahoa-checkoutout.chegekibuthu1.workers.dev/checkout').replace('/checkout', '/coupon-check'); }
  function saved() { try { var s = JSON.parse(localStorage.getItem(KEY) || 'null'); return s && s.code ? s : null; } catch (e) { return null; } }
  function forget() { try { localStorage.removeItem(KEY); } catch (e) {} }
  window.kahoaSaveWelcome = function (email) { try { localStorage.setItem(KEY, JSON.stringify({ code: CODE, email: String(email || ''), t: Date.now() })); } catch (e) {} prefillCart(); };

  // A link like kahoa.shop/shop.html?code=WELCOME10 (for example from the welcome email) saves it too.
  try { var q = new URLSearchParams(location.search).get('code'); if (q && q.trim().toUpperCase() === CODE) window.kahoaSaveWelcome(''); } catch (e) {}

  function prefillCart() {
    if (!saved() || !document.getElementById('rv-coupon-input')) return; // only where checkout has a promo code box
    var c = document.getElementById('cart-coupon-input'), s = document.getElementById('cart-coupon-status');
    if (c && !c.value) { c.value = CODE; if (s) { s.style.color = '#2a7a3b'; s.textContent = '10% off saved'; } }
  }
  function autofill() {
    if (!saved()) return;
    var inp = document.getElementById('rv-coupon-input');
    if (!inp || inp.value || inp.offsetParent === null) return;
    inp.value = CODE;
    if (typeof window.applyCoupon === 'function') window.applyCoupon();
  }
  function orderDetails() {
    var o = window._kahoaOrder || {}, v = function (id) { return ((document.getElementById(id) || {}).value || '').trim(); };
    var email = o.email || v('sq-email');
    var street = o.address || v('sq-address'), city = o.city || v('sq-city'), state = o.state || v('sq-state'), zip = o.zip || v('sq-zip');
    return { email: email, address: street ? street + ', ' + city + ', ' + state + ' ' + zip : '' };
  }

  var seq = 0;
  function install() {
    var orig = window.applyCoupon;
    if (typeof orig === 'function' && !orig._kahoaWelcome) {
      var wrapped = function () {
        var self = this, args = arguments;
        var inp = document.getElementById('rv-coupon-input'), st = document.getElementById('rv-coupon-status');
        var code = inp ? (inp.value || '').trim().toUpperCase() : '';
        if (code !== CODE) return orig.apply(self, args);
        var d = orderDetails(), mine = ++seq;
        if (st) { st.style.color = 'rgba(168,110,60,0.8)'; st.textContent = 'Checking...'; }
        fetch(api(), { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ code: CODE, email: d.email, address: d.address }) })
          .then(function (r) { return r.json(); })
          .then(function (res) {
            if (mine !== seq) return;
            if (res && res.used) {
              inp.value = ''; orig.apply(self, args); inp.value = CODE; // clears any discount from the totals
              window._kahoaActiveCoupon = null; window._kahoaDiscountRate = 0;
              if (st) { st.style.color = '#c0392b'; st.textContent = 'Already used'; }
              forget();
              var c = document.getElementById('cart-coupon-input'); if (c && c.value.trim().toUpperCase() === CODE) c.value = '';
            } else orig.apply(self, args);
          })
          .catch(function () { if (mine === seq) orig.apply(self, args); }); // the charge itself is still checked
      };
      wrapped._kahoaWelcome = true;
      window.applyCoupon = wrapped;
    }
    var pr = window.proceedToReview;
    if (typeof pr === 'function' && !pr._kahoaWelcome) {
      var p2 = function () { var r = pr.apply(this, arguments); setTimeout(autofill, 250); return r; };
      p2._kahoaWelcome = true; window.proceedToReview = p2;
    }
    var ps = window.kahoaPaymentSuccess;
    if (typeof ps === 'function' && !ps._kahoaWelcome) {
      var s2 = function () { if (String(window._kahoaActiveCoupon || '').toUpperCase() === CODE) forget(); return ps.apply(this, arguments); };
      s2._kahoaWelcome = true; window.kahoaPaymentSuccess = s2;
    }
    prefillCart();
  }
  if (document.readyState === 'complete') install(); else window.addEventListener('load', install);
})();

/* ATXDROP: a private code Martin gives to customers he delivers to by hand in Austin.
   It waives shipping on any address and any shipping option, and the order email says HAND DELIVERY so it isn't shipped.
   It has no percent discount, so it can't be combined with another code in the same order. */
(function () {
  var CODE = 'ATXDROP';
  window._kahoaHandFree = false;
  function zipVal() { return ((document.getElementById('sq-zip') || {}).value || '').trim(); }
  var LABEL = 'Hand delivery by Kahoa (' + CODE + ')';
  function refresh() {
    if (window._kahoaCartCheckoutMode) { try { window._kahoaCartCheckoutCalc = window.kahoaCartCalc(window._kahoaCartCheckoutItems || []); } catch (e) {} }
    else { var z = zipVal(); if (z.length >= 5 && typeof window.kahoaShipRender === 'function') { try { window.kahoaShipRender(z); } catch (e) {} } }
    try { if (typeof window.updateOrderSummary === 'function') window.updateOrderSummary(); } catch (e) {}
    try { var rv = document.getElementById('sq-review'); if (rv && rv.style.display !== 'none') window.proceedToReview(); } catch (e) {}
  }
  function install() {
    var _gs = window.getShipping;
    if (typeof _gs === 'function' && !_gs._kahoaHand) { var g = function (sub, zip) { return window._kahoaHandFree ? 0 : _gs.apply(this, arguments); }; g._kahoaHand = true; window.getShipping = g; }
    var _cf = window.kahoaCalcShippingFlat;
    if (typeof _cf === 'function' && !_cf._kahoaHand) { var f = function () { return window._kahoaHandFree ? { amountCents: 0, serviceName: LABEL, free: true } : _cf.apply(this, arguments); }; f._kahoaHand = true; window.kahoaCalcShippingFlat = f; }
    var _cc = window.kahoaCartCalc;
    if (typeof _cc === 'function' && !_cc._kahoaHand) { var c = function () { var r = _cc.apply(this, arguments); if (window._kahoaHandFree && window._kahoaCartCheckoutMode && r) { r.shipping = 0; r.total = r.subtotal; } return r; }; c._kahoaHand = true; window.kahoaCartCalc = c; }
    var _ac = window.applyCoupon;
    if (typeof _ac === 'function' && !_ac._kahoaHand) {
      var a = function () {
        var inp = document.getElementById('rv-coupon-input'), st = document.getElementById('rv-coupon-status');
        var code = ((inp || {}).value || '').trim().toUpperCase();
        if (code !== CODE) { var was = window._kahoaHandFree; window._kahoaHandFree = false; var r = _ac.apply(this, arguments); if (was) refresh(); return r; }
        var already = window._kahoaHandFree;
        window._kahoaHandFree = true; window._kahoaActiveCoupon = CODE; window._kahoaDiscountRate = 0;
        var dl = document.getElementById('rv-discount-line'); if (dl) dl.style.display = 'none';
        if (st) { st.style.color = '#2a7a3b'; st.textContent = '✓ Free hand delivery'; }
        if (!already) refresh(); // only once, so the review step isn't redrawn in a loop
      };
      a._kahoaHand = true; window.applyCoupon = a;
    }
    ['openSquare', 'kahoaCartCheckout'].forEach(function (n) { var fn = window[n]; if (typeof fn === 'function' && !fn._kahoaHand) { var w = function () { window._kahoaHandFree = false; if (window._kahoaActiveCoupon === CODE) window._kahoaActiveCoupon = null; return fn.apply(this, arguments); }; w._kahoaHand = true; window[n] = w; } });
  }
  if (document.readyState === 'complete') install(); else window.addEventListener('load', install);
})();
