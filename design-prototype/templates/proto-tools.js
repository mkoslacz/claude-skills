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

   Complete prototypes also pass an `actions` block to `init()`. It binds the
   controls to a generated implementation-spec plus the canonical validator
   API; a caller-owned action map is refused. Each handler must complete the
   contract's observable effect through one of the supplied effect helpers.
   ============================================================ */
(function (global) {
  "use strict";

  const ACTION_EFFECT_KINDS = new Set([
    "navigation",
    "state_mutation",
    "validated_workflow",
    "download",
    "rendered_result",
  ]);
  const VARIANT_KEYS = [
    "lang",
    "viewport",
    "auth",
    "density",
    "inventory",
    "state",
  ];
  const INTERACTIVE_CONTROL_SELECTOR = [
    "[data-action-id]",
    "[data-terminal]",
    "[data-prototype-only]",
    "a[href]",
    "area[href]",
    "button",
    "input:not([type='hidden'])",
    "select",
    "textarea",
    "summary",
    "[role='button']",
    "[role='link']",
    "[role='menuitem']",
    "[role='option']",
    "[role='switch']",
    "[role='checkbox']",
    "[role='tab']",
    "[contenteditable='true']",
    "[tabindex]:not([tabindex='-1'])",
    "[onclick]",
  ].join(",");
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const qp = new URLSearchParams(location.search);
  const EXPORT = qp.has("nopanel");
  const REVIEWER_CONTROL_TYPES = new Set(["comments"]);
  const reviewerControlMounts = new Map();
  let panelRoot = null;

  function actionError(code, message) {
    const error = new Error(code + ": " + message);
    error.name = "PrototypeActionError";
    error.code = code;
    return error;
  }

  function attribute(node, name) {
    return node && typeof node.getAttribute === "function"
      ? node.getAttribute(name)
      : null;
  }

  function actionId(node) {
    return String(attribute(node, "data-action-id") || "").trim();
  }

  function isVisibleControl(node) {
    if (!node || node.hidden || attribute(node, "aria-hidden") === "true")
      return false;
    if (
      node.style &&
      (node.style.display === "none" || node.style.visibility === "hidden")
    )
      return false;
    if (typeof global.getComputedStyle === "function") {
      const style = global.getComputedStyle(node);
      if (style && (style.display === "none" || style.visibility === "hidden"))
        return false;
    }
    return true;
  }

  function forbiddenControlReason(control) {
    const href = String(attribute(control, "href") || "").trim();
    const label = String(
      control.textContent || attribute(control, "aria-label") || "",
    ).trim();
    if (attribute(control, "data-terminal") !== null)
      return "uses the generic data-terminal marker";
    if (attribute(control, "data-prototype-only") !== null)
      return "is labelled prototype-only";
    if (control.disabled || attribute(control, "aria-disabled") === "true")
      return "is disabled";
    if (href === "#" || /^javascript:/i.test(href))
      return "has a generic terminal href";
    if (/\b(?:in prototype|prototype only|demo only)\b/i.test(label))
      return "has generic prototype copy";
    return null;
  }

  function activeRecord(record) {
    return record && record.lifecycle === "active";
  }

  function actionRoot() {
    return document;
  }

  function isPrototypeChrome(node) {
    return Boolean(
      node &&
      typeof node.closest === "function" &&
      node.closest(".proto-tools"),
    );
  }

  function interactiveControls(root) {
    return $$(INTERACTIVE_CONTROL_SELECTOR, root)
      .filter(isVisibleControl)
      .filter((node) => !isPrototypeChrome(node));
  }

  function requireCanonicalBinding(cfg) {
    const contractApi = cfg.contractApi || global.productContractApi;
    const projectionApi =
      cfg.projectionApi || global.productContractProjectionApi;
    const projection = cfg.projection;
    const contractMethods = [
      "validateContract",
      "normaliseContract",
      "digestContract",
      "assertVisibleActionEquality",
      "visibleActionInventory",
    ];
    if (
      !contractApi ||
      !Array.isArray(contractApi.RECORD_COLLECTIONS) ||
      contractMethods.some((name) => typeof contractApi[name] !== "function")
    ) {
      throw actionError(
        "ACTION_CANONICAL_API_REQUIRED",
        "bind the full product-contract validator and digest API",
      );
    }
    if (
      !projectionApi ||
      typeof projectionApi.generatedPayload !== "function" ||
      typeof projectionApi.projectionDigest !== "function"
    ) {
      throw actionError(
        "ACTION_PROJECTION_API_REQUIRED",
        "bind the generated implementation-spec projection API",
      );
    }
    if (
      !projection ||
      projection._generated !== true ||
      projection.projectionType !== "implementation-spec" ||
      !projection.contract ||
      !projection.canonicalContract ||
      !projection.records ||
      !projection.stableIds ||
      typeof projection.projectionDigest !== "string"
    ) {
      throw actionError(
        "ACTION_CANONICAL_PROJECTION_REQUIRED",
        "bind the complete generated implementation-spec projection",
      );
    }

    let contract;
    try {
      contract = contractApi.normaliseContract(
        contractApi.validateContract(projection.canonicalContract),
      );
    } catch (error) {
      throw actionError(
        "ACTION_CANONICAL_CONTRACT_INVALID",
        error && error.message
          ? error.message
          : "canonical contract is invalid",
      );
    }
    const digest = contractApi.digestContract(contract);
    const metadata = projection.contract;
    if (
      metadata.contractId !== contract.contractId ||
      metadata.schemaVersion !== contract.schemaVersion ||
      metadata.revision !== contract.revision ||
      metadata.digest !== digest
    ) {
      throw actionError(
        "ACTION_CANONICAL_METADATA_STALE",
        "projection contract ID, schema, revision or digest differs from the validator result",
      );
    }
    const expected = projectionApi.generatedPayload(contract);
    if (
      projection.projectionDigest !==
        projectionApi.projectionDigest(projection) ||
      JSON.stringify(projection) !== JSON.stringify(expected)
    ) {
      throw actionError(
        "ACTION_CANONICAL_PROJECTION_STALE",
        "projection is not the complete generated view of the validated contract",
      );
    }
    try {
      contractApi.assertVisibleActionEquality(
        contract,
        contractApi.visibleActionInventory(contract),
      );
    } catch (error) {
      throw actionError(
        "ACTION_CANONICAL_INVENTORY_INVALID",
        error && error.message
          ? error.message
          : "canonical visible-action inventory is invalid",
      );
    }
    return { contract, contractApi, projection };
  }

  function observedVariant(root) {
    const body = document.body || root;
    const dataset = (body && body.dataset) || {};
    return {
      lang: (document.documentElement && document.documentElement.lang) || "",
      viewport: dataset.viewport || "",
      auth: dataset.auth || "",
      density: dataset.density || "",
      inventory: dataset.inventory || dataset.inv || "",
      state: dataset.state || "",
    };
  }

  function canonicalVariant(value) {
    if (!value || typeof value !== "object" || Array.isArray(value)) {
      throw actionError(
        "ACTION_VARIANT_REQUIRED",
        "declare the URL and DOM state for every relevant action variant",
      );
    }
    const variant = {};
    for (const key of VARIANT_KEYS) {
      const valueForKey = String(value[key] || "").trim();
      if (!valueForKey) {
        throw actionError(
          "ACTION_VARIANT_REQUIRED",
          key + " needs a canonical default",
        );
      }
      variant[key] = valueForKey;
    }
    return variant;
  }

  function queryVariant(key, params) {
    const source = params || qp;
    const direct = source.get(key);
    return direct !== null
      ? direct
      : key === "inventory"
        ? source.get("inv")
        : null;
  }

  function liveQuery() {
    const current = global.location || location;
    return current && typeof current.search === "string"
      ? new URLSearchParams(current.search)
      : new URLSearchParams(qp.toString());
  }

  function setVariantOnDom(key, value, root) {
    if (key === "lang") {
      if (!document.documentElement)
        throw actionError(
          "ACTION_VARIANT_DOM_UNAVAILABLE",
          "document language is unavailable",
        );
      document.documentElement.lang = value;
      return;
    }
    const body = document.body || root;
    if (!body || !body.dataset)
      throw actionError(
        "ACTION_VARIANT_DOM_UNAVAILABLE",
        "document body state is unavailable",
      );
    body.dataset[key] = value;
    if (key === "inventory") body.dataset.inv = value;
  }

  function setVariantQuery(key, value, switches) {
    const usesInventoryAlias =
      key === "inventory" &&
      (switches || []).some((sw) => sw && sw.key === "inv");
    qp.set(usesInventoryAlias ? "inv" : key, value);
  }

  function replaceVariantQuery() {
    if (!global.history || typeof global.history.replaceState !== "function")
      return;
    const current = global.location || location;
    const search = qp.toString();
    const path = (current && current.pathname) || "";
    const hash = (current && current.hash) || "";
    try {
      global.history.replaceState(
        null,
        "",
        path + (search ? "?" + search : "") + hash,
      );
    } catch (_) {
      // Execution re-reads location.search and refuses the unsynchronized DOM state.
    }
  }

  function establishActionVariant(cfg, beforeSwitches, switches, root) {
    const defaults = canonicalVariant(cfg.variant);
    const afterSwitches = observedVariant(root);
    const effective = {};
    let queryChanged = false;
    for (const key of VARIANT_KEYS) {
      const query = queryVariant(key);
      const before = beforeSwitches[key];
      if (query !== null && before && query !== before) {
        throw actionError(
          "ACTION_VARIANT_MISMATCH",
          key + " differs between the supplied URL and DOM",
        );
      }
      if (query === null && before && before !== defaults[key]) {
        throw actionError(
          "ACTION_VARIANT_MISMATCH",
          key + " has a non-default DOM value without its URL parameter",
        );
      }
      const value = query || before || afterSwitches[key] || defaults[key];
      if (afterSwitches[key] && afterSwitches[key] !== value) {
        throw actionError(
          "ACTION_VARIANT_DEFAULT_MISMATCH",
          key + " switch/default differs from the canonical action default",
        );
      }
      setVariantOnDom(key, value, root);
      if (query === null) {
        setVariantQuery(key, value, switches);
        queryChanged = true;
      }
      effective[key] = value;
    }
    if (queryChanged) replaceVariantQuery();
    return Object.assign({}, cfg, { variant: effective });
  }

  function runtimeVariant(cfg, root) {
    /* The declaration proves a complete canonical default exists. The live
       state intentionally comes from the synchronized URL+DOM pair: panel
       switches may change it after binding, so freezing the binding-time
       values would make the next action stale. */
    canonicalVariant(cfg.variant);
    const actual = canonicalVariant(observedVariant(root));
    const query = liveQuery();
    for (const key of VARIANT_KEYS) {
      if (queryVariant(key, query) !== actual[key]) {
        throw actionError(
          "ACTION_VARIANT_MISMATCH",
          key + " must agree across the live URL and DOM action state",
        );
      }
    }
    return Object.freeze(actual);
  }

  function assertActionContract(cfg) {
    cfg = cfg || {};
    const canonical = requireCanonicalBinding(cfg);
    const contract = canonical.contract;
    const root = actionRoot();
    if (!cfg.screenId)
      throw actionError("ACTION_SCREEN_REQUIRED", "screenId is required");
    const screen = contract.screens.find(
      (record) => record.id === cfg.screenId && activeRecord(record),
    );
    if (!screen)
      throw actionError(
        "ACTION_SCREEN_UNKNOWN",
        cfg.screenId + " is not an active contract screen",
      );

    const controls = interactiveControls(root);
    for (const control of controls) {
      const id = actionId(control);
      const forbidden = forbiddenControlReason(control);
      if (!id) {
        throw actionError(
          "ACTION_ID_MISSING",
          "a visible interactive control has no stable ID" +
            (forbidden ? " and " + forbidden : ""),
        );
      }
      if (forbidden)
        throw actionError(
          "ACTION_CONTROL_UNAVAILABLE",
          id + " " + forbidden + "; remove it or implement it",
        );
    }

    const observed = controls.map(actionId);
    if (new Set(observed).size !== observed.length) {
      throw actionError(
        "ACTION_INVENTORY_DUPLICATE",
        "every visible data-action-id must occur exactly once",
      );
    }
    const actionById = new Map(
      contract.actions
        .filter(activeRecord)
        .map((action) => [action.id, action]),
    );
    const expected = (screen.visibleActionIds || []).filter((id) => {
      const action = actionById.get(id);
      return !cfg.stateId || (action && action.fromStateId === cfg.stateId);
    });
    const missing = expected.filter((id) => !observed.includes(id));
    const extra = observed.filter((id) => !expected.includes(id));
    if (missing.length || extra.length) {
      throw actionError(
        "ACTION_INVENTORY_MISMATCH",
        "missing: " +
          (missing.join(", ") || "(none)") +
          "; extra: " +
          (extra.join(", ") || "(none)"),
      );
    }

    const behaviors = cfg.behaviors || {};
    const behaviorIds = Object.keys(behaviors).sort();
    const expectedSorted = expected.slice().sort();
    if (behaviorIds.join("\0") !== expectedSorted.join("\0")) {
      throw actionError(
        "ACTION_BEHAVIOR_MISMATCH",
        "behavior IDs must equal the visible action inventory for " +
          cfg.screenId,
      );
    }

    const plans = new Map();
    expected.forEach((id) => {
      const action = actionById.get(id);
      if (!action || action.visibility !== "visible") {
        throw actionError(
          "ACTION_NOT_VISIBLE",
          id + " is not an active visible canonical action",
        );
      }
      const effect = action.observableEffect || {};
      if (!ACTION_EFFECT_KINDS.has(effect.kind)) {
        throw actionError(
          "ACTION_EFFECT_INVALID",
          id + " has no supported observable effect",
        );
      }
      if (
        !Array.isArray(action.useCaseStepRefs) ||
        action.useCaseStepRefs.length === 0
      ) {
        throw actionError(
          "ACTION_USE_CASE_MISSING",
          id + " has no canonical use-case step",
        );
      }
      const behavior = behaviors[id];
      if (!behavior || typeof behavior.execute !== "function") {
        throw actionError(
          "ACTION_BEHAVIOR_INVALID",
          id + " needs an execute function",
        );
      }
      const steps = action.useCaseStepRefs.map((ref) => {
        const useCase = (contract.useCases || []).find(
          (record) => record.id === ref.useCaseId && activeRecord(record),
        );
        const step =
          useCase &&
          (useCase.steps || []).find(
            (record) => record.id === ref.stepId && activeRecord(record),
          );
        if (!step || step.actionId !== id) {
          throw actionError(
            "ACTION_USE_CASE_MISMATCH",
            id + " has a stale use-case step reference",
          );
        }
        return { useCase: useCase, step: step };
      });
      plans.set(id, { action: action, behavior: behavior, steps: steps });
    });
    return {
      actionIds: expected.slice(),
      canonical: canonical,
      controls: controls,
      plans: plans,
      root: root,
    };
  }

  function bindActions(cfg) {
    cfg = cfg || {};
    const audited = assertActionContract(cfg);
    const state = cfg.state || {};

    async function execute(id, event) {
      const plan = audited.plans.get(id);
      const control = audited.controls.find((node) => actionId(node) === id);
      if (!plan || !control)
        throw actionError(
          "ACTION_NOT_BOUND",
          id + " is not bound on this screen",
        );
      if (event && typeof event.preventDefault === "function")
        event.preventDefault();
      control.dataset.actionStatus = "running";
      const effects = [];
      let confirmations = 0;

      const target = () => {
        const declaration = plan.behavior.target;
        const node =
          typeof declaration === "string"
            ? $(declaration, audited.root)
            : declaration;
        if (!node)
          throw actionError(
            "ACTION_TARGET_MISSING",
            id + " cannot resolve its observable target",
          );
        return node;
      };
      const beforeTarget = (node) =>
        String(node.textContent == null ? "" : node.textContent);
      const changedTarget = (node, value, code) => {
        const before = beforeTarget(node);
        const rendered =
          typeof value === "string" ? value : JSON.stringify(value);
        if (!rendered || before === rendered)
          throw actionError(code, id + " produced no fresh visible output");
        node.textContent = rendered;
        if ("hidden" in node) node.hidden = false;
        return rendered;
      };
      const effect = (kind, evidence) => {
        effects.push({
          kind: kind,
          targetRef: plan.action.observableEffect.targetRef,
          evidence: evidence,
        });
      };

      try {
        /* Re-read the synchronized variant for every invocation. A panel
           switch changes the review state after handlers were bound. */
        const variant = runtimeVariant(cfg, audited.root);
        const context = Object.freeze({
          action: plan.action,
          useCaseSteps: Object.freeze(plan.steps.slice()),
          variant: variant,
          state: state,
          navigate: (destination) => {
            if (
              !destination ||
              destination === "#" ||
              /^javascript:/i.test(destination)
            ) {
              throw actionError(
                "ACTION_NAVIGATION_INVALID",
                id + " needs a real destination",
              );
            }
            if (typeof cfg.navigate === "function") cfg.navigate(destination);
            else if (
              global.location &&
              typeof global.location.assign === "function"
            )
              global.location.assign(destination);
            else
              throw actionError(
                "ACTION_NAVIGATION_UNAVAILABLE",
                id + " cannot navigate in this runtime",
              );
            effect("navigation", destination);
          },
          mutateState: (patch, options) => {
            if (!patch || typeof patch !== "object" || Array.isArray(patch)) {
              throw actionError(
                "ACTION_STATE_INVALID",
                id + " needs an object state patch",
              );
            }
            const changed = Object.keys(patch).filter(
              (key) => state[key] !== patch[key],
            );
            if (changed.length === 0)
              throw actionError(
                "ACTION_STALE_OUTPUT",
                id + " did not mutate state",
              );
            Object.assign(state, patch);
            const persistKey =
              options &&
              Object.prototype.hasOwnProperty.call(options, "persistKey")
                ? options.persistKey
                : "proto";
            if (persistKey) {
              try {
                localStorage.setItem(persistKey, JSON.stringify(state));
              } catch (_) {
                throw actionError(
                  "ACTION_PERSISTENCE_FAILED",
                  id + " could not persist state",
                );
              }
            }
            effect("state_mutation", changed);
          },
          validatedWorkflow: (result) => {
            result = result || {};
            const node = target();
            if (result.valid === false) {
              if (!Array.isArray(result.errors) || result.errors.length === 0) {
                throw actionError(
                  "ACTION_VALIDATION_EMPTY",
                  id + " rejected input without a visible error",
                );
              }
              changedTarget(
                node,
                result.errors.join("\n"),
                "ACTION_STALE_OUTPUT",
              );
              if (typeof control.setAttribute === "function")
                control.setAttribute("aria-invalid", "true");
            } else if (result.valid === true) {
              changedTarget(node, result.result, "ACTION_STALE_OUTPUT");
              if (typeof control.setAttribute === "function")
                control.setAttribute("aria-invalid", "false");
            } else {
              throw actionError(
                "ACTION_VALIDATION_INVALID",
                id + " must report valid true or false",
              );
            }
            effect("validated_workflow", result.valid);
          },
          download: (filename, content, mimeType) => {
            if (!filename || content == null || String(content).length === 0) {
              throw actionError(
                "ACTION_DOWNLOAD_INVALID",
                id + " needs a named non-empty artifact",
              );
            }
            const artifact = {
              filename: filename,
              content: content,
              mimeType: mimeType || "application/octet-stream",
            };
            if (typeof cfg.download === "function") cfg.download(artifact);
            else {
              if (
                !global.Blob ||
                !global.URL ||
                typeof global.URL.createObjectURL !== "function"
              ) {
                throw actionError(
                  "ACTION_DOWNLOAD_UNAVAILABLE",
                  id + " cannot create a browser download",
                );
              }
              const href = global.URL.createObjectURL(
                new global.Blob([content], { type: artifact.mimeType }),
              );
              const link = document.createElement("a");
              link.href = href;
              link.download = filename;
              link.hidden = true;
              document.body.appendChild(link);
              link.click();
              link.remove();
              global.URL.revokeObjectURL(href);
            }
            effect("download", filename);
          },
          renderResult: (value) => {
            const node = target();
            effect(
              "rendered_result",
              changedTarget(node, value, "ACTION_STALE_OUTPUT"),
            );
          },
          notify: (message) => {
            confirmations += 1;
            if (typeof cfg.notify === "function") cfg.notify(message);
          },
        });
        await plan.behavior.execute(context);
        if (effects.length === 0) {
          throw actionError(
            confirmations ? "ACTION_TOAST_ONLY" : "ACTION_NO_OP",
            id + " completed without a real effect",
          );
        }
        if (
          effects.some(
            (item) => item.kind !== plan.action.observableEffect.kind,
          )
        ) {
          throw actionError(
            "ACTION_EFFECT_MISMATCH",
            id +
              " executed " +
              effects.map((item) => item.kind).join(", ") +
              " but declares " +
              plan.action.observableEffect.kind,
          );
        }
        control.dataset.actionStatus = "completed";
        return Object.freeze({
          actionId: id,
          effects: Object.freeze(effects.slice()),
          confirmations: confirmations,
        });
      } catch (error) {
        control.dataset.actionStatus = "failed";
        throw error;
      }
    }

    audited.controls.forEach((control) => {
      const id = actionId(control);
      const handler = (event) => execute(id, event);
      if (typeof control.addEventListener === "function")
        control.addEventListener("click", handler);
      else control.onclick = handler;
    });
    return Object.freeze({
      actionIds: Object.freeze(audited.actionIds.slice()),
      execute: execute,
    });
  }

  /* keys carried from page to page so switching language or view keeps the demo state */
  function carryQS(keys) {
    const out = new URLSearchParams();
    (keys || []).forEach((k) => {
      const v = qp.get(k);
      if (v != null) out.set(k, v);
    });
    const s = out.toString();
    return s ? "?" + s : "";
  }

  /* a switch's value: URL wins (export/deep-link), then localStorage, then default.
     In export mode localStorage is skipped entirely — an export must be a pure
     function of the URL, or a click made an hour ago leaks into the Figma frames. */
  function initialValue(sw) {
    const key = sw.key === "inv" ? "inventory" : sw.key;
    const fromUrl = VARIANT_KEYS.includes(key)
      ? queryVariant(key)
      : qp.get(sw.key);
    if (fromUrl) return fromUrl;
    if (sw.persist && !EXPORT) {
      try {
        const v = localStorage.getItem("proto:" + sw.key);
        if (v) return v;
      } catch (e) {}
    }
    return sw.default != null ? sw.default : sw.options[0] && sw.options[0][0];
  }

  function apply(sw, value, fire) {
    const canonicalKey = sw.key === "inv" ? "inventory" : sw.key;
    const next = String(value);
    document.body.dataset[sw.key] = next;
    if (VARIANT_KEYS.includes(canonicalKey)) {
      setVariantOnDom(canonicalKey, next, document);
      setVariantQuery(canonicalKey, next, [sw]);
      replaceVariantQuery();
    }
    if (sw.persist) {
      try {
        localStorage.setItem("proto:" + sw.key, value);
      } catch (e) {}
    }
    if (fire && sw.onChange) sw.onChange(value);
  }

  function langFromPage() {
    const ls = $(".langswitch");
    if (!ls) return null;
    const options = $$("a", ls).map((a) => ({
      code: (a.dataset.lang || a.textContent.trim()).toLowerCase(),
      label: a.textContent.trim(),
      href: a.getAttribute("href"),
      on: a.classList.contains("on"),
    }));
    return options.length > 1 ? { options } : null;
  }

  /* Keep an entry's own URL parameters (a use case's state, for example) and
     add only carried panel parameters it did not already specify. */
  function withCarryQS(href, carried) {
    const raw = String(href || "");
    if (!carried) return raw;
    const hashAt = raw.indexOf("#");
    const beforeHash = hashAt === -1 ? raw : raw.slice(0, hashAt);
    const hash = hashAt === -1 ? "" : raw.slice(hashAt);
    const queryAt = beforeHash.indexOf("?");
    const path = queryAt === -1 ? beforeHash : beforeHash.slice(0, queryAt);
    const query = new URLSearchParams(
      queryAt === -1 ? "" : beforeHash.slice(queryAt + 1),
    );
    new URLSearchParams(String(carried).replace(/^\?/, "")).forEach(
      (value, key) => {
        if (!query.has(key)) query.set(key, value);
      },
    );
    const serialized = query.toString();
    return path + (serialized ? "?" + serialized : "") + hash;
  }

  /* Generated deep links must open the interactive page even if an old file
     accidentally contained the export-only flag. */
  function withoutQueryParam(href, key) {
    const raw = String(href || "");
    const hashAt = raw.indexOf("#");
    const beforeHash = hashAt === -1 ? raw : raw.slice(0, hashAt);
    const hash = hashAt === -1 ? "" : raw.slice(hashAt);
    const queryAt = beforeHash.indexOf("?");
    if (queryAt === -1) return raw;
    const path = beforeHash.slice(0, queryAt);
    const query = new URLSearchParams(beforeHash.slice(queryAt + 1));
    query.delete(key);
    const serialized = query.toString();
    return path + (serialized ? "?" + serialized : "") + hash;
  }

  /* The panel used to fetch changelog/use-case JSON and re-render it inside a
     lazily-toggled sheet — a second, cramped rendering of content that already
     has a dedicated page with its own affordances (discussion, thumbnails,
     grouping). `pageLinkConfig` normalises a switch's config the same three
     ways `sheetConfig` used to (`true` | string href | object override), but
     the result is a link to that page instead of a fetch target. */
  function pageLinkConfig(value, defaults) {
    if (typeof value === "string")
      return Object.assign({}, defaults, { href: value });
    if (value === true) return Object.assign({}, defaults);
    if (value && typeof value === "object" && !Array.isArray(value)) {
      return Object.assign({}, defaults, value, {
        href: value.href || defaults.href,
      });
    }
    return null;
  }

  function reviewerControlError(code, message) {
    const error = new Error(code + ": " + message);
    error.name = "PrototypeReviewerControlError";
    error.code = code;
    return error;
  }

  /* Optional review features get one narrow extension boundary. Callers name a
     known control family and receive only its fixed controls; they cannot pass
     HTML, nodes, labels or a product component into the debug panel. */
  function mountReviewerControls(type, callbacks) {
    if (!REVIEWER_CONTROL_TYPES.has(type)) {
      throw reviewerControlError(
        "REVIEWER_CONTROLS_UNKNOWN",
        String(type || "(missing)") + " is not a known reviewer-control family",
      );
    }
    if (EXPORT || !panelRoot) {
      throw reviewerControlError(
        "REVIEWER_CONTROLS_PANEL_REQUIRED",
        "call protoTools.init() normally before mounting reviewer controls",
      );
    }
    const callbackNames = ["add", "loadOlder", "showResolved", "signIn"];
    if (
      !callbacks ||
      typeof callbacks !== "object" ||
      Array.isArray(callbacks) ||
      Object.keys(callbacks).sort().join("\0") !==
        callbackNames.slice().sort().join("\0") ||
      callbackNames.some((name) => typeof callbacks[name] !== "function")
    ) {
      throw reviewerControlError(
        "REVIEWER_CONTROLS_CALLBACKS_INVALID",
        "comments controls require exactly the known callbacks",
      );
    }
    const previous = reviewerControlMounts.get(type);
    if (previous) previous.destroy();

    const root = document.createElement("section");
    root.className = "pt-reviewer-controls pt-comments-controls";
    root.setAttribute("aria-label", "Prototype comments");
    root.innerHTML =
      '<span class="pt-lbl">Screen comments</span>' +
      '<div class="pt-comment-actions">' +
      '<button type="button" class="pc-signin">Sign in to comment</button>' +
      '<button type="button" class="pc-add" disabled>Add comment</button>' +
      '<button type="button" class="pc-more" hidden>Load older comments</button>' +
      '<label class="pc-filter"><input type="checkbox"> Show resolved</label>' +
      "</div>";
    panelRoot.appendChild(root);

    const controls = {
      add: $(".pc-add", root),
      loadOlder: $(".pc-more", root),
      resolved: $(".pc-filter input", root),
      signIn: $(".pc-signin", root),
    };
    controls.signIn.onclick = callbacks.signIn;
    controls.add.onclick = callbacks.add;
    controls.loadOlder.onclick = callbacks.loadOlder;
    controls.resolved.onchange = (event) =>
      callbacks.showResolved(Boolean(event.target.checked));
    const mount = {
      bounds: function bounds() {
        const rect = root.getBoundingClientRect();
        return Object.freeze({
          bottom: rect.bottom,
          height: rect.height,
          left: rect.left,
          right: rect.right,
          top: rect.top,
          width: rect.width,
        });
      },
      destroy: function destroy() {
        if (reviewerControlMounts.get(type) === mount)
          reviewerControlMounts.delete(type);
        controls.signIn.onclick = null;
        controls.add.onclick = null;
        controls.loadOlder.onclick = null;
        controls.resolved.onchange = null;
        if (typeof root.remove === "function") root.remove();
        else if (root.parentElement) root.parentElement.removeChild(root);
      },
      setLoadOlderVisible: function setLoadOlderVisible(visible) {
        controls.loadOlder.hidden = !visible;
      },
      setSignedIn: function setSignedIn(signedIn) {
        controls.signIn.hidden = Boolean(signedIn);
        controls.add.disabled = !signedIn;
      },
    };
    reviewerControlMounts.set(type, mount);
    return Object.freeze(mount);
  }

  function init(cfg) {
    cfg = cfg || {};
    const actionCfg = cfg.actions || null;
    const root = actionRoot();
    const beforeSwitches = actionCfg ? observedVariant(root) : null;
    const switches = (cfg.switches || []).filter((s) => !s.when || s.when());

    /* Establish URL/default state before an action audit or handler may observe it. */
    switches.forEach((sw) => apply(sw, initialValue(sw), false));
    const effectiveActionCfg = actionCfg
      ? establishActionVariant(actionCfg, beforeSwitches, switches, root)
      : null;

    const visibleControls = interactiveControls(root);
    if (cfg.noActions === true) {
      if (actionCfg)
        throw actionError(
          "ACTION_NO_ACTIONS_CONFLICT",
          "a complete action surface cannot declare both actions and noActions",
        );
      if (visibleControls.length)
        throw actionError(
          "ACTION_NO_ACTIONS_INVALID",
          "noActions is only valid when the product surface has no visible controls",
        );
    } else if (effectiveActionCfg) {
      bindActions(effectiveActionCfg);
    } else if (visibleControls.length) {
      throw actionError(
        "ACTION_BINDING_REQUIRED",
        "a visible interactive product surface requires a canonical actions binding",
      );
    }
    const changelog = pageLinkConfig(cfg.changelog, {
      href: "changelog.html",
      label: (cfg.labels && cfg.labels.changelog) || "Changelog",
    });
    const usecases = pageLinkConfig(cfg.usecases, {
      href: "usecases.html",
      label: (cfg.labels && cfg.labels.usecases) || "Use cases",
    });
    const comments = pageLinkConfig(cfg.comments, {
      href: "comments.html",
      label: (cfg.labels && cfg.labels.comments) || "Comments",
    });
    /* ---- export mode: no panel, defaults applied, fixed bars join the flow ---- */
    if (qp.get("nopanel")) {
      document.body.dataset.export = "1";
      switches.forEach((sw) => {
        if (sw.onChange) sw.onChange(document.body.dataset[sw.key]);
      });
      return;
    }

    switches.forEach((sw) => {
      if (sw.onChange) sw.onChange(document.body.dataset[sw.key]);
    });

    const qs = carryQS(cfg.carry);
    const box = document.createElement("div");
    box.className = "proto-tools" + (cfg.raised ? " up" : "");
    const seg = (cls, items, attrs) =>
      '<div class="pt-seg ' +
      cls +
      '" ' +
      (attrs || "") +
      ">" +
      items +
      "</div>";
    const btn = (attrs, label, on) =>
      '<span class="pt-b' +
      (on ? " on" : "") +
      '" ' +
      attrs +
      ">" +
      label +
      "</span>";
    const lnk = (href, label, on) =>
      '<a class="pt-b' +
      (on ? " on" : "") +
      '" href="' +
      href +
      qs +
      '">' +
      label +
      "</a>";
    const row = (label, inner) =>
      '<div class="pt-row"><span class="pt-lbl">' +
      label +
      "</span>" +
      inner +
      "</div>";

    let html =
      '<div class="pt-h">' + (cfg.title || "Prototype · settings") + "</div>";

    /* ---- language: explicit config, else discovered from the page's own switcher ---- */
    const lang = cfg.lang || langFromPage();
    if (lang && lang.options.length > 1) {
      const cur = lang.current || (lang.options.find((o) => o.on) || {}).code;
      html += row(
        (cfg.labels && cfg.labels.language) || "Language",
        seg(
          "pt-lang",
          lang.options
            .map((o) => lnk(o.href, o.label, o.code === cur || o.on))
            .join(""),
        ),
      );
    }

    /* ---- desktop ↔ mobile: on a wide screen there is no other way to reach the
           phone screens, and the reviewer must be able to get back ---- */
    if (cfg.view && cfg.view.desktop && cfg.view.mobile) {
      const onDesktop = (cfg.view.current || "desktop") === "desktop";
      html += row(
        (cfg.labels && cfg.labels.view) || "View",
        seg(
          "pt-view",
          (onDesktop
            ? btn('data-view="desktop"', "Desktop", true)
            : lnk(cfg.view.desktop, "Desktop", false)) +
            (onDesktop
              ? lnk(
                  cfg.view.mobile,
                  (cfg.labels && cfg.labels.mobile) || "Mobile",
                  false,
                )
              : btn(
                  'data-view="mobile"',
                  (cfg.labels && cfg.labels.mobile) || "Mobile",
                  true,
                )),
        ),
      );
    }

    /* ---- the rest: one segmented control per switch ---- */
    switches.forEach((sw, i) => {
      html += row(
        sw.label,
        seg(
          "pt-sw",
          sw.options
            .map(([v, label]) =>
              btn(
                'data-v="' + v + '" title="' + label + '"',
                sw.short ? String(v).toUpperCase() : label,
                document.body.dataset[sw.key] === String(v),
              ),
            )
            .join(""),
          'data-sw="' + i + '"',
        ),
      );
    });

    /* ---- review pages: the panel sends the reviewer to the page built for
           each, instead of re-rendering its content in-panel. withCarryQS
           carries the demo state set in the panel across the hop; the target
           is run through withoutQueryParam first so a caller-supplied href
           that already carries the export flag does not travel with it. ---- */
    const reviewPages = [changelog, usecases, comments].filter(Boolean);
    if (reviewPages.length) {
      html += row(
        (cfg.labels && cfg.labels.reviewPages) || "Review pages",
        seg(
          "pt-pages",
          reviewPages
            .map(
              (p) =>
                '<a class="pt-b" href="' +
                withCarryQS(withoutQueryParam(p.href, "nopanel"), qs) +
                '">' +
                p.label +
                "</a>",
            )
            .join(""),
        ),
      );
    }

    html += '<span class="pt-min" role="button" aria-label="Collapse">–</span>';
    box.innerHTML = html;
    document.body.appendChild(box);
    panelRoot = box;

    $$(".pt-sw", box).forEach((segEl) => {
      const sw = switches[+segEl.dataset.sw];
      $$(".pt-b", segEl).forEach(
        (b) =>
          (b.onclick = () => {
            apply(sw, b.dataset.v, true);
            $$(".pt-b", segEl).forEach((x) =>
              x.classList.toggle("on", x === b),
            );
          }),
      );
    });
    $(".pt-min", box).onclick = () => box.classList.toggle("mini");
  }

  global.protoTools = {
    init: init,
    carryQS: carryQS,
    assertActionContract: assertActionContract,
    bindActions: bindActions,
    mountReviewerControls: mountReviewerControls,
  };
})(window);
