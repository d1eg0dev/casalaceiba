/* ══════════════════════════════════════════════════════════════════════
   CASA LA CEIBA — shared behaviour for every page.
   Configuration (where the form sends) is injected per page as
   window.CEIBA by src/build.py, from src/content.py.
   ══════════════════════════════════════════════════════════════════════ */
(function () {
  'use strict';

  var CFG = window.CEIBA || {};
  var $  = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  /* ── year in the footer ─────────────────────────────────────────── */
  var yr = $('#yr'); if (yr) yr.textContent = new Date().getFullYear();

  /* ── nav: solid on scroll, mobile drawer, sticky CTA ────────────── */
  var nav = $('#nav'), mcta = $('#mcta'), burger = $('#burger');
  function onScroll() {
    var y = window.scrollY;
    var trigger = document.body.classList.contains('has-full-hero') ? window.innerHeight * 0.78 : 60;
    if (nav) nav.classList.toggle('solid', y > trigger);
    if (mcta) mcta.classList.toggle('show', y > 480);
    document.body.classList.toggle('scrolled', y > 60);
  }
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  if (burger) {
    burger.addEventListener('click', function () {
      var open = document.body.classList.toggle('menu-open');
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
      document.body.style.overflow = open ? 'hidden' : '';
    });
    $$('#drawer a').forEach(function (a) {
      a.addEventListener('click', function () {
        document.body.classList.remove('menu-open');
        document.body.style.overflow = '';
        burger.setAttribute('aria-expanded', 'false');
      });
    });
  }

  /* ── reveal on scroll, with a safety net ────────────────────────── */
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
      });
    }, { threshold: 0.1, rootMargin: '0px 0px -6% 0px' });
    $$('.rv').forEach(function (el) { io.observe(el); });
    setTimeout(function () {
      $$('.rv:not(.in)').forEach(function (el) {
        if (el.getBoundingClientRect().top < window.innerHeight) el.classList.add('in');
      });
    }, 2500);
  } else {
    $$('.rv').forEach(function (el) { el.classList.add('in'); });
  }
  window.addEventListener('beforeprint', function () {
    $$('.rv').forEach(function (el) { el.classList.add('in'); });
  });

  /* ── horizontal rails ───────────────────────────────────────────── */
  $$('[data-rail]').forEach(function (rail) {
    var id = rail.getAttribute('data-rail');
    var prev = $('[data-rail-prev="' + id + '"]');
    var next = $('[data-rail-next="' + id + '"]');
    if (next) next.addEventListener('click', function () { rail.scrollBy({ left: rail.clientWidth * 0.75, behavior: 'smooth' }); });
    if (prev) prev.addEventListener('click', function () { rail.scrollBy({ left: -rail.clientWidth * 0.75, behavior: 'smooth' }); });
  });

  /* ── lightbox for any [data-lb] gallery ─────────────────────────── */
  var lb = $('#lb');
  if (lb) {
    var lbImg = $('#lbImg'), lbCap = $('#lbCap');
    var shots = $$('[data-lb]');
    var at = 0;
    function open(i) {
      at = (i + shots.length) % shots.length;
      var el = shots[at];
      lbImg.src = el.getAttribute('data-lb');
      lbImg.alt = el.getAttribute('data-lb-cap') || '';
      if (lbCap) lbCap.textContent = el.getAttribute('data-lb-cap') || '';
      lb.classList.add('open');
      document.body.style.overflow = 'hidden';
    }
    function close() { lb.classList.remove('open'); document.body.style.overflow = ''; }
    shots.forEach(function (el, i) {
      el.addEventListener('click', function (e) { e.preventDefault(); open(i); });
    });
    var x = $('#lbX'), n = $('#lbNext'), p = $('#lbPrev');
    if (x) x.addEventListener('click', close);
    if (n) n.addEventListener('click', function (e) { e.stopPropagation(); open(at + 1); });
    if (p) p.addEventListener('click', function (e) { e.stopPropagation(); open(at - 1); });
    lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
    document.addEventListener('keydown', function (e) {
      if (!lb.classList.contains('open')) return;
      if (e.key === 'Escape') close();
      if (e.key === 'ArrowRight') open(at + 1);
      if (e.key === 'ArrowLeft') open(at - 1);
    });
  }

  /* ── toast ──────────────────────────────────────────────────────── */
  var toastTimer;
  function toast(msg) {
    var t = $('#toast'); if (!t) return;
    t.textContent = msg; t.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.classList.remove('show'); }, 5200);
  }

  /* ── guest / bedroom selects ────────────────────────────────────── */
  function fill(sel, min, max, def, word) {
    var el = $(sel); if (!el) return;
    el.innerHTML = '';
    for (var i = min; i <= max; i++) {
      var o = document.createElement('option');
      o.value = i;
      o.textContent = i + ' ' + word + (i === 1 ? '' : 's');
      if (i === def) o.selected = true;
      el.appendChild(o);
    }
  }
  fill('#bkGuests', 1, CFG.maxGuests, 8, 'guest');
  fill('#fGuests', 1, CFG.maxGuests, 8, 'guest');
  fill('#bkRooms', CFG.minBedrooms, CFG.maxBedrooms, 4, 'bedroom');
  fill('#fRooms', CFG.minBedrooms, CFG.maxBedrooms, 4, 'bedroom');

  /* ── dates: never in the past, departure after arrival ──────────── */
  var today = new Date().toISOString().split('T')[0];
  ['#bkIn', '#bkOut', '#fIn', '#fOut'].forEach(function (s) { var e = $(s); if (e) e.min = today; });
  function linkDates(a, b) {
    var A = $(a), B = $(b); if (!A || !B) return;
    A.addEventListener('change', function () {
      if (!A.value) return;
      var d = new Date(A.value); d.setDate(d.getDate() + 1);
      var iso = d.toISOString().split('T')[0];
      B.min = iso;
      if (B.value && B.value <= A.value) B.value = iso;
    });
  }
  linkDates('#bkIn', '#bkOut');
  linkDates('#fIn', '#fOut');

  /* ── the booking bar carries its values to the inquiry page ─────── */
  var bk = $('#bkForm');
  if (bk) {
    bk.addEventListener('submit', function (e) {
      e.preventDefault();
      var q = {
        arrival: ($('#bkIn') || {}).value || '',
        departure: ($('#bkOut') || {}).value || '',
        guests: ($('#bkGuests') || {}).value || '',
        bedrooms: ($('#bkRooms') || {}).value || ''
      };
      if ($('#inqForm')) {           // already on the inquiry page
        applyQuery(q);
        var target = document.getElementById('form');
        if (target) target.scrollIntoView({ behavior: 'smooth' });
        setTimeout(function () { var n = $('#fName'); if (n) n.focus(); }, 650);
      } else {
        var parts = [];
        Object.keys(q).forEach(function (k) { if (q[k]) parts.push(k + '=' + encodeURIComponent(q[k])); });
        var base = (typeof CFG.base === 'string') ? CFG.base : '';
        window.location.href = base + 'inquire/' + (parts.length ? '?' + parts.join('&') : '');
      }
    });
  }

  /* ── inquiry helpers (declared up front so anything may call them) ── */
  function val(id) { var e = $(id); return e ? e.value.trim() : ''; }

  function nights() {
    var a = val('#fIn'), b = val('#fOut');
    if (!a || !b) return '';
    var n = Math.round((new Date(b) - new Date(a)) / 86400000);
    return n > 0 ? String(n) : '';
  }

  function showNights() {
    var el = $('#nightsNote'); if (!el) return;
    var n = nights();
    el.textContent = n
      ? n + (n === '1' ? ' night' : ' nights') + ' — minimum three nights, eight between 20 Dec and 10 Jan.'
      : '';
  }

  function summary() {
    var n = nights();
    return [
      'Casa La Ceiba — availability inquiry', '',
      'Name: ' + (val('#fName') || '—'),
      'Email: ' + (val('#fEmail') || '—'),
      'Phone: ' + (val('#fPhone') || '—'),
      'Country: ' + (val('#fCountry') || '—'),
      'Arrival: ' + (val('#fIn') || '—'),
      'Departure: ' + (val('#fOut') || '—') + (n ? ' (' + n + ' nights)' : ''),
      'Guests: ' + val('#fGuests'),
      'Bedrooms: ' + val('#fRooms'), '',
      val('#fMsg')
    ].join('\n');
  }

  function refreshWa() {
    var w = $('#waBtn'); if (!w) return;
    w.href = 'https://wa.me/' + CFG.whatsapp + '?text=' + encodeURIComponent(summary());
  }

  function applyQuery(q) {
    if (q.arrival && $('#fIn')) $('#fIn').value = q.arrival;
    if (q.departure && $('#fOut')) $('#fOut').value = q.departure;
    if (q.guests && $('#fGuests')) $('#fGuests').value = q.guests;
    if (q.bedrooms && $('#fRooms')) $('#fRooms').value = q.bedrooms;
    if (q.suite && $('#fMsg') && !$('#fMsg').value) {
      $('#fMsg').value = 'I am interested in the ' + q.suite + ' suite.';
    }
    refreshWa(); showNights();
  }

  /* ── the inquiry form ───────────────────────────────────────────── */
  var form = $('#inqForm');
  if (form) {
    /* pick up ?arrival=…&guests=… from the booking bar or a suite page */
    var usp = new URLSearchParams(window.location.search);
    applyQuery({
      arrival: usp.get('arrival'), departure: usp.get('departure'),
      guests: usp.get('guests'), bedrooms: usp.get('bedrooms'), suite: usp.get('suite')
    });

    $$('#inqForm input, #inqForm select, #inqForm textarea').forEach(function (el) {
      el.addEventListener('input', function () {
        var f = el.closest('.field'); if (f) f.classList.remove('error');
        refreshWa(); showNights();
      });
      el.addEventListener('change', function () { refreshWa(); showNights(); });
    });

    function mailFallback(note) {
      window.location.href = 'mailto:' + CFG.email
        + '?subject=' + encodeURIComponent('Availability inquiry — Casa La Ceiba')
        + '&body=' + encodeURIComponent(summary());
      toast(note);
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();

      var ok = true;
      function bad(sel) { $(sel).closest('.field').classList.add('error'); ok = false; }
      if (val('#fName').length < 2) bad('#fName');
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(val('#fEmail'))) bad('#fEmail');
      if (!val('#fIn')) bad('#fIn');
      if (!val('#fOut') || val('#fOut') <= val('#fIn')) bad('#fOut');
      if (!ok) {
        toast('Please check the highlighted fields.');
        var first = $('.field.error input'); if (first) first.focus();
        return;
      }

      if ($('#company') && $('#company').value) return;   // honeypot

      var btn = form.querySelector('button[type=submit]');
      var label = btn.textContent;

      if (!CFG.web3formsKey && !CFG.endpoint) {
        mailFallback('Opening your email app with the inquiry ready to send.');
        return;
      }

      btn.textContent = 'Sending…'; btn.disabled = true;

      var req;
      if (CFG.web3formsKey) {
        req = fetch('https://api.web3forms.com/submit', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
          body: JSON.stringify({
            access_key: CFG.web3formsKey,
            subject: 'Casa La Ceiba — inquiry from ' + (val('#fName') || 'a guest'),
            from_name: 'Casa La Ceiba website',
            name: val('#fName'), email: val('#fEmail'), phone: val('#fPhone'),
            country: val('#fCountry'), arrival: val('#fIn'), departure: val('#fOut'),
            nights: nights(), guests: val('#fGuests'), bedrooms: val('#fRooms'),
            message: val('#fMsg'), replyto: val('#fEmail')
          })
        });
      } else {
        req = fetch(CFG.endpoint, {
          method: 'POST', headers: { Accept: 'application/json' }, body: new FormData(form)
        });
      }

      req.then(function (res) {
        return res.json().catch(function () { return {}; }).then(function (d) {
          if (!res.ok || d.success === false) throw new Error(d.message || res.status);
          form.reset();
          fill('#fGuests', 1, CFG.maxGuests, 8, 'guest');
          fill('#fRooms', CFG.minBedrooms, CFG.maxBedrooms, 4, 'bedroom');
          refreshWa(); showNights();
          toast('Thank you — we will be in touch within 24 hours.');
        });
      }).catch(function () {
        mailFallback('We could not send it from here — opening your email app instead.');
      }).then(function () {
        btn.textContent = label; btn.disabled = false;
      });
    });
  }
})();
