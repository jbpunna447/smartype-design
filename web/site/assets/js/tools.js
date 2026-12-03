/* SmarType: interactive client-side logic for free web micro-tools. Runs 100% in tab memory. */
(() => {
  const EMPTY_MSG = "Paste or type comma-separated or line-separated notes above.";
  const stripListMarker = (line) =>
    String(line || "").trim().replace(/^(?:[-*•☐☑](?:\s+|$)|\d+[.)](?:\s+|$)|\[\s*[xX]?\s*\](?:\s+|$))/, "").trim();
  const capFirst = (s) => (/^[a-z]/.test(s) && !/^https?:\/\//i.test(s) ? s[0].toUpperCase() + s.slice(1) : s);

  const splitRoughItems = (raw, mode) => {
    const src = String(raw || "").trim();
    if (!src) return [];
    const sep = !/[\r\n;•,]/.test(src) && mode !== "table" ? /\s+-\s+/ : /\r?\n|;|•|,(?!\d{3}\b)/;
    return src.split(sep).map(stripListMarker).filter(Boolean);
  };

  const formatRoughNotes = (raw, mode = "bullets") => {
    const items = splitRoughItems(raw, mode);
    if (!items.length) return { text: EMPTY_MSG, empty: true };
    if (mode === "table") {
      const rows = items.map((item) => {
        const m = item.match(/^([^|:]+?)(?:\s*:\s+|\s+-\s+)(.+)$/);
        const col1 = capFirst((m ? m[1] : item).trim()).replace(/\|/g, "/");
        const col2 = (m ? m[2].trim() : "—").replace(/\|/g, "/");
        return `${col1} | ${col2}`;
      });
      return { text: ["Item | Details", "--- | ---", ...rows].join("\n"), empty: false };
    }
    const lines = items.map((item, i) => {
      const clean = capFirst(item);
      if (mode === "numbered") return `${i + 1}. ${clean}`;
      return mode === "checklist" ? `☐ ${clean}` : `• ${clean}`;
    });
    return { text: lines.join("\n"), empty: false };
  };

  const UNSAFE_CTRL_RE = /[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F-\u009F\u061C\u200E\u200F\u202A-\u202E\u2066-\u2069]/g;
  const LONE_SURROGATE_RE = /[\uD800-\uDBFF](?![\uDC00-\uDFFF])|(?<![\uD800-\uDBFF])[\uDC00-\uDFFF]/g;
  const cleanText = (raw) => String(raw || "").replace(LONE_SURROGATE_RE, "");
  const truncateUtf16Safe = (raw, maxLen) => {
    const s = cleanText(raw);
    if (s.length <= maxLen) return s;
    const cut = s.slice(0, maxLen);
    const last = cut.charCodeAt(cut.length - 1);
    return last >= 0xd800 && last <= 0xdbff ? cut.slice(0, -1) : cut;
  };
  const encodeShareComponent = (value) =>
    encodeURIComponent(truncateUtf16Safe(value, 1000)).replace(/[.!*'()~]/g, (c) => "%" + c.charCodeAt(0).toString(16).toUpperCase().padStart(2, "0"));
  const sanitizeStyleName = (raw) =>
    truncateUtf16Safe(cleanText(raw).replace(/[\r\n\t]+/g, " ").replace(UNSAFE_CTRL_RE, "").trim(), 50).trim();
  const sanitizeStylePrompt = (raw) =>
    truncateUtf16Safe(cleanText(raw).replace(/\r\n?/g, "\n").replace(/\t/g, " ").replace(UNSAFE_CTRL_RE, "").trim(), 150).trim();

  const parseStyleParams = (raw) => {
    const clean = String(raw || "").replace(/^[#?]/, "");
    if (!clean) return null;
    const sp = new URLSearchParams(clean);
    if (!sp.has("n") && !sp.has("p")) return null;
    return { name: sanitizeStyleName(sp.get("n")), prompt: sanitizeStylePrompt(sp.get("p")) };
  };

  const parseSharedStyleLocation = (hash, search) => {
    const src = parseStyleParams(hash) || parseStyleParams(search);
    if (!src || !src.name || !src.prompt) return { valid: false, name: "", prompt: "" };
    return { valid: true, name: src.name, prompt: src.prompt };
  };

  const buildAddStyleDeepLink = (name, prompt) => {
    const n = sanitizeStyleName(name), p = sanitizeStylePrompt(prompt);
    if (!n || !p) return "ui://smartype/custom-style";
    return `ui://smartype/custom-style?name=${encodeShareComponent(n)}&prompt=${encodeShareComponent(p)}`;
  };

  const INVITE_CODE_RE = /^[A-HJ-NP-Z2-9]{8}$/;
  const DEFAULT_INVITE_PLAY_URL =
    "https://play.google.com/store/apps/details?id=bha.keys.smartype&referrer=utm_source%3Dsmartype_web%26utm_medium%3Dcta%26utm_campaign%3Dinvite";

  const normalizeInviteCode = (raw) => {
    const code = String(raw || "").trim().toUpperCase();
    return INVITE_CODE_RE.test(code) ? code : "";
  };

  const parseInviteParams = (raw) => {
    const clean = String(raw || "").replace(/^[#?]/, "");
    if (!clean) return null;
    const sp = new URLSearchParams(clean);
    return sp.has("c") ? sp.get("c") : null;
  };

  const parseInviteLocation = (hash, search) => {
    const fromHash = parseInviteParams(hash);
    const raw = fromHash !== null ? fromHash : parseInviteParams(search);
    const code = normalizeInviteCode(raw);
    return code ? { valid: true, code } : { valid: false, code: "" };
  };

  const buildInvitePlayUrl = (code, fallbackUrl = DEFAULT_INVITE_PLAY_URL) => {
    const norm = normalizeInviteCode(code);
    if (!norm) return fallbackUrl || DEFAULT_INVITE_PLAY_URL;
    const referrer = encodeURIComponent(`utm_source=in_app_referral&utm_medium=share_sheet&st_ref=${norm}`);
    return `https://play.google.com/store/apps/details?id=bha.keys.smartype&referrer=${referrer}`;
  };

  const buildOpenInviteDeepLink = (code) => {
    const norm = normalizeInviteCode(code);
    return norm ? `ui://smartype/invite?code=${norm}` : "ui://smartype/invite";
  };

  const fallbackCopy = (text, done) => {
    const prev = document.activeElement, ta = Object.assign(document.createElement("textarea"), { value: text, readOnly: true });
    ta.style.cssText = "position:fixed;opacity:0;pointer-events:none";
    let ok = false;
    try {
      document.body.appendChild(ta);
      ta.select();
      ok = Boolean(document.execCommand("copy"));
    } catch {
      ok = false;
    } finally {
      ta.remove();
      prev?.focus?.();
    }
    done(ok);
  };

  const copyText = (text, done) => {
    if (!text) return;
    if (typeof navigator !== "undefined" && navigator.clipboard?.writeText) {
      navigator.clipboard.writeText(text).then(() => done(true), () => fallbackCopy(text, done));
    } else {
      fallbackCopy(text, done);
    }
  };

  const syncRow = (row, items, cls, activeIdx, getLabel, onPick) => {
    if (!row) return;
    if (row.children.length !== items.length) {
      const hadFocus = row.contains(document.activeElement);
      row.replaceChildren(...items.map(() => Object.assign(document.createElement("button"), { type: "button" })));
      if (hadFocus && row.children.length) row.children[Math.max(0, Math.min(activeIdx, row.children.length - 1))].focus();
    }
    items.forEach((it, i) => {
      const b = row.children[i], on = i === activeIdx;
      b.className = cls + (on ? " on" : "");
      b.textContent = getLabel(it);
      b.setAttribute("aria-pressed", String(on));
      if (!b._pick) b.addEventListener("click", () => b._pick?.());
      b._pick = () => onPick(i);
    });
  };

  const init = () => {
    const root = document.querySelector("[data-tool]"), dataEl = document.getElementById("tool-data");
    const isHashPreview = root && (root.dataset.tool === "custom-style" || root.dataset.tool === "invite");
    if (!root || (!isHashPreview && !dataEl)) return;
    const cfg = dataEl ? JSON.parse(dataEl.textContent || "{}") : {};
    const copyBtn = root.querySelector("[data-copy]") || root.querySelector("[data-copy-invite-code]");
    const copyLabel = root.querySelector("[data-copy-label]");
    const defaultCopyLabel = copyLabel ? copyLabel.textContent || "Copy" : "Copy";
    const outEl = root.querySelector("[data-output]"), subEl = root.querySelector("[data-sub]"), badgeEl = root.querySelector("[data-badge]");
    let currentCopy = outEl ? outEl.textContent : "", copyTimer = null;
    const setCopy = (next) => {
      if (next !== currentCopy) {
        currentCopy = next;
        clearTimeout(copyTimer);
        if (copyLabel) copyLabel.textContent = defaultCopyLabel;
      }
    };

    copyBtn?.addEventListener("click", () => {
      if (copyBtn.disabled) return;
      copyText(currentCopy, (ok) => {
        if (!ok || !copyLabel) return;
        copyLabel.textContent = "Copied";
        clearTimeout(copyTimer);
        copyTimer = setTimeout(() => { copyLabel.textContent = defaultCopyLabel; }, 1600);
        copyTimer?.unref?.();
      });
    });

    const bindHashPreview = (renderFn) => {
      const skipEl = typeof document !== "undefined" ? document.querySelector('a.skip[href="#main"]') : null;
      const mainEl = typeof document !== "undefined" ? document.getElementById("main") : null;
      skipEl?.addEventListener("click", (e) => {
        if (!mainEl) return;
        e.preventDefault();
        if (!mainEl.hasAttribute("tabindex")) mainEl.setAttribute("tabindex", "-1");
        mainEl.focus();
        if (typeof mainEl.scrollIntoView === "function") mainEl.scrollIntoView();
      });
      if (typeof window !== "undefined" && typeof window.addEventListener === "function") {
        window.addEventListener("hashchange", renderFn);
      }
      renderFn();
    };

    if (root.dataset.tool === "presets") {
      const groups = cfg.groups || [{ label: "", dir: "ltr", lang: "en", outLang: "en", presets: cfg.presets || [] }];
      let gIdx = 0, pIdx = 0, tIdx = 0;
      const groupRow = root.querySelector("[data-group-row]"), presetRow = root.querySelector("[data-preset-row]");
      const toneRow = root.querySelector("[data-tone-row]"), srcEl = root.querySelector("[data-source]");
      const render = () => {
        const g = groups[gIdx] || groups[0], presets = g.presets || [];
        if (pIdx >= presets.length) pIdx = 0;
        const p = presets[pIdx] || { raw: "", tones: [] }, tones = p.tones || [];
        if (tIdx >= tones.length) tIdx = 0;
        const tone = tones[tIdx] || { name: "", out: "", sub: "" };
        if (groups.length > 1) syncRow(groupRow, groups, "tool-tab", gIdx, (gr) => gr.label, (i) => { gIdx = i; pIdx = 0; tIdx = 0; render(); });
        syncRow(presetRow, presets, "tool-tab", pIdx, (pr) => pr.label, (i) => { pIdx = i; render(); });
        syncRow(toneRow, tones, "tool-chip", tIdx, (tn) => tn.name, (i) => { tIdx = i; render(); });
        if (srcEl) { srcEl.textContent = p.raw; srcEl.dir = p.dir || g.dir || "ltr"; srcEl.lang = p.lang || g.lang || "en"; }
        if (badgeEl) badgeEl.textContent = `${tone.name} result`;
        if (outEl) { outEl.textContent = tone.out; outEl.lang = tone.lang || p.outLang || g.outLang || "en"; }
        if (subEl) { subEl.textContent = tone.sub || ""; subEl.hidden = !tone.sub; }
        setCopy(tone.out);
      };
      render();
    } else if (root.dataset.tool === "notes") {
      const presets = cfg.presets || [], modes = cfg.modes || [];
      const presetRow = root.querySelector("[data-preset-row]"), modeRow = root.querySelector("[data-mode-row]"), inputEl = root.querySelector("[data-notes-input]");
      let activePreset = presets.findIndex((pr) => pr.raw === (inputEl ? inputEl.value : "")), activeMode = 0;
      const render = () => {
        const modeObj = modes[activeMode] || { id: "bullets", name: "Bullet points" };
        const res = formatRoughNotes(inputEl ? inputEl.value : "", modeObj.id);
        syncRow(presetRow, presets, "tool-tab", activePreset, (pr) => pr.label, (i) => { activePreset = i; if (inputEl) inputEl.value = presets[i].raw; render(); });
        syncRow(modeRow, modes, "tool-chip", activeMode, (md) => md.name, (i) => { activeMode = i; render(); });
        if (badgeEl) badgeEl.textContent = `${modeObj.name} result`;
        if (outEl) { outEl.textContent = res.text; outEl.dataset.empty = String(res.empty); }
        if (copyBtn) copyBtn.disabled = res.empty;
        setCopy(res.empty ? "" : res.text);
      };
      inputEl?.addEventListener("input", () => { activePreset = -1; render(); });
      render();
    } else if (root.dataset.tool === "custom-style") {
      const validBox = root.querySelector("[data-style-valid]"), emptyBox = root.querySelector("[data-style-empty]");
      const nameEl = root.querySelector("[data-style-name]"), nameCountEl = root.querySelector("[data-style-name-count]");
      const promptCountEl = root.querySelector("[data-style-prompt-count]"), addBtn = root.querySelector("[data-add-style]");
      bindHashPreview(() => {
        const loc = typeof window !== "undefined" && window.location ? window.location : { hash: "", search: "" };
        const parsed = parseSharedStyleLocation(loc.hash, loc.search);
        if (validBox) validBox.hidden = !parsed.valid;
        if (emptyBox) emptyBox.hidden = parsed.valid;
        if (!parsed.valid) {
          if (copyBtn) copyBtn.disabled = true;
          setCopy("");
          return;
        }
        if (nameEl) nameEl.textContent = parsed.name;
        if (nameCountEl) nameCountEl.textContent = `${parsed.name.length} / 50`;
        if (outEl) outEl.textContent = parsed.prompt;
        if (promptCountEl) promptCountEl.textContent = `${parsed.prompt.length} / 150`;
        if (addBtn) addBtn.setAttribute("href", buildAddStyleDeepLink(parsed.name, parsed.prompt));
        if (copyBtn) copyBtn.disabled = false;
        setCopy(parsed.prompt);
      });
    } else if (root.dataset.tool === "invite") {
      const validBox = root.querySelector("[data-invite-valid]"), fallbackBox = root.querySelector("[data-invite-fallback]");
      const codeEl = root.querySelector("[data-invite-code]"), playBtn = root.querySelector("[data-invite-play]");
      const openBtn = root.querySelector("[data-open-invite]");
      const docPlayLinks = typeof document !== "undefined" && typeof document.querySelectorAll === "function"
        ? Array.from(document.querySelectorAll('a[href^="https://play.google.com/store/apps/details?id=bha.keys.smartype"]'))
        : [];
      const playLinks = docPlayLinks.length ? docPlayLinks : (playBtn ? [playBtn] : []);
      const defaultPlayHrefs = playLinks.map((el) => el.getAttribute("href") || el.href || DEFAULT_INVITE_PLAY_URL);
      bindHashPreview(() => {
        const loc = typeof window !== "undefined" && window.location ? window.location : { hash: "", search: "" };
        const parsed = parseInviteLocation(loc.hash, loc.search);
        if (validBox) validBox.hidden = !parsed.valid;
        if (fallbackBox) fallbackBox.hidden = parsed.valid;
        if (!parsed.valid) {
          if (codeEl) codeEl.textContent = "--------";
          playLinks.forEach((el, idx) => el.setAttribute("href", defaultPlayHrefs[idx]));
          if (openBtn) openBtn.setAttribute("href", "ui://smartype/invite");
          if (copyBtn) copyBtn.disabled = true;
          setCopy("");
          return;
        }
        if (codeEl) codeEl.textContent = parsed.code;
        playLinks.forEach((el, idx) => el.setAttribute("href", buildInvitePlayUrl(parsed.code, defaultPlayHrefs[idx])));
        if (openBtn) openBtn.setAttribute("href", buildOpenInviteDeepLink(parsed.code));
        if (copyBtn) copyBtn.disabled = false;
        setCopy(parsed.code);
      });
    }
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      stripListMarker,
      formatRoughNotes,
      encodeShareComponent,
      truncateUtf16Safe,
      parseSharedStyleLocation,
      buildAddStyleDeepLink,
      parseInviteLocation,
      buildInvitePlayUrl,
      buildOpenInviteDeepLink,
    };
  }
  if (typeof document !== "undefined") {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
    else init();
  }
})();
