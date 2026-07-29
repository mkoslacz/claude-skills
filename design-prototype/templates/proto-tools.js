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

  function makeEl(tag, className, value) {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (value != null) el.textContent = String(value);
    return el;
  }

  function sheetMessage(sheet, message) {
    sheet.textContent = '';
    sheet.appendChild(makeEl('p', 'pt-sheet-message', message));
  }

  /* Keep an entry's own URL parameters (a use case's state, for example) and
     add only carried panel parameters it did not already specify. */
  function withCarryQS(href, carried) {
    const raw = String(href || '');
    if (!carried) return raw;
    const hashAt = raw.indexOf('#');
    const beforeHash = hashAt === -1 ? raw : raw.slice(0, hashAt);
    const hash = hashAt === -1 ? '' : raw.slice(hashAt);
    const queryAt = beforeHash.indexOf('?');
    const path = queryAt === -1 ? beforeHash : beforeHash.slice(0, queryAt);
    const query = new URLSearchParams(queryAt === -1 ? '' : beforeHash.slice(queryAt + 1));
    new URLSearchParams(String(carried).replace(/^\?/, '')).forEach((value, key) => {
      if (!query.has(key)) query.set(key, value);
    });
    const serialized = query.toString();
    return path + (serialized ? '?' + serialized : '') + hash;
  }

  /* Generated deep links must open the interactive page even if an old file
     accidentally contained the export-only flag. */
  function withoutQueryParam(href, key) {
    const raw = String(href || '');
    const hashAt = raw.indexOf('#');
    const beforeHash = hashAt === -1 ? raw : raw.slice(0, hashAt);
    const hash = hashAt === -1 ? '' : raw.slice(hashAt);
    const queryAt = beforeHash.indexOf('?');
    if (queryAt === -1) return raw;
    const path = beforeHash.slice(0, queryAt);
    const query = new URLSearchParams(beforeHash.slice(queryAt + 1));
    query.delete(key);
    const serialized = query.toString();
    return path + (serialized ? '?' + serialized : '') + hash;
  }

  function sheetConfig(value, defaults) {
    if (typeof value === 'string') return Object.assign({}, defaults, { src: value });
    if (value === true) return Object.assign({}, defaults);
    if (value && typeof value === 'object' && !Array.isArray(value)) {
      return Object.assign({}, defaults, value, { src: value.src || defaults.src });
    }
    return null;
  }

  function init(cfg) {
    cfg = cfg || {};
    const switches = (cfg.switches || []).filter(s => !s.when || s.when());
    const changelog = sheetConfig(cfg.changelog, {
      src: 'changelog.json',
      label: cfg.labels && cfg.labels.changelog || 'Changelog',
    });
    const usecases = sheetConfig(cfg.usecases, {
      src: 'usecases.built.json',
      label: cfg.labels && cfg.labels.usecases || 'Use cases',
      docs: 'docs/usecases.md',
    });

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

    html += '<div class="pt-sheets"></div>';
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

    const sheets = $('.pt-sheets', box);
    let sheetNumber = 0;

    /* One lazy fetch-and-render path serves every panel sheet. Renderers are
       deliberately data-specific; loading, failure handling and toggling are not. */
    function addContentSheet(options) {
      const sheetRow = makeEl('div', 'pt-row pt-sheet-row');
      const toggle = makeEl('button', 'pt-sheet-toggle', options.title);
      const sheet = makeEl('section', 'pt-sheet');
      const sheetId = 'pt-sheet-' + (++sheetNumber);
      let requested = false;

      toggle.type = 'button';
      toggle.setAttribute('aria-expanded', 'false');
      toggle.setAttribute('aria-controls', sheetId);
      sheet.id = sheetId;
      sheet.hidden = true;
      sheetRow.appendChild(toggle);
      sheetRow.appendChild(sheet);
      sheets.appendChild(sheetRow);

      toggle.onclick = () => {
        const opening = sheet.hidden;
        sheet.hidden = !opening;
        toggle.setAttribute('aria-expanded', String(opening));
        if (!opening || requested) return;

        requested = true;
        if (location.protocol === 'file:') {
          sheetMessage(sheet, 'This sheet needs the published URL.');
          return;
        }
        if (typeof global.fetch !== 'function') {
          sheetMessage(sheet, 'This browser cannot load this sheet.');
          return;
        }

        sheetMessage(sheet, 'Loading…');
        global.fetch(options.src)
          .then(response => {
            if (response && response.ok === false) throw new Error('HTTP ' + response.status);
            return response.json();
          })
          .then(data => {
            try {
              options.render(sheet, data);
            } catch (error) {
              sheetMessage(sheet, 'This sheet could not be read.');
            }
          })
          .catch(() => sheetMessage(sheet, 'This sheet could not be loaded.'));
      };
    }

    function orderedEntries(entries) {
      return entries.map((entry, index) => ({ entry: entry || {}, index: index })).sort((a, b) => {
        const aTime = Date.parse(a.entry.date || '');
        const bTime = Date.parse(b.entry.date || '');
        const aValid = Number.isFinite(aTime);
        const bValid = Number.isFinite(bTime);
        if (aValid && bValid && aTime !== bTime) return bTime - aTime;
        if (aValid !== bValid) return aValid ? -1 : 1;
        return a.index - b.index;
      }).map(item => item.entry);
    }

    function renderChangelog(sheet, data) {
      const entries = data && Array.isArray(data.entries) ? data.entries : null;
      if (!entries) {
        sheetMessage(sheet, 'This changelog file is invalid.');
        return;
      }

      const parsedLimit = Number(changelog.limit);
      const limit = Number.isFinite(parsedLimit) && parsedLimit > 0 ? Math.floor(parsedLimit) : entries.length;
      const visible = orderedEntries(entries).slice(0, limit);
      sheet.textContent = '';
      if (!visible.length) {
        sheet.appendChild(makeEl('p', 'pt-sheet-message', 'No changelog entries yet.'));
        return;
      }

      const hasRounds = visible.some(entry => entry.round);
      let previousRound;
      visible.forEach(entry => {
        const round = entry.round || 'Unreleased';
        if (hasRounds && round !== previousRound) {
          sheet.appendChild(makeEl('h3', 'pt-sheet-heading', round));
          previousRound = round;
        }

        const item = makeEl('article', 'pt-change');
        const meta = makeEl('div', 'pt-change-meta');
        meta.appendChild(document.createTextNode(entry.date || 'Unknown date'));
        meta.appendChild(document.createTextNode(' · '));
        meta.appendChild(document.createTextNode(entry.subject || 'Untitled commit'));
        meta.appendChild(document.createTextNode(' · '));
        const short = entry.short || (entry.sha ? String(entry.sha).slice(0, 7) : 'commit');
        if (entry.url) {
          const commit = makeEl('a', 'pt-commit', short);
          commit.href = entry.url;
          commit.target = '_blank';
          commit.rel = 'noreferrer';
          meta.appendChild(commit);
        } else {
          meta.appendChild(makeEl('span', 'pt-commit', short));
        }
        item.appendChild(meta);

        const screens = Array.isArray(entry.screens) ? entry.screens : [];
        if (screens.length) {
          const screenList = makeEl('div', 'pt-sheet-links');
          screenList.appendChild(document.createTextNode('Screens: '));
          let rendered = 0;
          screens.forEach(screen => {
            const label = typeof screen === 'string' ? screen : screen && (screen.screen || screen.label);
            const href = typeof screen === 'string' ? screen : screen && (screen.href || screen.screen);
            if (!label || !href) return;
            if (rendered++) screenList.appendChild(document.createTextNode(', '));
            const link = makeEl('a', '', label);
            link.href = withCarryQS(href, carryQS(cfg.carry));
            screenList.appendChild(link);
          });
          if (screenList.childNodes.length > 1) item.appendChild(screenList);
        }
        sheet.appendChild(item);
      });
    }

    function stateOptionLine(axis, option, value, fallbackLabel) {
      const line = makeEl('div', 'pt-state-doc');
      const name = option && option.label || fallbackLabel || value;
      line.appendChild(makeEl('strong', '', axis + ' · ' + name + ': '));
      line.appendChild(document.createTextNode(option && option.doc || 'No documentation supplied.'));
      return line;
    }

    function renderStateDocs(states, sheet) {
      const declared = states && typeof states === 'object' ? states : {};
      const bound = new Set();
      switches.forEach((sw, index) => {
        const state = declared[sw.key];
        if (!state || !state.options) return;
        bound.add(sw.key);
        const segment = $('.pt-sw[data-sw="' + index + '"]', box);
        const switchRow = segment && segment.parentNode;
        if (!switchRow) return;
        let docs = $('.pt-state-docs', switchRow);
        if (!docs) {
          docs = makeEl('div', 'pt-state-docs');
          switchRow.appendChild(docs);
        }
        docs.textContent = '';
        sw.options.forEach(([value, label]) => {
          const option = state.options[value];
          if (option && option.doc) docs.appendChild(stateOptionLine(state.label || sw.label || sw.key, option, value, label));
        });
        if (!docs.childNodes.length) docs.remove();
      });

      const unbound = Object.keys(declared).filter(key => !bound.has(key));
      if (!unbound.length) return;
      const reference = makeEl('div', 'pt-state-reference');
      reference.appendChild(makeEl('h3', 'pt-sheet-heading', 'State reference'));
      unbound.forEach(key => {
        const state = declared[key] || {};
        const section = makeEl('div', 'pt-state-reference-item');
        section.appendChild(makeEl('strong', '', state.label || key));
        if (state.doc) section.appendChild(makeEl('p', '', state.doc));
        Object.keys(state.options || {}).forEach(value => {
          const option = state.options[value] || {};
          section.appendChild(stateOptionLine(state.label || key, option, value));
        });
        reference.appendChild(section);
      });
      sheet.appendChild(reference);
    }

    function renderUsecases(sheet, data) {
      const items = data && Array.isArray(data.usecases) ? data.usecases : null;
      if (!items) {
        sheetMessage(sheet, 'This use-case file is invalid.');
        return;
      }

      sheet.textContent = '';
      if (!items.length) sheet.appendChild(makeEl('p', 'pt-sheet-message', 'No use cases yet.'));
      items.forEach(usecase => {
        const item = makeEl('article', 'pt-usecase');
        const title = makeEl('h3', 'pt-usecase-title');
        title.appendChild(makeEl('span', 'pt-usecase-id', usecase.id || 'Use case'));
        title.appendChild(document.createTextNode(' · ' + (usecase.name || 'Untitled use case')));
        item.appendChild(title);

        const state = usecase.state && typeof usecase.state === 'object' ? usecase.state : {};
        const stateLine = Object.keys(state).map(key => {
          const definition = data.states && data.states[key];
          const option = definition && definition.options && definition.options[state[key]];
          return (definition && definition.label || key) + ': ' + (option && option.label || state[key]);
        }).join(' · ');
        if (stateLine) item.appendChild(makeEl('p', 'pt-usecase-state', stateLine));

        const deepLink = withoutQueryParam(usecase.deepLink || '', 'nopanel');
        if (deepLink) {
          const open = makeEl('a', 'pt-usecase-open', 'Open this state');
          open.href = deepLink;
          item.appendChild(open);
        }

        const screens = Array.isArray(usecase.screens) ? usecase.screens : [];
        if (screens.length) {
          const screenList = makeEl('div', 'pt-sheet-links');
          screenList.appendChild(document.createTextNode('Screens: '));
          let rendered = 0;
          screens.forEach(screen => {
            const label = typeof screen === 'string' ? screen : screen && (screen.screen || screen.label);
            const href = typeof screen === 'string' ? screen : screen && (screen.deepLink || screen.href || screen.screen);
            if (!label || !href) return;
            if (rendered++) screenList.appendChild(document.createTextNode(', '));
            const link = makeEl('a', '', label + (screen && screen.viewport ? ' (' + screen.viewport + ')' : ''));
            link.href = withoutQueryParam(href, 'nopanel');
            screenList.appendChild(link);
          });
          if (rendered) item.appendChild(screenList);
        }

        if (usecase.story || (Array.isArray(usecase.rules) && usecase.rules.length)) {
          const details = makeEl('details', 'pt-usecase-notes');
          details.appendChild(makeEl('summary', '', 'Story and rules'));
          if (usecase.story) details.appendChild(makeEl('p', '', usecase.story));
          if (Array.isArray(usecase.rules) && usecase.rules.length) {
            const rules = makeEl('ul', 'pt-usecase-rules');
            usecase.rules.forEach(rule => rules.appendChild(makeEl('li', '', rule)));
            details.appendChild(rules);
          }
          item.appendChild(details);
        }
        sheet.appendChild(item);
      });

      const docs = makeEl('a', 'pt-usecase-docs', 'Read developer use-case documentation');
      docs.href = withoutQueryParam(usecases.docs || 'docs/usecases.md', 'nopanel');
      sheet.appendChild(docs);
      renderStateDocs(data.states, sheet);
    }

    if (changelog) addContentSheet({ src: changelog.src, title: changelog.label, render: renderChangelog });
    if (usecases) addContentSheet({ src: usecases.src, title: usecases.label, render: renderUsecases });
  }

  global.protoTools = { init: init, carryQS: carryQS };
})(window);
