(function () {
  'use strict';
  var form = document.querySelector('form.sv');
  if (!form) return;
  var done = document.querySelector('.done');
  var msg = form.querySelector('.msg');
  var btn = form.querySelector('.send');
  var t0 = Date.now();
  var sending = false;
  var sent = false;
  var FAIL = 'うまく送れませんでした。時間をおいて、もう一度お試しください。';
  var EMPTY = 'いずれか1つ以上、ご記入ください。';

  // 「その他」を選んだときだけ、記入欄を出す
  Array.prototype.forEach.call(form.querySelectorAll('fieldset'), function (fs) {
    var oth = fs.querySelector('.oth');
    if (!oth) return;
    function sync() {
      var on = false, key = oth.getAttribute('data-on') || 'その他';
      Array.prototype.forEach.call(fs.querySelectorAll('input[type="radio"],input[type="checkbox"]'), function (i) { if (i.value === key && i.checked) on = true; });
      oth.hidden = !on;
    }
    fs.addEventListener('change', function (ev) {
      sync();
      if (!oth.hidden && ev.target && ev.target.value === (oth.getAttribute('data-on') || 'その他') && ev.target.checked) oth.focus();
    });
  });

  function show(text) { msg.textContent = text; msg.hidden = false; }
  function val(n) { var el = form.elements[n]; return el ? String(el.value || '') : ''; }
  function checked(n) {
    var r = form.querySelector('input[name="' + n + '"]:checked');
    return r ? r.value : '';
  }

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    if (sending || sent) return;
    msg.hidden = true;
    var q2 = Array.prototype.map.call(form.querySelectorAll('input[name="q2"]:checked'), function (i) { return i.value; });
    var p = {
      book: form.getAttribute('data-book'),
      q1: checked('q1'), q1o: val('q1o'),
      q2: q2, q2o: val('q2o'),
      q3: checked('q3'),
      q6: checked('q6'), q6o: val('q6o'),
      q4: val('q4'), q5: val('q5'),
      website: val('website'),
      t: Date.now() - t0
    };
    if (!p.q1 && !p.q2.length && !p.q3 && !p.q6 && !p.q4.trim() && !p.q5.trim()) { show(EMPTY); return; }

    sending = true;
    btn.disabled = true;
    btn.setAttribute('aria-busy', 'true');
    var ctl = ('AbortController' in window) ? new AbortController() : null;
    var timer = ctl ? setTimeout(function () { ctl.abort(); }, 20000) : null;

    // Content-Type を text/plain にして、事前確認(プリフライト)の通信を避ける
    fetch(form.getAttribute('data-endpoint'), {
      method: 'POST',
      headers: { 'Content-Type': 'text/plain;charset=utf-8' },
      body: JSON.stringify(p),
      redirect: 'follow',
      credentials: 'omit',
      referrerPolicy: 'no-referrer',
      signal: ctl ? ctl.signal : undefined
    }).then(function (r) { return r.json(); }).then(function (j) {
      if (j && j.ok === true) {
        form.hidden = true;
        sent = true;
        Array.prototype.forEach.call(document.querySelectorAll('.askhead'), function (el) { el.hidden = true; });
        done.hidden = false;
        done.setAttribute('tabindex', '-1');
        try { done.scrollIntoView({ block: 'center', behavior: 'smooth' }); } catch (x) { done.scrollIntoView(); }
        done.focus({ preventScroll: true });
        return;
      }
      if (j && j.error === 'empty') { show(EMPTY); } else { show(FAIL); }
    }).catch(function () {
      show(FAIL);
    }).then(function () {
      if (timer) clearTimeout(timer);
      sending = false;
      if (!sent) { btn.disabled = false; btn.removeAttribute('aria-busy'); }
    });
  });
})();
