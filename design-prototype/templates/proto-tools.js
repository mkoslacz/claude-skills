/* ============================================================
   Prototype · settings — the floating demo panel
   ------------------------------------------------------------
   Demo switches never belong in the product UI. A language toggle
   a real user would never see, a "signed in / signed out" flip, a
   fake inventory dial: put them in the page and every reviewer
   reads them as a feature proposal. They live here instead.

   Three rules this file exists to enforce:
     1. Every switch is also a URL param, so any state is linkable
        and the Figma export can capture it without a click.
     2. ?nopanel=1 is export mode — the panel is never built,
        body[data-export="1"] lets fixed bars join the normal flow.
     3. A switch sets body[data-<key>="<value>"] and nothing else.
        CSS reacts. Only switches that need real logic take onChange.

   Usage (after the page's own script, before </body>):

     protoTools.init({
       title: 'Prototype · settings',
       carry: ['q', 'from', 'to'],              // query keys carried across panel links
       view:  { current: 'desktop', desktop: location.pathname, mobile: 'm-home.html' },
       switches: [
         { key: 'auth', label: 'Account', persist: true, default: 'out',
           options: [['out', 'Guest'], ['in', 'Member']] },
         { key: 'density', label: 'Card view', default: 'a',
           when: () => document.body.dataset.page === 'listing',
           options: [['a', 'Detailed'], ['b', 'Compact'], ['c', 'Summary']] },
         { key: 'inv', label: 'Demo inventory', default: 'many',
           options: [['many', 'Many'], ['some', 'Some'], ['few', 'Few']],
           onChange: v => renderResults(v) },
       ],
     });

   Language rows are discovered from `.langswitch a` in the page if you
   do not pass `lang` explicitly, so the same call works on every screen.
   ============================================================ */
(function (global) {
  'use strict';

  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const qp = new URLSearchParams(location.search);
  const EXPORT = qp.has('nopanel');

  /* keys carried from page to page so switching language or view keeps the demo state */
  function carryQS(keys) {
    const out = new URLSearchParams();
    (keys || []).forEach(k => { const v = qp.get(k); if (v != null) out.set(k, v); });
    const s = out.toString();
    return s ? '?' + s : '';
  }

  /* a switch's value: URL wins (export/deep-link), then localStorage, then default.
     In export mode localStorage is skipped entirely — an export must be a pure
     function of the URL, or a click made an hour ago leaks into the Figma frames. */
  function initialValue(sw) {
    if (qp.get(sw.key)) return qp.get(sw.key);
    if (sw.persist && !EXPORT) {
      try { const v = localStorage.getItem('proto:' + sw.key); if (v) return v; } catch (e) { }
    }
    return sw.default != null ? sw.default : (sw.options[0] && sw.options[0][0]);
  }

  function apply(sw, value, fire) {
    document.body.dataset[sw.key] = value;
    if (sw.persist) { try { localStorage.setItem('proto:' + sw.key, value); } catch (e) { } }
    if (fire && sw.onChange) sw.onChange(value);
  }

  function langFromPage() {
    const ls = $('.langswitch');
    if (!ls) return null;
    const options = $$('a', ls).map(a => ({
      code: (a.dataset.lang || a.textContent.trim()).toLowerCase(),
      label: a.textContent.trim(),
      href: a.getAttribute('href'),
      on: a.classList.contains('on'),
    }));
    return options.length > 1 ? { options } : null;
  }

  function init(cfg) {
    cfg = cfg || {};
    const switches = (cfg.switches || []).filter(s => !s.when || s.when());

    /* every switch is settable from the URL, panel or no panel */
    switches.forEach(sw => apply(sw, initialValue(sw), false));

    /* ---- export mode: no panel, defaults applied, fixed bars join the flow ---- */
    if (qp.get('nopanel')) {
      document.body.dataset.export = '1';
      switches.forEach(sw => { if (sw.onChange) sw.onChange(document.body.dataset[sw.key]); });
      return;
    }

    switches.forEach(sw => { if (sw.onChange) sw.onChange(document.body.dataset[sw.key]); });

    const qs = carryQS(cfg.carry);
    const box = document.createElement('div');
    box.className = 'proto-tools' + (cfg.raised ? ' up' : '');
    const seg = (cls, items, attrs) => '<div class="pt-seg ' + cls + '" ' + (attrs || '') + '>' + items + '</div>';
    const btn = (attrs, label, on) => '<span class="pt-b' + (on ? ' on' : '') + '" ' + attrs + '>' + label + '</span>';
    const lnk = (href, label, on) => '<a class="pt-b' + (on ? ' on' : '') + '" href="' + href + qs + '">' + label + '</a>';
    const row = (label, inner) => '<div class="pt-row"><span class="pt-lbl">' + label + '</span>' + inner + '</div>';

    let html = '<div class="pt-h">' + (cfg.title || 'Prototype · settings') + '</div>';

    /* ---- language: explicit config, else discovered from the page's own switcher ---- */
    const lang = cfg.lang || langFromPage();
    if (lang && lang.options.length > 1) {
      const cur = lang.current || (lang.options.find(o => o.on) || {}).code;
      html += row(cfg.labels && cfg.labels.language || 'Language',
        seg('pt-lang', lang.options.map(o => lnk(o.href, o.label, o.code === cur || o.on)).join('')));
    }

    /* ---- desktop ↔ mobile: on a wide screen there is no other way to reach the
           phone screens, and the reviewer must be able to get back ---- */
    if (cfg.view && cfg.view.desktop && cfg.view.mobile) {
      const onDesktop = (cfg.view.current || 'desktop') === 'desktop';
      html += row(cfg.labels && cfg.labels.view || 'View', seg('pt-view',
        (onDesktop ? btn('data-view="desktop"', 'Desktop', true) : lnk(cfg.view.desktop, 'Desktop', false)) +
        (onDesktop ? lnk(cfg.view.mobile, cfg.labels && cfg.labels.mobile || 'Mobile', false)
                   : btn('data-view="mobile"', cfg.labels && cfg.labels.mobile || 'Mobile', true))));
    }

    /* ---- the rest: one segmented control per switch ---- */
    switches.forEach((sw, i) => {
      html += row(sw.label, seg('pt-sw',
        sw.options.map(([v, label]) => btn('data-v="' + v + '" title="' + label + '"',
          sw.short ? String(v).toUpperCase() : label, document.body.dataset[sw.key] === String(v))).join(''),
        'data-sw="' + i + '"'));
    });

    html += '<span class="pt-min" role="button" aria-label="Collapse">–</span>';
    box.innerHTML = html;
    document.body.appendChild(box);

    $$('.pt-sw', box).forEach(segEl => {
      const sw = switches[+segEl.dataset.sw];
      $$('.pt-b', segEl).forEach(b => b.onclick = () => {
        apply(sw, b.dataset.v, true);
        $$('.pt-b', segEl).forEach(x => x.classList.toggle('on', x === b));
      });
    });
    $('.pt-min', box).onclick = () => box.classList.toggle('mini');
  }

  global.protoTools = { init: init, carryQS: carryQS };
})(window);
