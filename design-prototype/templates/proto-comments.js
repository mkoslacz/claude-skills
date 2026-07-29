/* ============================================================
   Prototype · stakeholder comments
   ------------------------------------------------------------
   This is deliberately a second, opt-in IIFE beside proto-tools.
   Load comments.config.js, proto-tools.js, then this file after
   protoTools.init(...). A prototype with no config keeps behaving
   as a plain, file://-openable static page.

   The browser store deliberately exposes only five operations:
   list, subscribe, add, reply and resolve. Firebase is the default
   implementation; replacing createFirebaseClient is the swap seam.
   ============================================================ */
(function (global) {
  'use strict';

  const qp = new URLSearchParams(location.search);
  const EXPORT = qp.has('nopanel');
  const FIREBASE_CDN = 'https://www.gstatic.com/firebasejs/10.12.2/';
  const STORE_PRIVATE = new WeakMap();
  const $ = (selector, root) => (root || document).querySelector(selector);
  const $$ = (selector, root) => Array.from((root || document).querySelectorAll(selector));

  function note(message) {
    // A single, quiet line is intentional: absent configuration is normal.
    if (global.console && global.console.info) global.console.info('[proto-comments] ' + message);
  }

  function text(value) {
    return String(value == null ? '' : value).replace(/\s+/g, ' ').trim();
  }

  function iso(value) {
    if (value && typeof value.toDate === 'function') return value.toDate().toISOString();
    return value || new Date().toISOString();
  }

  function actor(user) {
    return {
      uid: user && user.uid || 'unknown',
      name: user && (user.displayName || user.email) || 'Unknown reviewer',
      email: user && user.email || '',
    };
  }

  function optionBag(input) {
    if (!input) return {};
    if (input.config || input.store || input.user || input.signIn) return input;
    return { config: input };
  }

  function commentsConfig(options) {
    return options.config || global.protoCommentsConfig || global.PROTO_COMMENTS_CONFIG || null;
  }

  function escapeCss(value) {
    if (global.CSS && typeof global.CSS.escape === 'function') return global.CSS.escape(String(value));
    return String(value).replace(/([!"#$%&'()*+,./:;<=>?@[\\\]^`{|}~])/g, '\\$1');
  }

  function pageName() {
    const name = location.pathname.split('/').pop();
    return name || 'index.html';
  }

  function stateFromBody(config) {
    const ignored = new Set(['page', 'export', 'commenting']);
    const keys = Array.isArray(config.stateKeys) && config.stateKeys.length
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
        sibling => sibling.tagName === node.tagName,
      );
      parts.unshift(tag + ':nth-of-type(' + (siblings.indexOf(node) + 1) + ')');
      node = node.parentElement;
    }
    return 'body > ' + parts.join(' > ');
  }

  function selectorFor(element) {
    if (element.hasAttribute && element.hasAttribute('data-c')) {
      const value = element.getAttribute('data-c');
      if (value) return { selector: '[data-c="' + escapeCss(value) + '"]', selectorKind: 'data' };
      return { selector: '[data-c]', selectorKind: 'data' };
    }
    if (element.id) return { selector: '#' + escapeCss(element.id), selectorKind: 'id' };
    return { selector: nthPath(element), selectorKind: 'path' };
  }

  function labelFor(element) {
    const labelled = element.getAttribute && (element.getAttribute('aria-label') || element.getAttribute('title'));
    if (labelled) return text(labelled);
    const button = element.closest && element.closest('button, a, [role="button"], label');
    if (button && text(button.textContent)) return text(button.textContent);
    let previous = element;
    while (previous && previous !== document.body) {
      const heading = previous.previousElementSibling && previous.previousElementSibling.matches('h1,h2,h3,h4,h5,h6')
        ? previous.previousElementSibling
        : previous.parentElement && previous.parentElement.querySelector('h1,h2,h3,h4,h5,h6');
      if (heading && text(heading.textContent)) return text(heading.textContent);
      previous = previous.parentElement;
    }
    return text(element.textContent).slice(0, 120) || element.tagName.toLowerCase();
  }

  function anchorFor(element, event, config) {
    const rect = element.getBoundingClientRect();
    const selector = selectorFor(element);
    const clientX = event && event.clientX != null ? event.clientX : rect.left + rect.width / 2;
    const clientY = event && event.clientY != null ? event.clientY : rect.top + rect.height / 2;
    const viewport = config.viewport || document.body.dataset.viewport || (/^m[-.]/.test(pageName()) ? 'mobile' : 'desktop');
    return {
      page: pageName(),
      viewport: viewport === 'mobile' ? 'mobile' : 'desktop',
      lang: document.documentElement.lang || config.lang || 'und',
      state: stateFromBody(config),
      selector: selector.selector,
      selectorKind: selector.selectorKind,
      rx: rect.width ? Math.max(0, Math.min(1, (clientX - rect.left) / rect.width)) : 0.5,
      ry: rect.height ? Math.max(0, Math.min(1, (clientY - rect.top) / rect.height)) : 0.5,
      label: labelFor(element),
      text: text(element.innerText || element.textContent),
    };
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
    return $$('body *').find(element => {
      const candidate = text(element.innerText || element.textContent);
      return candidate === wanted || (wanted.length > 12 && candidate.indexOf(wanted) !== -1);
    }) || null;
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

  async function createFirebaseClient(config) {
    const appApi = await import(FIREBASE_CDN + 'firebase-app.js');
    const authApi = await import(FIREBASE_CDN + 'firebase-auth.js');
    const dbApi = await import(FIREBASE_CDN + 'firebase-firestore.js');
    const firebaseConfig = config.firebase || config.firebaseConfig;
    if (!firebaseConfig || !firebaseConfig.projectId) throw new Error('comments config has no Firebase project');

    const app = appApi.getApps().find(candidate => candidate.options.projectId === firebaseConfig.projectId)
      || appApi.initializeApp(firebaseConfig);
    const auth = authApi.getAuth(app);
    const db = dbApi.getFirestore(app);
    const threads = dbApi.collection(db, 'prototypes', config.prototypeId, 'threads');

    async function readThread(snapshot) {
      const messages = await dbApi.getDocs(dbApi.collection(snapshot.ref, 'messages'));
      return Object.assign({ id: snapshot.id }, snapshot.data(), {
        createdAt: iso(snapshot.data().createdAt),
        resolvedAt: snapshot.data().resolvedAt ? iso(snapshot.data().resolvedAt) : null,
        messages: messages.docs.map(item => messageData(Object.assign({ id: item.id }, item.data())))
          .sort((left, right) => String(left.createdAt).localeCompare(String(right.createdAt))),
      });
    }

    const commentsStore = {
      list: async function list() {
        const snapshot = await dbApi.getDocs(threads);
        return Promise.all(snapshot.docs.map(readThread));
      },
      subscribe: function subscribe(onChange, onError) {
        return dbApi.onSnapshot(threads, async snapshot => {
          try {
            onChange(await Promise.all(snapshot.docs.map(readThread)));
          } catch (error) {
            if (onError) onError(error);
          }
        }, onError);
      },
      add: async function add(thread, message) {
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
          anchor: thread.anchor,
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

    // The five-method adapter stays public. This private detail persists the
    // layer-owned orphan marker without making a sixth backend contract method.
    STORE_PRIVATE.set(commentsStore, {
      setOrphaned: (threadId, orphaned) => dbApi.updateDoc(dbApi.doc(threads, threadId), {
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
          const redirectCodes = new Set(['auth/popup-blocked', 'auth/popup-closed-by-user', 'auth/cancelled-popup-request']);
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

  class CommentLayer {
    constructor(config, options) {
      this.config = config;
      this.options = options;
      this.store = options.store || null;
      this.client = null;
      this.user = options.user || null;
      this.threads = [];
      this.showResolved = false;
      this.activeThread = null;
      this.unsubscribe = null;
      this.deepLinkHandled = false;
      this.toolbar = null;
      this.tray = null;
      this.popover = null;
      this.positionPins = this.positionPins.bind(this);
    }

    async start() {
      this.buildShell();
      if (!this.store) {
        this.client = await createFirebaseClient(this.config);
        this.store = this.client.store;
        this.client.observeUser(user => this.setUser(user));
      } else {
        this.setUser(this.user);
      }
      global.addEventListener('resize', this.positionPins);
      global.addEventListener('scroll', this.positionPins, true);
    }

    buildShell() {
      this.toolbar = document.createElement('aside');
      this.toolbar.className = 'proto-comments-tools';
      this.toolbar.setAttribute('aria-label', 'Prototype comments');
      this.toolbar.innerHTML = '<button type="button" class="pc-signin">Sign in to comment</button>'
        + '<button type="button" class="pc-add" disabled>Add comment</button>'
        + '<label class="pc-filter"><input type="checkbox"> Show resolved</label>';
      this.tray = document.createElement('aside');
      this.tray.className = 'proto-comments-tray';
      this.tray.hidden = true;
      this.popover = document.createElement('section');
      this.popover.className = 'proto-comments-popover';
      this.popover.hidden = true;
      document.body.append(this.toolbar, this.tray, this.popover);
      $('.pc-signin', this.toolbar).onclick = () => this.signIn();
      $('.pc-add', this.toolbar).onclick = () => this.beginSelection();
      $('input', this.toolbar).onchange = event => {
        this.showResolved = event.target.checked;
        this.renderThreads();
      };
    }

    async signIn() {
      try {
        if (this.options.signIn) await this.options.signIn();
        else if (this.client) await this.client.signIn();
      } catch (error) {
        this.showError('Google sign-in could not start. Check the authorised domain and try again.');
      }
    }

    setUser(user) {
      this.user = user || null;
      const signedIn = Boolean(this.user);
      $('.pc-signin', this.toolbar).hidden = signedIn;
      $('.pc-add', this.toolbar).disabled = !signedIn;
      if (signedIn && this.store) this.loadThreads();
    }

    async loadThreads() {
      try {
        this.setThreads(await this.store.list());
        if (this.unsubscribe) this.unsubscribe();
        this.unsubscribe = this.store.subscribe(threads => this.setThreads(threads), error => this.showError(error.message));
      } catch (error) {
        this.showError('Comments are unavailable. Confirm that this account is allowed to review this prototype.');
      }
    }

    setThreads(threads) {
      this.threads = (threads || []).slice().sort((left, right) => String(left.createdAt).localeCompare(String(right.createdAt)));
      this.renderThreads();
      if (!this.deepLinkHandled) this.openHashThread();
    }

    renderThreads() {
      $$('.proto-comment-pin').forEach(pin => pin.remove());
      const detached = [];
      this.threads.forEach(thread => {
        const target = elementFor(thread.anchor);
        if (!target) {
          detached.push(thread);
          if (!thread.orphaned) privateOrphanUpdate(this.store, thread.id, true).catch(() => {});
          return;
        }
        if (thread.orphaned) privateOrphanUpdate(this.store, thread.id, false).catch(() => {});
        if (thread.status === 'resolved' && !this.showResolved) return;
        const pin = document.createElement('button');
        pin.type = 'button';
        pin.className = 'proto-comment-pin' + (thread.status === 'resolved' ? ' resolved' : '');
        pin.dataset.threadId = thread.id;
        pin.setAttribute('aria-label', 'Open comment: ' + (thread.anchor && thread.anchor.label || 'comment'));
        pin.textContent = thread.status === 'resolved' ? '✓' : '●';
        pin.onclick = () => this.openThread(thread);
        document.body.appendChild(pin);
        this.positionPin(pin, target, thread.anchor);
      });
      this.renderDetached(detached);
      this.positionPins();
    }

    positionPin(pin, target, anchor) {
      const rect = target.getBoundingClientRect();
      pin.style.left = (rect.left + rect.width * (Number(anchor.rx) || 0.5)) + 'px';
      pin.style.top = (rect.top + rect.height * (Number(anchor.ry) || 0.5)) + 'px';
    }

    positionPins() {
      $$('.proto-comment-pin').forEach(pin => {
        const thread = this.threads.find(item => item.id === pin.dataset.threadId);
        const target = thread && elementFor(thread.anchor);
        if (thread && target) this.positionPin(pin, target, thread.anchor);
      });
      if (this.activeThread && !this.popover.hidden) this.positionPopover(this.activeThread);
    }

    renderDetached(threads) {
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
        button.onclick = () => this.openThread(thread);
        item.appendChild(button);
        list.appendChild(item);
      });
      this.tray.append(title, detail, list);
    }

    beginSelection() {
      if (!this.user) return;
      document.body.dataset.commenting = '1';
      this.showComposer(null, null, 'Click the place this comment is about.');
      const select = event => {
        if (event.target.closest('.proto-comments-tools, .proto-comments-tray, .proto-comments-popover, .proto-comment-pin')) return;
        event.preventDefault();
        event.stopPropagation();
        document.body.removeAttribute('data-commenting');
        document.removeEventListener('click', select, true);
        this.showComposer(null, anchorFor(event.target, event, this.config));
      };
      document.addEventListener('click', select, true);
    }

    showComposer(thread, anchor, hint) {
      this.activeThread = thread || null;
      this.popover.hidden = false;
      this.popover.replaceChildren();
      const heading = document.createElement('strong');
      heading.textContent = thread ? (thread.anchor && thread.anchor.label || 'Comment') : (hint || 'New comment');
      const close = document.createElement('button');
      close.type = 'button';
      close.className = 'pc-close';
      close.textContent = '×';
      close.setAttribute('aria-label', 'Close comment');
      close.onclick = () => { this.popover.hidden = true; this.activeThread = null; };
      const header = document.createElement('header');
      header.append(heading, close);
      this.popover.appendChild(header);

      if (thread) this.renderMessages(thread);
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
          else await this.store.add({ createdBy: actor(this.user), anchor: anchor }, { author: actor(this.user), body: body, agent: false });
          box.value = '';
          if (!thread) this.popover.hidden = true;
        } catch (error) {
          this.showError('The comment was not saved. Check reviewer access and try again.');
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
          try { await this.store.resolve(thread.id, actor(this.user)); }
          catch (error) { this.showError('This comment could not be resolved.'); }
          finally { resolve.disabled = false; }
        };
        actions.appendChild(resolve);
      }
      this.popover.append(box, actions);
      if (thread) this.positionPopover(thread);
      else {
        this.popover.style.left = '50%';
        this.popover.style.top = '50%';
        this.popover.style.transform = 'translate(-50%, -50%)';
      }
      box.focus();
    }

    renderMessages(thread) {
      const messages = document.createElement('div');
      messages.className = 'pc-messages';
      (thread.messages || []).forEach(message => {
        const item = document.createElement('article');
        const byline = document.createElement('small');
        byline.textContent = (message.author && (message.author.name || message.author.email) || 'Reviewer')
          + ' · ' + new Date(message.createdAt).toLocaleString();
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
      const rect = target.getBoundingClientRect();
      this.popover.style.left = Math.min(global.innerWidth - 18, Math.max(18, rect.left + rect.width * (Number(thread.anchor.rx) || 0.5))) + 'px';
      this.popover.style.top = Math.min(global.innerHeight - 18, Math.max(18, rect.top + rect.height * (Number(thread.anchor.ry) || 0.5))) + 'px';
      this.popover.style.transform = 'translate(-12px, 12px)';
    }

    deepLink(thread) {
      const anchor = thread.anchor || {};
      const base = this.config.prototypeUrl || location.href;
      const carried = global.protoTools && typeof global.protoTools.carryQS === 'function'
        ? global.protoTools.carryQS(Object.keys(anchor.state || {}))
        : '';
      const url = new URL((anchor.page || pageName()) + carried, base);
      Object.keys(anchor.state || {}).sort().forEach(key => url.searchParams.set(key, anchor.state[key]));
      if (anchor.lang) url.searchParams.set('lang', anchor.lang);
      if (anchor.viewport) url.searchParams.set('viewport', anchor.viewport);
      url.hash = 'c=' + encodeURIComponent(thread.id);
      return url;
    }

    needsRestore(thread) {
      const anchor = thread.anchor || {};
      if (pageName() !== anchor.page) return true;
      const state = anchor.state || {};
      if (Object.keys(state).some(key => qp.get(key) !== String(state[key]))) return true;
      return Boolean(anchor.lang && qp.get('lang') !== anchor.lang)
        || Boolean(anchor.viewport && qp.get('viewport') !== anchor.viewport);
    }

    openThread(thread) {
      if (this.needsRestore(thread)) {
        location.assign(this.deepLink(thread).href);
        return;
      }
      history.replaceState(null, '', this.deepLink(thread).href);
      const target = elementFor(thread.anchor);
      if (target) {
        target.scrollIntoView({ behavior: 'smooth', block: 'center', inline: 'center' });
        target.classList.add('proto-comment-target');
        global.setTimeout(() => target.classList.remove('proto-comment-target'), 1600);
      }
      this.showComposer(thread);
    }

    openHashThread() {
      const hash = new URLSearchParams(location.hash.replace(/^#/, ''));
      const id = hash.get('c');
      if (!id) return;
      const thread = this.threads.find(item => item.id === id);
      if (!thread) return;
      this.deepLinkHandled = true;
      this.openThread(thread);
    }

    showError(message) {
      note(message);
      if (!this.popover) return;
      this.popover.hidden = false;
      const error = document.createElement('p');
      error.className = 'pc-error';
      error.textContent = message;
      this.popover.replaceChildren(error);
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
    const config = commentsConfig(options);
    if (!config || !config.prototypeId) {
      note('no comments.config.js; comment layer not started.');
      return null;
    }
    try {
      const layer = new CommentLayer(config, options);
      await layer.start();
      return layer;
    } catch (error) {
      note('not started: ' + (error && error.message || 'configuration error'));
      return null;
    }
  }

  global.protoComments = { init: init };
})(window);
