/* ============================================================
   Prototype · stakeholder comments
   ------------------------------------------------------------
   This is deliberately a second, opt-in IIFE beside proto-tools.
   Publish comments.config.json and comments.config.schema.json, then load
   proto-tools.js and this file after protoTools.init(...). A prototype with no
   config keeps behaving
   as a plain, file://-openable static page.

   The browser store deliberately exposes a small operations surface:
   list, subscribe, add, reply and resolve. Complete deletion stays behind
   the layer's owner capability instead of becoming a caller-supplied role.
   implementation; replacing createFirebaseClient is the swap seam.
   ============================================================ */
(function (global) {
  'use strict';

  const qp = new URLSearchParams(location.search);
  const EXPORT = qp.has('nopanel');
  const FIREBASE_CDN = 'https://www.gstatic.com/firebasejs/10.12.2/';
  const COMMENTS_CONFIG_FILE = 'comments.config.json';
  const COMMENTS_CONFIG_SCHEMA_FILE = 'comments.config.schema.json';
  const THREAD_PAGE_SIZE = 50;
  const DETAIL_CONCURRENCY = 4;
  const DELETE_BATCH_SIZE = 400;
  const ANCHOR_FIELDS = Object.freeze([
    'page',
    'viewport',
    'lang',
    'state',
    'selector',
    'selectorKind',
    'rx',
    'ry',
    'label',
    'text',
  ]);
  const ANCHOR_LIMITS = Object.freeze({
    label: 240,
    lang: 35,
    page: 512,
    selector: 1024,
    stateEntries: 32,
    stateKey: 64,
    stateValue: 512,
    text: 4000,
  });
  const STORE_PRIVATE = new WeakMap();
  let activeScreenLayer = null;
  let screenInitGeneration = 0;
  const $ = (selector, root) => (root || document).querySelector(selector);
  const $$ = (selector, root) => Array.from((root || document).querySelectorAll(selector));

  function note(message) {
    // A single, quiet line is intentional: absent configuration is normal.
    if (global.console && global.console.info) global.console.info('[proto-comments] ' + message);
  }

  function text(value) {
    return String(value == null ? '' : value)
      .replace(/\s+/g, ' ')
      .trim();
  }

  function iso(value) {
    if (value && typeof value.toDate === 'function') return value.toDate().toISOString();
    return value || new Date().toISOString();
  }

  function actor(user) {
    return {
      uid: (user && user.uid) || 'unknown',
      name: (user && (user.displayName || user.email)) || 'Unknown reviewer',
      email: (user && user.email) || '',
    };
  }

  function optionBag(input) {
    if (!input) return {};
    // Every recognised key has to be listed here: an option bag naming none of
    // them is read as a bare config object, so a new option added without a
    // line here silently becomes configuration and never reaches the layer.
    if (
      input.config ||
      input.schema ||
      input.store ||
      input.user ||
      input.signIn ||
      input.fetchConfig ||
      input.configUrl ||
      input.schemaUrl ||
      input.createFirebaseClient ||
      input.overview ||
      input.roleLookup ||
      input.confirmDelete
    )
      return input;
    return { config: input };
  }

  function configError(detail) {
    throw new Error('COMMENTS_CONFIG_INVALID: ' + detail);
  }

  function schemaError(detail) {
    throw new Error('COMMENTS_CONFIG_SCHEMA_INVALID: ' + detail);
  }

  function plainObject(value) {
    return value && typeof value === 'object' && !Array.isArray(value);
  }

  function anchorError(detail) {
    throw new Error('COMMENTS_ANCHOR_INVALID: ' + detail);
  }

  function boundedAnchorString(value, field, limit, required) {
    if (typeof value !== 'string') anchorError(field + ' must be a string.');
    const normalized = required ? value.trim() : value;
    if (required && !normalized) anchorError(field + ' must be non-empty.');
    if (normalized.length > limit) anchorError(field + ' exceeds ' + limit + ' characters.');
    return normalized;
  }

  /* The Rules-enforceable core is the exact top-level shape, bounded strings,
     enum values, a bounded map and finite in-range coordinates. Rules cannot
     universally type-check values under dynamic map keys, so this trusted
     boundary deliberately adds the state key/value string contract. */
  function validateCommentAnchor(value) {
    if (!plainObject(value)) anchorError('anchor must be an object.');
    const keys = Object.keys(value);
    if (keys.length !== ANCHOR_FIELDS.length || keys.some(key => ANCHOR_FIELDS.indexOf(key) === -1)) {
      anchorError('anchor must contain exactly the canonical fields.');
    }
    const state = value.state;
    if (!plainObject(state)) anchorError('state must be an object.');
    const stateKeys = Object.keys(state);
    if (stateKeys.length > ANCHOR_LIMITS.stateEntries) anchorError('state has too many entries.');
    const cleanState = {};
    stateKeys.forEach(key => {
      if (!key || key.length > ANCHOR_LIMITS.stateKey) anchorError('state keys must be bounded non-empty strings.');
      cleanState[key] = boundedAnchorString(state[key], 'state.' + key, ANCHOR_LIMITS.stateValue, false);
    });
    if (!Number.isFinite(value.rx) || value.rx < 0 || value.rx > 1) anchorError('rx must be a finite number in 0..1.');
    if (!Number.isFinite(value.ry) || value.ry < 0 || value.ry > 1) anchorError('ry must be a finite number in 0..1.');
    if (['desktop', 'mobile'].indexOf(value.viewport) === -1) anchorError('viewport must be desktop or mobile.');
    if (['data', 'id', 'path'].indexOf(value.selectorKind) === -1) {
      anchorError('selectorKind must be data, id, or path.');
    }
    return {
      page: boundedAnchorString(value.page, 'page', ANCHOR_LIMITS.page, true),
      viewport: value.viewport,
      lang: boundedAnchorString(value.lang, 'lang', ANCHOR_LIMITS.lang, true),
      state: cleanState,
      selector: boundedAnchorString(value.selector, 'selector', ANCHOR_LIMITS.selector, true),
      selectorKind: value.selectorKind,
      rx: value.rx,
      ry: value.ry,
      label: boundedAnchorString(value.label, 'label', ANCHOR_LIMITS.label, true),
      text: boundedAnchorString(value.text, 'text', ANCHOR_LIMITS.text, false),
    };
  }

  function readableAnchorState(anchor) {
    const source = plainObject(anchor && anchor.state) ? anchor.state : {};
    return Object.keys(source).reduce((result, key) => {
      if (typeof source[key] === 'string') result[key] = source[key];
      return result;
    }, {});
  }

  function schemaObject(schema, label) {
    if (!plainObject(schema)) schemaError(label + ' must be an object.');
    return schema;
  }

  function schemaProperties(schema, label) {
    const objectSchema = schemaObject(schema, label);
    if (objectSchema.type !== 'object' || !plainObject(objectSchema.properties)) {
      schemaError(label + ' must declare an object with properties.');
    }
    if (objectSchema.additionalProperties !== false) schemaError(label + ' must reject additional properties.');
    if (objectSchema.required != null && !Array.isArray(objectSchema.required))
      schemaError(label + '.required must be an array.');
    return objectSchema;
  }

  function literalDnsDomain(value, label) {
    if (value !== value.trim()) configError(label + ' must not contain leading or trailing whitespace.');
    if (value.length > 253) configError(label + ' exceeds the DNS name limit.');
    const canonical = value.toLowerCase();
    const labels = canonical.split('.');
    if (labels.some(part => !part || part.length > 63 || !/^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/.test(part))) {
      configError(label + ' must be a literal DNS domain.');
    }
    return canonical;
  }

  function validateConfigValue(value, schema, label) {
    const rule = schemaObject(schema, label + ' schema');
    if (rule.type === 'string') {
      if (typeof value !== 'string') configError(label + ' must be a string.');
      const normalized = value.trim();
      if (rule.minLength && normalized.length < rule.minLength) configError(label + ' must be a non-empty string.');
      if (rule.format === 'literal-dns-domain') return literalDnsDomain(value, label);
      if (rule.format === 'http-url-without-credentials') {
        try {
          const parsed = new URL(normalized);
          if (!['http:', 'https:'].includes(parsed.protocol) || parsed.username || parsed.password) {
            configError(label + ' must be an http(s) URL without credentials.');
          }
        } catch (error) {
          configError(label + ' must be an http(s) URL without credentials.');
        }
      } else if (rule.format != null)
        schemaError(label + ' schema has unsupported format ' + String(rule.format) + '.');
      return normalized;
    }

    if (rule.type === 'array') {
      if (!Array.isArray(value)) configError(label + ' must be an array.');
      if (rule.minItems && value.length < rule.minItems) configError(label + ' must not be empty.');
      const items = value.map((item, index) => validateConfigValue(item, rule.items, label + '[' + index + ']'));
      if (rule.uniqueItems && new Set(items.map(item => JSON.stringify(item))).size !== items.length) {
        configError(label + ' must not contain duplicates.');
      }
      return items;
    }

    if (rule.type === 'object') {
      const objectSchema = schemaProperties(rule, label + ' schema');
      if (!plainObject(value)) configError(label + ' must be an object.');
      const properties = objectSchema.properties;
      Object.keys(value).forEach(key => {
        if (!Object.prototype.hasOwnProperty.call(properties, key)) configError(label + '.' + key + ' is not allowed.');
      });
      const required = new Set(objectSchema.required || []);
      required.forEach(key => {
        if (!Object.prototype.hasOwnProperty.call(properties, key))
          schemaError(label + ' schema requires undeclared ' + key + '.');
      });
      const result = {};
      Object.entries(properties).forEach(([key, propertySchema]) => {
        if (Object.prototype.hasOwnProperty.call(value, key)) {
          result[key] = validateConfigValue(value[key], propertySchema, label + '.' + key);
        } else if (required.has(key)) {
          result[key] = validateConfigValue(undefined, propertySchema, label + '.' + key);
        }
      });
      return result;
    }

    schemaError(label + ' schema has unsupported type ' + String(rule.type) + '.');
  }

  function validateCommentsConfig(value, schema) {
    return validateConfigValue(value, schema, 'comments config');
  }

  async function loadCommentsConfigSchema(options, fetchConfig) {
    if (options.schema != null) return options.schema;
    let response;
    try {
      response = await fetchConfig(options.schemaUrl || COMMENTS_CONFIG_SCHEMA_FILE, { cache: 'no-store' });
    } catch (error) {
      throw new Error('COMMENTS_CONFIG_SCHEMA_UNAVAILABLE: ' + ((error && error.message) || String(error)));
    }
    if (!response || !response.ok) {
      throw new Error('COMMENTS_CONFIG_SCHEMA_UNAVAILABLE: unable to load ' + COMMENTS_CONFIG_SCHEMA_FILE + '.');
    }
    try {
      return await response.json();
    } catch (error) {
      throw new Error('COMMENTS_CONFIG_SCHEMA_INVALID: ' + ((error && error.message) || String(error)));
    }
  }

  async function loadCommentsConfig(options) {
    const fetchConfig = options.fetchConfig || global.fetch;
    if (typeof fetchConfig !== 'function') throw new Error('COMMENTS_CONFIG_UNAVAILABLE: fetch is unavailable.');
    if (options.config != null)
      return validateCommentsConfig(options.config, await loadCommentsConfigSchema(options, fetchConfig));
    let response;
    try {
      response = await fetchConfig(options.configUrl || COMMENTS_CONFIG_FILE, { cache: 'no-store' });
    } catch (error) {
      throw new Error('COMMENTS_CONFIG_UNAVAILABLE: ' + ((error && error.message) || String(error)));
    }
    if (response && response.status === 404) return null;
    if (!response || !response.ok)
      throw new Error('COMMENTS_CONFIG_UNAVAILABLE: unable to load ' + COMMENTS_CONFIG_FILE + '.');
    let config;
    try {
      config = await response.json();
    } catch (error) {
      throw new Error('COMMENTS_CONFIG_INVALID_JSON: ' + ((error && error.message) || String(error)));
    }
    return validateCommentsConfig(config, await loadCommentsConfigSchema(options, fetchConfig));
  }

  function escapeCss(value) {
    if (global.CSS && typeof global.CSS.escape === 'function') return global.CSS.escape(String(value));
    return String(value).replace(/([!"#$%&'()*+,./:;<=>?@[\\\]^`{|}~])/g, '\\$1');
  }

  function fileNameOf(pathname) {
    const name = String(pathname == null ? '' : pathname)
      .split('/')
      .pop();
    return name || 'index.html';
  }

  function pageName() {
    return fileNameOf(location.pathname);
  }

  /* Page identity for a comparison between two resolved URLs. The file name
     alone is not identity — `docs/listing.html` and `/listing.html` share one —
     and the raw pathname is not either, because a prototype served at `/proto/`
     is the same page as `/proto/index.html`. Normalise the directory form to
     the index file pageName() already assumes it serves, then compare paths. */
  function pagePath(url) {
    const pathname = String(url.pathname || '/');
    return pathname.endsWith('/') ? pathname + fileNameOf(pathname) : pathname;
  }

  /* A thread's anchor.page is written by whoever wrote the thread and stored in
     Firestore, so every *read* of it is untrusted input, not just the write in
     anchorFor. Resolve first and then judge, because the check has to see what
     the browser will see: `javascript:`, `data:` and `blob:` survive URL
     construction with their payload intact, `//host` and `\\host` silently
     change origin, and a same-origin URL carrying credentials is a phishing
     surface. Only http(s) can be navigated to, and only on the prototype's own
     origin. */
  const NAVIGABLE_PROTOCOLS = ['http:', 'https:'];

  function httpUrl(reference, base) {
    let url;
    try {
      url = base == null ? new URL(reference) : new URL(reference, base);
    } catch (error) {
      return null;
    }
    if (NAVIGABLE_PROTOCOLS.indexOf(url.protocol) === -1) return null;
    if (url.username || url.password) return null;
    return url;
  }

  function navigableUrl(reference, base) {
    const root = httpUrl(base);
    if (!root) return null;
    const url = httpUrl(reference, root);
    return url && url.origin === root.origin ? url : null;
  }

  /* The page a stored anchor may claim to be on. A refused value reads as the
     page being viewed rather than as a different one: needsRestore would
     otherwise stay true forever and openThread would assign in a loop. The
     falsy guard mirrors deepLink's own `anchor.page || pageName()`, so a thread
     stored without a page resolves to the same page in both. */
  function safePageName(page, base) {
    const url = page ? navigableUrl(page, base) : null;
    return url ? fileNameOf(url.pathname) : pageName();
  }

  /* The same judgement at the granularity belongsToThisPage renders by. The
     navigate-or-not decision has to agree with the render decision, or a thread
     anchored to `docs/listing.html` draws no pin on `/listing.html` (correct)
     and yet opening it from the overview refuses to navigate there (wrong) —
     the reviewer lands on the wrong file with the address bar rewritten to the
     right one. A refused or absent value still reads as the page being viewed,
     so openThread cannot assign in a loop. */
  function safePagePath(page, base) {
    const url = page ? navigableUrl(page, base) : null;
    return url ? pagePath(url) : pagePath(base);
  }

  function stateFromBody(config) {
    const ignored = new Set(['page', 'export', 'commenting']);
    const keys =
      Array.isArray(config.stateKeys) && config.stateKeys.length
        ? config.stateKeys
        : Object.keys(document.body.dataset).filter(key => !ignored.has(key));
    return keys.reduce((out, key) => {
      if (document.body.dataset[key] != null) out[key] = document.body.dataset[key];
      return out;
    }, {});
  }

  function nthPath(element) {
    const parts = [];
    let node = element;
    while (node && node.nodeType === 1 && node !== document.body && parts.length < 7) {
      const tag = node.tagName.toLowerCase();
      const siblings = Array.from(node.parentElement ? node.parentElement.children : []).filter(
        sibling => sibling.tagName === node.tagName
      );
      parts.unshift(tag + ':nth-of-type(' + (siblings.indexOf(node) + 1) + ')');
      node = node.parentElement;
    }
    return 'body > ' + parts.join(' > ');
  }

  function selectorFor(element) {
    if (element.hasAttribute && element.hasAttribute('data-c')) {
      const value = element.getAttribute('data-c');
      if (value) return { element, selector: '[data-c="' + escapeCss(value) + '"]', selectorKind: 'data' };
      return { element, selector: '[data-c]', selectorKind: 'data' };
    }
    if (element.id) return { element, selector: '#' + escapeCss(element.id), selectorKind: 'id' };
    /* An element with no identity of its own inherits the nearest marked
       ancestor's, rather than falling straight to a positional path. On a page
       built from data — the changelog is rebuilt on every commit — a path
       anchor is guaranteed to drift, so a reviewer commenting on the text
       inside an entry would lose the comment on the next build. The block that
       carries `data-c` is the thing they meant. rx/ry are measured against the
       element the anchor resolves to, so the pin still lands where it was put. */
    const marked = typeof element.closest === 'function' ? element.closest('[data-c]') : null;
    if (marked && marked !== element) return selectorFor(marked);
    return { element, selector: nthPath(element), selectorKind: 'path' };
  }

  function labelFor(element) {
    const labelled = element.getAttribute && (element.getAttribute('aria-label') || element.getAttribute('title'));
    if (labelled) return text(labelled);
    const button = element.closest && element.closest('button, a, [role="button"], label');
    if (button && text(button.textContent)) return text(button.textContent);
    let previous = element;
    while (previous && previous !== document.body) {
      const heading =
        previous.previousElementSibling && previous.previousElementSibling.matches('h1,h2,h3,h4,h5,h6')
          ? previous.previousElementSibling
          : previous.parentElement && previous.parentElement.querySelector('h1,h2,h3,h4,h5,h6');
      if (heading && text(heading.textContent)) return text(heading.textContent);
      previous = previous.parentElement;
    }
    return text(element.textContent).slice(0, 120) || element.tagName.toLowerCase();
  }

  function anchorFor(element, event, config) {
    const selector = selectorFor(element);
    /* Measured against the element the selector resolves to, not the one that
       was clicked: when a click inside a marked block resolves to the block,
       a fraction of the child would place the pin somewhere else entirely. */
    const anchored = selector.element;
    const rect = anchored.getBoundingClientRect();
    const clientX = event && event.clientX != null ? event.clientX : rect.left + rect.width / 2;
    const clientY = event && event.clientY != null ? event.clientY : rect.top + rect.height / 2;
    const viewport =
      config.viewport || document.body.dataset.viewport || (/^m[-.]/.test(pageName()) ? 'mobile' : 'desktop');
    return validateCommentAnchor({
      page: pageName(),
      viewport: viewport === 'mobile' ? 'mobile' : 'desktop',
      lang: document.documentElement.lang || config.lang || 'und',
      state: stateFromBody(config),
      selector: selector.selector,
      selectorKind: selector.selectorKind,
      rx: rect.width ? Math.max(0, Math.min(1, (clientX - rect.left) / rect.width)) : 0.5,
      ry: rect.height ? Math.max(0, Math.min(1, (clientY - rect.top) / rect.height)) : 0.5,
      label: labelFor(anchored),
      text: text(anchored.innerText || anchored.textContent).slice(0, ANCHOR_LIMITS.text),
    });
  }

  function anchorCoordinate(value) {
    const coordinate = Number(value);
    return Number.isFinite(coordinate) && coordinate >= 0 && coordinate <= 1 ? coordinate : 0.5;
  }

  function elementFor(anchor) {
    if (!anchor) return null;
    try {
      const direct = anchor.selector && document.querySelector(anchor.selector);
      if (direct) return direct;
    } catch (error) {
      // A stale selector is handled by the text fallback below.
    }
    const wanted = text(anchor.text);
    if (!wanted) return null;
    return (
      $$('body *').find(element => {
        const candidate = text(element.innerText || element.textContent);
        return candidate === wanted || (wanted.length > 12 && candidate.indexOf(wanted) !== -1);
      }) || null
    );
  }

  function messageData(message) {
    return {
      id: message.id,
      createdAt: iso(message.createdAt),
      author: message.author || {},
      body: message.body || '',
      agent: Boolean(message.agent),
    };
  }

  function compareByTimestampThenId(left, right) {
    return (
      String(iso(left.createdAt) || '').localeCompare(String(iso(right.createdAt) || '')) ||
      String(left.id || '').localeCompare(String(right.id || ''))
    );
  }

  function threadSummary(snapshot) {
    const data = snapshot.data();
    return Object.assign({ id: snapshot.id }, data, {
      createdAt: iso(data.createdAt),
      resolvedAt: data.resolvedAt ? iso(data.resolvedAt) : null,
    });
  }

  function cursorFor(snapshot) {
    const data = snapshot.data();
    if (!data || data.createdAt == null) throw new Error('COMMENTS_THREAD_MISSING_CREATED_AT');
    return { createdAt: data.createdAt, id: snapshot.id };
  }

  function concurrencyLimiter(limit) {
    let active = 0;
    const waiting = [];
    function schedule() {
      if (active >= limit || !waiting.length) return;
      active += 1;
      const next = waiting.shift();
      Promise.resolve()
        .then(next.task)
        .then(next.resolve, next.reject)
        .finally(() => {
          active -= 1;
          schedule();
        });
    }
    return task =>
      new Promise((resolve, reject) => {
        waiting.push({ task, resolve, reject });
        schedule();
      });
  }

  async function createFirebaseClient(config, dependencies) {
    const options = dependencies || {};
    const loadModule = options.loadModule || (url => import(url));
    const appApi = await loadModule(FIREBASE_CDN + 'firebase-app.js');
    const authApi = await loadModule(FIREBASE_CDN + 'firebase-auth.js');
    const dbApi = await loadModule(FIREBASE_CDN + 'firebase-firestore.js');
    const firebaseConfig = config.firebase;

    const app =
      appApi.getApps().find(candidate => candidate.options.projectId === firebaseConfig.projectId) ||
      appApi.initializeApp(firebaseConfig);
    const auth = authApi.getAuth(app);
    const db = dbApi.getFirestore(app);
    const threads = dbApi.collection(db, 'prototypes', config.prototypeId, 'threads');
    const authoritativeObservers = new Set();
    const threadWatchers = new Map();

    function stopThreadWatcher(threadId) {
      const unsubscribe = threadWatchers.get(threadId);
      if (unsubscribe) unsubscribe();
      threadWatchers.delete(threadId);
    }

    function resetThreadWatchers() {
      Array.from(threadWatchers.keys()).forEach(stopThreadWatcher);
    }

    function watchThreadDocument(snapshot) {
      if (
        !snapshot ||
        !snapshot.id ||
        !snapshot.ref ||
        snapshot.ref.type !== 'document' ||
        threadWatchers.has(snapshot.id)
      )
        return;
      const unsubscribe = dbApi.onSnapshot(
        snapshot.ref,
        current => {
          if (current.exists()) return;
          stopThreadWatcher(snapshot.id);
          authoritativeObservers.forEach(observer => observer(snapshot.id));
        },
        error => {
          authoritativeObservers.forEach(observer => observer(null, error));
        }
      );
      threadWatchers.set(snapshot.id, unsubscribe);
    }

    function pageQuery(cursor) {
      const constraints = [
        dbApi.orderBy('createdAt'),
        dbApi.orderBy(dbApi.documentId()),
        dbApi.limit(THREAD_PAGE_SIZE),
      ];
      if (cursor) constraints.push(dbApi.startAfter(cursor.createdAt, cursor.id));
      return dbApi.query(threads, ...constraints);
    }

    async function readThread(snapshot) {
      const messages = await dbApi.getDocs(
        dbApi.query(
          dbApi.collection(snapshot.ref, 'messages'),
          dbApi.orderBy('createdAt'),
          dbApi.orderBy(dbApi.documentId())
        )
      );
      return Object.assign({ id: snapshot.id }, snapshot.data(), {
        createdAt: iso(snapshot.data().createdAt),
        resolvedAt: snapshot.data().resolvedAt ? iso(snapshot.data().resolvedAt) : null,
        messages: messages.docs
          .map(item => messageData(Object.assign({ id: item.id }, item.data())))
          .sort(compareByTimestampThenId),
      });
    }

    async function loadSummaryPage(cursor) {
      const snapshot = await dbApi.getDocs(pageQuery(cursor));
      const docs = snapshot.docs || [];
      docs.forEach(watchThreadDocument);
      return {
        threads: docs.map(threadSummary).sort(compareByTimestampThenId),
        nextCursor: docs.length === THREAD_PAGE_SIZE ? cursorFor(docs[docs.length - 1]) : null,
      };
    }

    const limitDetails = concurrencyLimiter(DETAIL_CONCURRENCY);
    let nextCursor = null;
    let loadedBeyondFirstPage = false;

    const commentsStore = {
      list: async function list() {
        const page = await loadSummaryPage(null);
        nextCursor = page.nextCursor;
        loadedBeyondFirstPage = false;
        return page.threads;
      },
      subscribe: function subscribe(onChange, onError) {
        return dbApi.onSnapshot(
          pageQuery(null),
          async snapshot => {
            try {
              const docs = snapshot.docs || [];
              docs.forEach(watchThreadDocument);
              const firstPageCursor = docs.length === THREAD_PAGE_SIZE ? cursorFor(docs[docs.length - 1]) : null;
              if (!loadedBeyondFirstPage) nextCursor = firstPageCursor;
              onChange(docs.map(threadSummary).sort(compareByTimestampThenId));
            } catch (error) {
              if (onError) onError(error);
            }
          },
          onError
        );
      },
      add: async function add(thread, message) {
        const anchor = validateCommentAnchor(thread && thread.anchor);
        const threadRef = dbApi.doc(threads);
        const messageRef = dbApi.doc(dbApi.collection(threadRef, 'messages'));
        const now = new Date().toISOString();
        const batch = dbApi.writeBatch(db);
        batch.set(threadRef, {
          createdAt: now,
          createdBy: thread.createdBy,
          status: 'open',
          resolvedAt: null,
          resolvedBy: null,
          orphaned: false,
          anchor: anchor,
          updatedAt: now,
        });
        batch.set(messageRef, {
          createdAt: now,
          author: message.author,
          body: message.body,
          agent: false,
        });
        await batch.commit();
        return threadRef.id;
      },
      reply: async function reply(threadId, message) {
        const threadRef = dbApi.doc(threads, threadId);
        const messageRef = dbApi.doc(dbApi.collection(threadRef, 'messages'));
        const now = new Date().toISOString();
        const batch = dbApi.writeBatch(db);
        batch.set(messageRef, {
          createdAt: now,
          author: message.author,
          body: message.body,
          agent: Boolean(message.agent),
        });
        batch.update(threadRef, { updatedAt: now });
        await batch.commit();
      },
      resolve: async function resolve(threadId, reviewer) {
        await dbApi.updateDoc(dbApi.doc(threads, threadId), {
          status: 'resolved',
          resolvedAt: new Date().toISOString(),
          resolvedBy: reviewer,
          updatedAt: new Date().toISOString(),
        });
      },
    };

    // Role lookup, complete deletion and authoritative document watches stay
    // private. Callers receive one layer-owned capability and cannot forge a
    // role by passing it into a public store method.
    STORE_PRIVATE.set(commentsStore, {
      hasNextPage: () => nextCursor !== null,
      loadNextPage: async () => {
        if (!nextCursor) return [];
        const page = await loadSummaryPage(nextCursor);
        nextCursor = page.nextCursor;
        loadedBeyondFirstPage = true;
        return page.threads;
      },
      loadThreadDetail: threadId =>
        limitDetails(async () => {
          const snapshot = await dbApi.getDoc(dbApi.doc(threads, threadId));
          return snapshot.exists() ? readThread(snapshot) : null;
        }),
      readOwnerRole: async user => {
        if (!user || user.emailVerified !== true || typeof user.email !== 'string' || !user.email) return false;
        const snapshot = await dbApi.getDoc(dbApi.doc(db, 'allowed', user.email));
        return snapshot.exists() && snapshot.data().user === 'owner';
      },
      deleteThread: async threadId => {
        const threadRef = dbApi.doc(threads, threadId);
        let snapshot = await dbApi.getDoc(threadRef);
        if (!snapshot.exists()) {
          stopThreadWatcher(threadId);
          return;
        }
        if (snapshot.data().status !== 'deleting') {
          if (['open', 'resolved'].indexOf(snapshot.data().status) === -1) {
            throw new Error('COMMENTS_THREAD_DELETE_STATE_INVALID');
          }
          await dbApi.updateDoc(threadRef, { status: 'deleting', updatedAt: new Date().toISOString() });
        }
        const messages = dbApi.collection(threadRef, 'messages');
        while (true) {
          const page = await dbApi.getDocs(
            dbApi.query(messages, dbApi.orderBy(dbApi.documentId()), dbApi.limit(DELETE_BATCH_SIZE))
          );
          const docs = page.docs || [];
          if (!docs.length) break;
          const batch = dbApi.writeBatch(db);
          docs.forEach(message => batch.delete(message.ref));
          await batch.commit();
        }
        snapshot = await dbApi.getDoc(threadRef);
        if (snapshot.exists()) await dbApi.deleteDoc(threadRef);
      },
      subscribeAuthoritative: observer => {
        authoritativeObservers.add(observer);
        return () => authoritativeObservers.delete(observer);
      },
      resetThreadWatchers,
      setOrphaned: (threadId, orphaned) =>
        dbApi.updateDoc(dbApi.doc(threads, threadId), {
          orphaned: Boolean(orphaned),
          updatedAt: new Date().toISOString(),
        }),
    });

    return {
      store: commentsStore,
      observeUser: callback => authApi.onAuthStateChanged(auth, callback),
      signIn: async function signIn() {
        const provider = new authApi.GoogleAuthProvider();
        try {
          return await authApi.signInWithPopup(auth, provider);
        } catch (error) {
          const redirectCodes = new Set([
            'auth/popup-blocked',
            'auth/popup-closed-by-user',
            'auth/cancelled-popup-request',
          ]);
          if (redirectCodes.has(error && error.code) || /popup/i.test(String(error && error.message))) {
            await authApi.signInWithRedirect(auth, provider);
            return null;
          }
          throw error;
        }
      },
    };
  }

  function privateOrphanUpdate(store, threadId, orphaned) {
    const details = STORE_PRIVATE.get(store);
    return details ? details.setOrphaned(threadId, orphaned) : Promise.resolve();
  }

  // The orphan marker is written from `renderThreads`, which runs on every
  // re-render. A rejected write used to be swallowed by `.catch(() => {})`, so a
  // thread could render detached while the store still called it attached (or
  // the reverse) forever, with nothing anywhere saying why. This reports the
  // cause the way `deleteButton` does -- one quiet `note()` line carrying the
  // rejection's own message.
  //
  // Deliberately not `showError`: that clears `activeThread`, un-hides the
  // popover and runs `cleanupSelection()`, so firing it from a background write
  // inside `renderThreads` would close whatever thread the reviewer had open.
  // The rejection is also absorbed here rather than returned, so one failed
  // marker cannot stop the remaining threads from rendering.
  function noteOrphanWriteFailure(pending, orphaned) {
    const direction = orphaned ? 'set' : 'cleared';
    return pending.catch(error => {
      note('orphan marker not ' + direction + ': ' + ((error && error.message) || String(error)));
    });
  }

  function privateHasNextPage(store) {
    const details = STORE_PRIVATE.get(store);
    return Boolean(details && details.hasNextPage());
  }

  function privateLoadNextPage(store) {
    const details = STORE_PRIVATE.get(store);
    return details ? details.loadNextPage() : Promise.resolve([]);
  }

  function privateLoadThreadDetail(store, threadId) {
    const details = STORE_PRIVATE.get(store);
    return details ? details.loadThreadDetail(threadId) : Promise.resolve(null);
  }

  function privateReadOwnerRole(store, user) {
    const details = STORE_PRIVATE.get(store);
    return details ? details.readOwnerRole(user) : Promise.resolve(false);
  }

  function privateDeleteThread(store, threadId) {
    const details = STORE_PRIVATE.get(store);
    return details ? details.deleteThread(threadId) : Promise.reject(new Error('COMMENTS_DELETE_UNAVAILABLE'));
  }

  function privateSubscribeAuthoritative(store, observer) {
    const details = STORE_PRIVATE.get(store);
    return details ? details.subscribeAuthoritative(observer) : () => {};
  }

  function privateResetThreadWatchers(store) {
    const details = STORE_PRIVATE.get(store);
    if (details) details.resetThreadWatchers();
  }

  class CommentLayer {
    constructor(config, options, startGuard) {
      this.config = config;
      this.options = options;
      this.startGuard = typeof startGuard === 'function' ? startGuard : () => true;
      this.store = options.store || null;
      /* An overview page reads the same store through the same layer, but owns
         no anchors to pin against. Told so, the layer stops before every
         thread's anchor fails to resolve and gets written back as orphaned — a
         page that presents itself as read-only must not write. Hiding the pins
         in CSS does not stop the write; only not rendering them does. */
      this.overview = Boolean(options.overview);
      this.client = null;
      this.user = options.user || null;
      this.threads = [];
      /* "A delivery has happened" is not "there are threads". An overview page
         replaces setThreads after init() resolves and has to catch up on a
         delivery that beat it there; asking `threads.length` instead reads an
         empty store and a store that has not answered yet as the same state,
         so an empty prototype sat on "Loading comment threads…" for ever. */
      this.threadsDelivered = false;
      this.hasNextPage = false;
      this.showResolved = false;
      this.activeThread = null;
      this.unsubscribe = null;
      this.authUnsubscribe = null;
      this.authoritativeUnsubscribe = null;
      this.deepLinkHandled = false;
      this.toolbar = null;
      this.controlMount = null;
      this.tray = null;
      this.popover = null;
      this.selectionPrompt = null;
      this.selectionClick = null;
      this.selectionKeydown = null;
      this.authGeneration = 0;
      this.owner = false;
      this.ownerResolved = false;
      this.capabilityListeners = new Set();
      /* thread id -> the DOM node `renderThreads` resolved its anchor to, so the
         scroll and resize handlers reposition against a known element instead of
         re-running `elementFor` — whose orphan fallback scans every element in
         the document and reads `innerText` on each. Rebuilt on every render and
         cleared on destroy; it must never outlive one render cycle. */
      this.anchorTargets = new Map();
      this.deletionOperations = new Map();
      this.deletionErrors = new Map();
      this.positionPins = this.positionPins.bind(this);
      this.destroy = this.destroy.bind(this);
      this.destroyed = false;
      this.onDestroy = null;
    }

    canStart() {
      return !this.destroyed && this.startGuard();
    }

    async start() {
      this.buildShell();
      if (!this.canStart()) return false;
      // A page can be left while Firebase is still loading. Register the one
      // cancellation listener before that boundary; destroy removes it, and a
      // stale continuation never replaces it with fresh resources.
      global.addEventListener('pagehide', this.destroy);
      if (!this.store) {
        const client = await (this.options.createFirebaseClient || createFirebaseClient)(this.config);
        // Startup ownership may have changed while the Firebase client loaded.
        if (!this.canStart()) return false;
        this.client = client;
        this.store = client.store;
        this.authUnsubscribe = client.observeUser(user => this.setUser(user));
      } else {
        this.setUser(this.user);
      }
      this.authoritativeUnsubscribe = privateSubscribeAuthoritative(this.store, (threadId, error) => {
        if (error) {
          this.showError('Live comment deletion could not be observed. Reload and try again.', error);
          return;
        }
        if (threadId) this.removeThread(threadId);
      });
      global.addEventListener('resize', this.positionPins);
      global.addEventListener('scroll', this.positionPins, true);
      return true;
    }

    buildShell() {
      /* An overview page has no anchors to pin against, no composer to open and
         no tray to fill, so it gets none of this chrome. Building it and then
         hiding it in the page's own CSS is two mechanisms that have to agree
         with each other for ever; not building it is one. Every consumer below
         is null-guarded, so "no chrome" is a state the layer holds rather than a
         hole its callers step into. */
      if (this.overview) return;
      if (!global.protoTools || typeof global.protoTools.mountReviewerControls !== 'function') {
        throw new Error('COMMENTS_PANEL_REQUIRED: call protoTools.init() before protoComments.init().');
      }
      this.controlMount = global.protoTools.mountReviewerControls('comments', {
        add: () => this.beginSelection(),
        loadOlder: () => this.loadOlderThreads(),
        showResolved: checked => {
          this.showResolved = checked;
          this.renderThreads();
        },
        signIn: () => this.signIn(),
      });
      this.toolbar = this.controlMount;
      this.tray = document.createElement('aside');
      this.tray.className = 'proto-comments-tray';
      this.tray.hidden = true;
      this.popover = document.createElement('section');
      this.popover.className = 'proto-comments-popover';
      this.popover.hidden = true;
      this.selectionPrompt = document.createElement('aside');
      this.selectionPrompt.className = 'proto-comments-selection';
      this.selectionPrompt.hidden = true;
      this.selectionPrompt.setAttribute('role', 'status');
      this.selectionPrompt.setAttribute('aria-live', 'assertive');
      this.selectionPrompt.innerHTML =
        '<strong>Click the place on the page where you want to add the comment</strong>' +
        '<button type="button" class="pc-cancel-selection">Cancel</button>';
      document.body.append(this.tray, this.popover);
      $('.pc-cancel-selection', this.selectionPrompt).onclick = () => this.cleanupSelection();
    }

    async signIn() {
      try {
        if (this.options.signIn) await this.options.signIn();
        else if (this.client) await this.client.signIn();
      } catch (error) {
        this.showError('Google sign-in could not start. Check the authorised domain and try again.', error);
      }
    }

    setUser(user) {
      const generation = ++this.authGeneration;
      this.cleanupSelection();
      if (this.unsubscribe) this.unsubscribe();
      this.unsubscribe = null;
      privateResetThreadWatchers(this.store);
      this.user = user || null;
      this.owner = false;
      this.ownerResolved = false;
      this.notifyCapabilities();
      const signedIn = Boolean(this.user);
      // No toolbar on an overview page. The delivery below still has to happen:
      // that is the whole reason the page mounts the layer.
      if (this.toolbar) {
        this.controlMount.setSignedIn(signedIn);
      }
      if (!signedIn) {
        this.setThreads([]);
        return;
      }
      if (this.store) this.loadThreads(generation);
      if (this.user.emailVerified !== true || typeof this.user.email !== 'string' || !this.user.email) {
        this.ownerResolved = true;
        this.notifyCapabilities();
        return;
      }
      const candidate = this.user;
      const lookup = this.options.roleLookup || (candidate => privateReadOwnerRole(this.store, candidate));
      Promise.resolve()
        .then(() => lookup(candidate))
        .then(
          isOwner => {
            if (generation !== this.authGeneration) return;
            this.owner = isOwner === true;
            this.ownerResolved = true;
            this.notifyCapabilities();
            this.renderThreads();
          },
          () => {
            if (generation !== this.authGeneration) return;
            this.owner = false;
            this.ownerResolved = true;
            this.notifyCapabilities();
            this.renderThreads();
          }
        );
    }

    async loadThreads(generation) {
      if (generation == null) generation = this.authGeneration;
      try {
        /* Two statements, not one. `this.setThreads(await …)` resolves the
           method **before** awaiting, so a page that replaces `setThreads`
           after `init()` resolves — which is what the overview page does to
           learn about deliveries — is bypassed for the first one and never
           renders. Production only won that race by the backend's scheduling. */
        const initial = await this.store.list();
        if (generation !== this.authGeneration) return;
        this.setThreads(initial);
        this.hasNextPage = privateHasNextPage(this.store);
        this.updateLoadMoreControl();
        if (this.unsubscribe) this.unsubscribe();
        this.unsubscribe = this.store.subscribe(
          threads => {
            if (generation !== this.authGeneration) return;
            this.setThreads(threads, true);
            this.hasNextPage = privateHasNextPage(this.store);
            this.updateLoadMoreControl();
          },
          error => this.showError((error && error.message) || 'Subscription error', error)
        );
      } catch (error) {
        if (generation !== this.authGeneration) return;
        this.showError(
          'Comments are unavailable. Confirm that this account is allowed to review this prototype.',
          error
        );
      }
    }

    destroy() {
      if (this.destroyed) return;
      this.destroyed = true;
      ++this.authGeneration;
      this.cleanupSelection();
      if (this.unsubscribe) this.unsubscribe();
      if (this.authUnsubscribe) this.authUnsubscribe();
      if (this.authoritativeUnsubscribe) this.authoritativeUnsubscribe();
      this.unsubscribe = null;
      this.authUnsubscribe = null;
      this.authoritativeUnsubscribe = null;
      privateResetThreadWatchers(this.store);
      global.removeEventListener('resize', this.positionPins);
      global.removeEventListener('scroll', this.positionPins, true);
      global.removeEventListener('pagehide', this.destroy);
      $$('.proto-comment-pin').forEach(pin => pin.remove());
      if (this.controlMount) this.controlMount.destroy();
      [this.tray, this.popover, this.selectionPrompt].forEach(node => {
        if (node && typeof node.remove === 'function') node.remove();
      });
      this.toolbar = null;
      this.controlMount = null;
      this.tray = null;
      this.popover = null;
      this.selectionPrompt = null;
      this.activeThread = null;
      this.capabilityListeners.clear();
      // A destroyed layer must hold no DOM node: the next generation resolves
      // its own, and a retained node here would keep a removed page alive.
      this.anchorTargets.clear();
      if (this.onDestroy) this.onDestroy();
    }

    onCapabilitiesChanged(listener) {
      this.capabilityListeners.add(listener);
      listener();
      return () => this.capabilityListeners.delete(listener);
    }

    notifyCapabilities() {
      this.capabilityListeners.forEach(listener => listener());
    }

    updateLoadMoreControl() {
      if (this.controlMount) this.controlMount.setLoadOlderVisible(this.hasNextPage);
    }

    setThreads(threads, merge) {
      const incoming = (threads || []).slice();
      if (merge) {
        const byId = new Map(this.threads.map(thread => [thread.id, thread]));
        incoming.forEach(thread => {
          const current = byId.get(thread.id);
          if (current && Array.isArray(current.messages) && current.updatedAt === thread.updatedAt) {
            byId.set(thread.id, Object.assign({}, thread, { messages: current.messages }));
          } else {
            byId.set(thread.id, thread);
          }
        });
        this.threads = [...byId.values()];
      } else {
        this.threads = incoming;
      }
      this.threads.sort(compareByTimestampThenId);
      this.threadsDelivered = true;
      this.renderThreads();
      if (!this.deepLinkHandled) this.openHashThread();
    }

    removeThread(threadId) {
      const before = this.threads.length;
      this.threads = this.threads.filter(thread => thread.id !== threadId);
      this.deletionErrors.delete(threadId);
      if (this.activeThread && this.activeThread.id === threadId) {
        this.activeThread = null;
        if (this.popover) this.popover.hidden = true;
      }
      if (this.threads.length !== before) {
        this.renderThreads();
        this.notifyCapabilities();
      }
    }

    canDelete(thread) {
      return Boolean(
        this.ownerResolved &&
        this.owner &&
        thread &&
        thread.id &&
        ['open', 'resolved', 'deleting'].indexOf(thread.status) !== -1
      );
    }

    deleteThread(thread) {
      const current = (thread && this.threads.find(item => item.id === thread.id)) || thread;
      if (!this.canDelete(current)) return Promise.reject(new Error('COMMENTS_DELETE_FORBIDDEN'));
      if (this.deletionOperations.has(current.id)) return this.deletionOperations.get(current.id);
      const confirmDelete =
        this.options.confirmDelete ||
        (message => {
          return typeof global.confirm === 'function' ? global.confirm(message) : false;
        });
      const label = (current.anchor && current.anchor.label) || current.id;
      if (!confirmDelete('Delete the entire comment thread “' + label + '”? This cannot be undone.')) {
        return Promise.resolve(false);
      }
      this.deletionErrors.delete(current.id);
      this.setThreads([Object.assign({}, current, { status: 'deleting' })], true);
      const operation = privateDeleteThread(this.store, current.id)
        .then(() => {
          this.removeThread(current.id);
          return true;
        })
        .catch(error => {
          this.deletionErrors.set(current.id, 'Deletion did not finish. Retry deletion.');
          this.setThreads([Object.assign({}, current, { status: 'deleting' })], true);
          throw error;
        })
        .finally(() => {
          this.deletionOperations.delete(current.id);
          this.notifyCapabilities();
        });
      this.deletionOperations.set(current.id, operation);
      this.notifyCapabilities();
      return operation;
    }

    async loadOlderThreads() {
      try {
        const older = await privateLoadNextPage(this.store);
        this.setThreads(older, true);
        this.hasNextPage = privateHasNextPage(this.store);
        this.updateLoadMoreControl();
      } catch (error) {
        this.showError('Older comments could not be loaded. Try again.', error);
      }
    }

    /* A pin belongs to the page its comment was written on. The language
       siblings of one screen are separate files with identical structure, so a
       selector written on one resolves on the other and the anchor alone cannot
       tell them apart — a thread on `listing-en.html` drew its pin on
       `listing.html` too. Page identity is the *file*: the mobile set is a
       different file anyway, and language and viewport are restored by the deep
       link rather than used to decide ownership.

       A thread belonging to another page renders as nothing here, and
       emphatically not as detached: detached asserts that the anchor broke, a
       fact this page cannot establish about another page's markup, and
       asserting it writes a false orphan marker to the store on every load.
       The thread stays whole, reachable through its `#c=<id>` deep link (which
       restores its page) and through the comments overview, which is the one
       surface that shows every page at once.

       anchor.page is store input, so it is judged only after resolving, exactly
       as deepLink and needsRestore judge it — and compared as a whole path.
       A file name alone makes `docs/listing.html` and `/listing.html` one page,
       which is a second way for one thread to pin itself onto two screens.

       A thread with no page at all belongs to **no** page rather than to every
       one. "Every page" is what page-scoping exists to prevent: such a thread
       reached elementFor everywhere, so its `orphaned` flag was rewritten on
       every screen the reviewer walked through — flapping true and false, one
       backend write each way. `anchorFor` has always written `page`, so this
       only reaches threads stored by an older layer, and they stay whole: the
       overview lists them, and their `#c=` deep link still opens them. */
    belongsToThisPage(thread) {
      const anchor = (thread && thread.anchor) || {};
      if (!anchor.page) return false;
      const base = this.pageBase();
      const url = navigableUrl(anchor.page, base);
      // A value that resolves to no navigable same-origin URL names no page of
      // this prototype, so it is nobody's pin.
      return Boolean(url) && pagePath(url) === pagePath(base);
    }

    renderThreads() {
      $$('.proto-comment-pin').forEach(pin => pin.remove());
      /* Rebuilt from scratch on every render, never merged. `elementFor`'s
         orphan fallback sweeps `body *` and reads `innerText` on each hit, which
         forces a synchronous layout per element; running that from the
         capture-phase scroll handler made the cost O(document) per scroll event.
         The resolution this method already performs is the answer, so it is kept
         here for `positionPins` to consume.

         Clearing first is the whole lifetime story: an entry holds a live DOM
         node, so a map that survived a render could pin a comment to a detached
         node from a previous page or layer generation — worse than the cost it
         removes. Every path that changes the thread set ends in `setThreads`,
         which ends here, so no separate invalidation hook is needed; `destroy`
         clears it too, for the layer that is going away without re-rendering. */
      this.anchorTargets.clear();
      // An overview page has no anchors, so every thread would miss, take the
      // detached branch below and be written back as orphaned. It reads
      // `this.threads` directly instead of being drawn on.
      if (this.overview) return;
      const detached = [];
      this.threads
        .filter(thread => this.belongsToThisPage(thread))
        .forEach(thread => {
          const target = elementFor(thread.anchor);
          if (!target) {
            detached.push(thread);
            if (!thread.orphaned) noteOrphanWriteFailure(privateOrphanUpdate(this.store, thread.id, true), true);
            return;
          }
          if (thread.orphaned) noteOrphanWriteFailure(privateOrphanUpdate(this.store, thread.id, false), false);
          if (thread.status === 'resolved' && !this.showResolved) return;
          const pin = document.createElement('button');
          pin.type = 'button';
          pin.className =
            'proto-comment-pin' +
            (thread.status === 'resolved' ? ' resolved' : '') +
            (thread.status === 'deleting' ? ' deleting' : '');
          pin.dataset.threadId = thread.id;
          pin.setAttribute('aria-label', 'Open comment: ' + ((thread.anchor && thread.anchor.label) || 'comment'));
          pin.textContent = thread.status === 'resolved' ? '✓' : thread.status === 'deleting' ? '…' : '●';
          pin.onclick = () =>
            this.openThread(thread).catch(error => this.showError('This comment could not be opened.', error));
          document.body.appendChild(pin);
          this.anchorTargets.set(thread.id, target);
          this.positionPin(pin, target, thread.anchor);
        });
      this.renderDetached(detached);
      this.positionPins();
    }

    positionPin(pin, target, anchor) {
      const rect = target.getBoundingClientRect();
      let left = rect.left + rect.width * anchorCoordinate(anchor.rx);
      let top = rect.top + rect.height * anchorCoordinate(anchor.ry);
      const controls = this.controlBounds();
      const radius = 14;
      if (
        controls &&
        left + radius > controls.left &&
        left - radius < controls.right &&
        top + radius > controls.top &&
        top - radius < controls.bottom
      ) {
        left = Math.max(radius, controls.left - radius);
        if (top + radius > controls.top && top - radius < controls.bottom) {
          top = Math.max(radius, controls.top - radius);
        }
      }
      pin.style.left = left + 'px';
      pin.style.top = top + 'px';
    }

    positionPins() {
      // Reads the render-time resolution rather than re-resolving. A pin exists
      // only for a thread `renderThreads` resolved a target for, so the map is
      // populated for exactly the pins this sweep can find; a miss means the pin
      // is stale and is left where it is rather than chasing it through a
      // full-document text scan on a scroll event.
      $$('.proto-comment-pin').forEach(pin => {
        const thread = this.threads.find(item => item.id === pin.dataset.threadId);
        const target = thread && this.anchorTargets.get(thread.id);
        if (thread && target) this.positionPin(pin, target, thread.anchor);
      });
      this.positionTray();
      if (this.popover && this.activeThread && !this.popover.hidden) this.positionPopover(this.activeThread);
    }

    controlBounds() {
      if (!this.controlMount || typeof this.controlMount.bounds !== 'function') return null;
      try {
        return this.controlMount.bounds();
      } catch (error) {
        return null;
      }
    }

    overlapsControls(left, top, width, height) {
      const controls = this.controlBounds();
      return Boolean(
        controls &&
        left + width > controls.left &&
        left < controls.right &&
        top + height > controls.top &&
        top < controls.bottom
      );
    }

    positionTray() {
      if (!this.tray || this.tray.hidden) return;
      const controls = this.controlBounds();
      if (!controls) return;
      const top = this.tray.getBoundingClientRect().top;
      this.tray.style.maxHeight = Math.max(0, controls.top - top - 12) + 'px';
      this.tray.style.overflow = 'auto';
    }

    renderDetached(threads) {
      if (!this.tray) return;
      this.tray.hidden = threads.length === 0;
      this.tray.replaceChildren();
      if (!threads.length) return;
      const title = document.createElement('strong');
      title.textContent = 'Detached comments';
      const detail = document.createElement('p');
      detail.textContent = 'These pins survived a changed screen and need a new anchor.';
      const list = document.createElement('ul');
      threads.forEach(thread => {
        const item = document.createElement('li');
        const button = document.createElement('button');
        button.type = 'button';
        button.textContent = (thread.anchor && thread.anchor.label) || thread.id;
        button.onclick = () =>
          this.openThread(thread).catch(error => this.showError('This comment could not be opened.', error));
        item.appendChild(button);
        list.appendChild(item);
      });
      this.tray.append(title, detail, list);
      this.positionTray();
    }

    beginSelection() {
      if (!this.user) return;
      this.cleanupSelection();
      if (this.popover) this.popover.hidden = true;
      this.activeThread = null;
      document.body.dataset.commenting = '1';
      if (this.selectionPrompt && !this.selectionPrompt.parentElement) document.body.appendChild(this.selectionPrompt);
      if (this.selectionPrompt) this.selectionPrompt.hidden = false;
      this.selectionClick = event => {
        if (
          event.target.closest(
            '.proto-tools, .proto-comments-tray, .proto-comments-popover, .proto-comments-selection, .proto-comment-pin'
          )
        )
          return;
        event.preventDefault();
        event.stopPropagation();
        try {
          const anchor = validateCommentAnchor(anchorFor(event.target, event, this.config));
          this.cleanupSelection();
          this.showComposer(null, anchor);
        } catch (error) {
          this.cleanupSelection();
          this.showError('This place cannot be used for a comment. Choose another target.', error);
        }
      };
      this.selectionKeydown = event => {
        if (event.key === 'Escape') this.cleanupSelection();
      };
      document.addEventListener('click', this.selectionClick, true);
      document.addEventListener('keydown', this.selectionKeydown, true);
    }

    cleanupSelection() {
      if (document.body && typeof document.body.removeAttribute === 'function') {
        document.body.removeAttribute('data-commenting');
      }
      if (this.selectionPrompt) this.selectionPrompt.hidden = true;
      if (this.selectionClick && typeof document.removeEventListener === 'function') {
        document.removeEventListener('click', this.selectionClick, true);
      }
      if (this.selectionKeydown && typeof document.removeEventListener === 'function') {
        document.removeEventListener('keydown', this.selectionKeydown, true);
      }
      this.selectionClick = null;
      this.selectionKeydown = null;
    }

    showComposer(thread, anchor) {
      /* openThread ends here, and the overview reaches openThread on every
         hydration. There is no popover to open there and nothing to open it
         for: the fetched detail has already been merged into the store by the
         caller, which is what the overview actually wanted. */
      if (!this.popover) return;
      if (!thread) anchor = validateCommentAnchor(anchor);
      this.activeThread = thread || null;
      this.popover.hidden = false;
      this.popover.replaceChildren();
      const heading = document.createElement('strong');
      heading.textContent = thread ? (thread.anchor && thread.anchor.label) || 'Comment' : 'New comment';
      const close = document.createElement('button');
      close.type = 'button';
      close.className = 'pc-close';
      close.textContent = '×';
      close.setAttribute('aria-label', 'Close comment');
      close.onclick = () => {
        this.cleanupSelection();
        this.popover.hidden = true;
        this.activeThread = null;
      };
      const header = document.createElement('header');
      header.append(heading, close);
      this.popover.appendChild(header);

      if (thread) this.renderMessages(thread);
      if (thread && thread.status === 'deleting') {
        const deleting = document.createElement('p');
        deleting.className = 'pc-deleting';
        deleting.textContent =
          this.deletionErrors.get(thread.id) || 'This thread is being deleted and cannot accept replies.';
        this.popover.appendChild(deleting);
        if (this.canDelete(thread)) this.popover.appendChild(this.deleteButton(thread, 'Retry deletion'));
        this.positionPopover(thread);
        return;
      }
      const box = document.createElement('textarea');
      box.placeholder = thread ? 'Reply to this comment' : 'Describe what should change';
      box.rows = 3;
      const submit = document.createElement('button');
      submit.type = 'button';
      submit.textContent = thread ? 'Reply' : 'Post comment';
      submit.onclick = async () => {
        const body = text(box.value);
        if (!body) return;
        submit.disabled = true;
        try {
          if (thread) await this.store.reply(thread.id, { author: actor(this.user), body: body, agent: false });
          else
            await this.store.add(
              { createdBy: actor(this.user), anchor: validateCommentAnchor(anchor) },
              { author: actor(this.user), body: body, agent: false }
            );
          box.value = '';
          if (!thread) this.popover.hidden = true;
        } catch (error) {
          this.showError('The comment was not saved. Check reviewer access and try again.', error);
        } finally {
          submit.disabled = false;
        }
      };
      const actions = document.createElement('footer');
      actions.appendChild(submit);
      if (thread && thread.status !== 'resolved') {
        const resolve = document.createElement('button');
        resolve.type = 'button';
        resolve.className = 'pc-resolve';
        resolve.textContent = 'Resolve';
        resolve.onclick = async () => {
          resolve.disabled = true;
          try {
            await this.store.resolve(thread.id, actor(this.user));
          } catch (error) {
            this.showError('This comment could not be resolved.', error);
          } finally {
            resolve.disabled = false;
          }
        };
        actions.appendChild(resolve);
      }
      if (thread && this.canDelete(thread)) actions.appendChild(this.deleteButton(thread, 'Delete thread'));
      this.popover.append(box, actions);
      if (thread) this.positionPopover(thread);
      else {
        this.popover.style.left = '50%';
        this.popover.style.top = '50%';
        this.popover.style.transform = 'translate(-50%, -50%)';
      }
      box.focus();
    }

    deleteButton(thread, label) {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'pc-delete';
      button.textContent = label;
      button.disabled = this.deletionOperations.has(thread.id);
      button.onclick = async () => {
        button.disabled = true;
        try {
          await this.deleteThread(thread);
        } catch (error) {
          this.showComposer(this.threads.find(item => item.id === thread.id) || thread);
          note('thread deletion failed: ' + ((error && error.message) || String(error)));
        } finally {
          if (this.threads.some(item => item.id === thread.id)) button.disabled = false;
        }
      };
      return button;
    }

    renderMessages(thread) {
      const messages = document.createElement('div');
      messages.className = 'pc-messages';
      (thread.messages || []).forEach(message => {
        const item = document.createElement('article');
        const byline = document.createElement('small');
        byline.textContent =
          ((message.author && (message.author.name || message.author.email)) || 'Reviewer') +
          ' · ' +
          new Date(message.createdAt).toLocaleString();
        const body = document.createElement('p');
        body.textContent = message.body;
        item.append(byline, body);
        messages.appendChild(item);
      });
      this.popover.appendChild(messages);
    }

    positionPopover(thread) {
      const target = elementFor(thread.anchor);
      if (!target) {
        this.popover.style.left = '50%';
        this.popover.style.top = '50%';
        this.popover.style.transform = 'translate(-50%, -50%)';
        return;
      }
      /* Clamping the anchor point is not clamping the popover: an 18px inset on
         a point says nothing about the ~320×400 box hung off it, so a pin near
         the right or bottom edge put most of the thread outside the viewport.
         Measure the box, then place it — and when the side the box normally
         opens towards has run out, open it towards the other one instead of
         sliding it over its own pin. */
      const rect = target.getBoundingClientRect();
      const anchorX = rect.left + rect.width * anchorCoordinate(thread.anchor.rx);
      const anchorY = rect.top + rect.height * anchorCoordinate(thread.anchor.ry);
      const gap = 12;
      // The gutter the layer keeps everywhere else. One constant, used by both
      // ends of both clamps — a zero floor put a corner-anchored popover flush
      // against the edge while the ceiling still inset it.
      const gutter = 18;
      /* innerWidth counts a classic scrollbar as usable space, so clamping
         against it slides the box under one. clientWidth is what the page
         actually has; the fallback is for a document with no element, which is
         what a minimal harness gives. */
      const root = document.documentElement;
      const viewWidth = (root && root.clientWidth) || global.innerWidth;
      const viewHeight = (root && root.clientHeight) || global.innerHeight;

      // A prior constrained placement must not leak into an ordinary layout
      // after the viewport grows or the panel moves.
      this.popover.style.maxWidth = '';
      this.popover.style.maxHeight = '';
      this.popover.style.overflow = '';

      // Position first so the box has a layout to measure, then correct it. The
      // offset moves into left/top, so the transform is dropped: a translate
      // would move the measured result back out of the viewport.
      this.popover.style.left = anchorX + 'px';
      this.popover.style.top = anchorY + 'px';
      this.popover.style.transform = 'none';
      const box = this.popover.getBoundingClientRect();

      let left = anchorX - gap;
      if (left + box.width > viewWidth - gutter) left = anchorX - box.width + gap;
      let top = anchorY + gap;
      if (top + box.height > viewHeight - gutter) top = anchorY - box.height - gap;

      left = Math.max(gutter, Math.min(left, viewWidth - box.width - gutter));
      top = Math.max(gutter, Math.min(top, viewHeight - box.height - gutter));
      if (this.overlapsControls(left, top, box.width, box.height)) {
        const controls = this.controlBounds();
        const above = controls.top - box.height - gap;
        const beside = controls.left - box.width - gap;
        if (above >= gutter) top = above;
        else if (beside >= gutter) left = beside;
        else if (this.positionPopoverWithinFreeSpace(anchorX, anchorY, controls, viewWidth, viewHeight, gap, gutter)) {
          return;
        }
      }

      // A box too large to satisfy both insets keeps the leading one: the head
      // of a thread is what has to be readable, and the popover scrolls.
      this.popover.style.left = left + 'px';
      this.popover.style.top = top + 'px';
    }

    positionPopoverWithinFreeSpace(anchorX, anchorY, controls, viewWidth, viewHeight, gap, gutter) {
      const regions = [
        { left: gutter, top: gutter, right: viewWidth - gutter, bottom: controls.top - gap },
        { left: gutter, top: controls.bottom + gap, right: viewWidth - gutter, bottom: viewHeight - gutter },
        { left: gutter, top: gutter, right: controls.left - gap, bottom: viewHeight - gutter },
        { left: controls.right + gap, top: gutter, right: viewWidth - gutter, bottom: viewHeight - gutter },
      ]
        .map(region =>
          Object.assign(region, {
            height: region.bottom - region.top,
            width: region.right - region.left,
          })
        )
        .filter(region => region.width > 0 && region.height > 0)
        .sort((left, right) => right.width * right.height - left.width * left.height);

      for (const region of regions) {
        this.popover.style.maxWidth = region.width + 'px';
        this.popover.style.maxHeight = region.height + 'px';
        this.popover.style.overflow = 'auto';
        const constrained = this.popover.getBoundingClientRect();
        const left = Math.max(region.left, Math.min(anchorX - gap, region.right - constrained.width));
        const top = Math.max(region.top, Math.min(anchorY + gap, region.bottom - constrained.height));
        this.popover.style.left = left + 'px';
        this.popover.style.top = top + 'px';
        const placed = this.popover.getBoundingClientRect();
        const bounded =
          placed.left >= region.left &&
          placed.right <= region.right &&
          placed.top >= region.top &&
          placed.bottom <= region.bottom;
        if (bounded && !this.overlapsControls(placed.left, placed.top, placed.width, placed.height)) return true;
      }
      return false;
    }

    /* Two kinds of link live here and they must not share a base. In-page
       navigation — history.replaceState, location.assign and the needsRestore
       comparison that chooses between them — resolves against the origin the
       reviewer is actually on: replaceState throws SecurityError on a
       cross-origin URL and aborts its caller mid-method, and assigning one
       walks a reviewer off their own copy onto the published site, where the
       layer may not even be configured. Only a link meant to be handed to
       somebody else carries config.prototypeUrl. */
    pageBase() {
      return httpUrl(location.href) || new URL(location.href);
    }

    shareBase() {
      return httpUrl(this.config.prototypeUrl || location.href) || this.pageBase();
    }

    /* The one place prototypeUrl belongs: an absolute link the reviewer pastes
       to somebody else. It never reaches history or location. */
    shareLink(thread) {
      return this.deepLink(thread, this.shareBase());
    }

    deepLink(thread, base) {
      const anchor = thread.anchor || {};
      const state = readableAnchorState(anchor);
      const root = base || this.pageBase();
      const carried =
        global.protoTools && typeof global.protoTools.carryQS === 'function'
          ? global.protoTools.carryQS(Object.keys(state))
          : '';
      // The whole reference is validated, not anchor.page alone: what reaches
      // location.assign is the resolved concatenation. A refused anchor falls
      // back to the page being viewed, which is derived from location and never
      // from the store, so the fallback cannot be steered.
      const url = navigableUrl((anchor.page || pageName()) + carried, root) || new URL(pageName() + carried, root);
      Object.keys(state)
        .sort()
        .forEach(key => url.searchParams.set(key, state[key]));
      if (anchor.lang) url.searchParams.set('lang', anchor.lang);
      if (anchor.viewport) url.searchParams.set('viewport', anchor.viewport);
      url.hash = 'c=' + encodeURIComponent(thread.id);
      return url;
    }

    needsRestore(thread) {
      const anchor = thread.anchor || {};
      const base = this.pageBase();
      if (pagePath(base) !== safePagePath(anchor.page, base)) return true;
      const state = readableAnchorState(anchor);
      if (Object.keys(state).some(key => qp.get(key) !== String(state[key]))) return true;
      return (
        Boolean(anchor.lang && qp.get('lang') !== anchor.lang) ||
        Boolean(anchor.viewport && qp.get('viewport') !== anchor.viewport)
      );
    }

    /* ---- the discussion seam -------------------------------------------
       A pin is one way to show a thread; a thread listed under the element it
       belongs to is another, and both are the same data. These four methods are
       what a second presentation needs and all it needs: which threads belong
       to an element, their message bodies, and the three writes. They exist
       here rather than in the presentation because the layer is what knows who
       the reviewer is — a second copy of `actor()` would drift from this one
       the first time the stored author shape changed. */

    threadsAt(element) {
      if (!element) return [];
      const selector = selectorFor(element).selector;
      return this.threads.filter(
        thread => thread.anchor && thread.anchor.selector === selector && this.belongsToThisPage(thread)
      );
    }

    /* Message bodies live in a subcollection and reach the browser only on
       demand. openThread also navigates, scrolls and opens a popover, none of
       which a listed thread wants, so the fetch is available on its own. */
    async loadDetail(thread) {
      if (!thread || Array.isArray(thread.messages)) return thread;
      const detail = await privateLoadThreadDetail(this.store, thread.id);
      if (detail) this.setThreads([detail], true);
      return detail || thread;
    }

    async startThread(element, body) {
      const anchor = validateCommentAnchor(anchorFor(element, null, this.config));
      return this.store.add(
        { anchor: anchor, createdBy: actor(this.user) },
        { agent: false, author: actor(this.user), body: body }
      );
    }

    async replyTo(thread, body) {
      if (!thread || thread.status === 'deleting') throw new Error('COMMENTS_THREAD_DELETING');
      return this.store.reply(thread.id, { agent: false, author: actor(this.user), body: body });
    }

    async resolveThread(thread) {
      if (!thread || thread.status === 'deleting') throw new Error('COMMENTS_THREAD_DELETING');
      return this.store.resolve(thread.id, actor(this.user));
    }

    async openThread(thread) {
      if (this.needsRestore(thread)) {
        location.assign(this.deepLink(thread).href);
        return;
      }
      // The address bar is a convenience, never a precondition. A refused
      // replaceState — a sandboxed document, a history quota, a base this
      // origin may not write — must degrade to "the URL was not updated", not
      // to a thread that never opens.
      try {
        history.replaceState(null, '', this.deepLink(thread).href);
      } catch (error) {
        note('deep link not written to history: ' + ((error && error.message) || String(error)));
      }
      const target = elementFor(thread.anchor);
      if (target) {
        target.scrollIntoView({ behavior: 'smooth', block: 'center', inline: 'center' });
        target.classList.add('proto-comment-target');
        global.setTimeout(() => target.classList.remove('proto-comment-target'), 1600);
      }
      const detail = (await privateLoadThreadDetail(this.store, thread.id)) || thread;
      if (detail !== thread) this.setThreads([detail], true);
      this.showComposer(detail);
    }

    openHashThread() {
      const hash = new URLSearchParams(location.hash.replace(/^#/, ''));
      const id = hash.get('c');
      if (!id) return;
      const thread = this.threads.find(item => item.id === id);
      if (!thread) return;
      this.deepLinkHandled = true;
      this.openThread(thread).catch(error => this.showError('This comment could not be opened.', error));
    }

    showError(message, cause) {
      this.cleanupSelection();
      note(message);
      // The reviewer gets the sentence, the console gets the cause. Swallowing
      // it made a rules rejection and a missing document look identical, and
      // the sentence alone cannot tell the two apart.
      if (cause && global.console && global.console.error) {
        global.console.error('[proto-comments] cause:', (cause && cause.code) || '', cause);
      }
      if (!this.popover) return;
      this.popover.hidden = false;
      // The error replaces whatever thread was open, so nothing may still be
      // treated as active: positionPins would otherwise drag this popover back
      // onto that thread's anchor on the next scroll.
      this.activeThread = null;
      const close = document.createElement('button');
      close.type = 'button';
      close.className = 'pc-close';
      close.textContent = '×';
      close.setAttribute('aria-label', 'Close error');
      close.onclick = () => {
        this.popover.hidden = true;
      };
      const header = document.createElement('header');
      header.appendChild(close);
      const error = document.createElement('p');
      error.className = 'pc-error';
      error.textContent = message;
      this.popover.replaceChildren(header, error);
      // An unpositioned error popover inherits the last thread's coordinates,
      // which on a long page put it far below the fold: the reviewer saw a
      // control that did nothing at all. Centre it, like the new-comment
      // composer, and give it a way out.
      this.popover.style.left = '50%';
      this.popover.style.top = '50%';
      this.popover.style.transform = 'translate(-50%, -50%)';
    }
  }

  async function init(input) {
    // This must be the first effect: Figma/export captures have no comment UI.
    if (EXPORT) return null;
    if (location.protocol === 'file:') {
      note('disabled on file://; open the published prototype to sign in.');
      return null;
    }
    const options = optionBag(input);
    const generation = options.overview ? null : ++screenInitGeneration;
    let layer = null;
    try {
      const config = await loadCommentsConfig(options);
      if (!config) {
        note('no comments.config.json; comment layer not started.');
        return null;
      }
      if (generation != null && generation !== screenInitGeneration) return null;
      if (generation != null && activeScreenLayer) activeScreenLayer.destroy();
      const ownsCurrentGeneration = () =>
        generation == null || (generation === screenInitGeneration && activeScreenLayer === layer);
      layer = new CommentLayer(config, options, ownsCurrentGeneration);
      if (generation != null) {
        activeScreenLayer = layer;
        layer.onDestroy = () => {
          if (activeScreenLayer === layer) activeScreenLayer = null;
        };
      }
      const started = await layer.start();
      if (!started || !ownsCurrentGeneration()) {
        layer.destroy();
        return null;
      }
      return layer;
    } catch (error) {
      if (layer) layer.destroy();
      note('not started: ' + ((error && error.message) || 'configuration error'));
      return null;
    }
  }

  const api = { init: init };
  if (global.__PROTO_COMMENTS_TESTING__) {
    api.__test = {
      ANCHOR_FIELDS,
      ANCHOR_LIMITS,
      COMMENTS_CONFIG_FILE,
      COMMENTS_CONFIG_SCHEMA_FILE,
      CommentLayer,
      DETAIL_CONCURRENCY,
      anchorFor,
      anchorCoordinate,
      THREAD_PAGE_SIZE,
      createFirebaseClient,
      hasNextPage: privateHasNextPage,
      loadCommentsConfig,
      loadNextPage: privateLoadNextPage,
      loadThreadDetail: privateLoadThreadDetail,
      navigableUrl,
      optionBag,
      safePageName,
      safePagePath,
      readableAnchorState,
      validateCommentAnchor,
      validateCommentsConfig,
    };
  }
  global.protoComments = api;
})(window);
