(() => {
  const ROMAN_NUMERALS = [
    "", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX",
    "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII"
  ];

  const CN_NUMERALS = [
    "", "一", "二", "三", "四", "五", "六", "七", "八", "九",
    "十", "十一", "十二", "十三", "十四", "十五", "十六", "十七"
  ];

  const state = {
    manifest: null,
    currentDoc: null,
    glossary: [],
    aliasMap: new Map(),
    sortedAliases: [],
    currentChapter: Number(localStorage.getItem("nl_chapter") || 1),
    register: localStorage.getItem("nl_register") || "modern",
    mode: localStorage.getItem("nl_mode") || "parallel",
    theme: localStorage.getItem("nl_theme") || "obsidian",
    fontScale: Number(localStorage.getItem("nl_font_scale") || 0),
    spineCollapsed: localStorage.getItem("nl_spine_collapsed") === "1",
  };

  const els = {
    appLayout: document.getElementById("appLayout"),
    tocList: document.getElementById("tocList"),
    bookProgressFill: document.getElementById("bookProgressFill"),
    bookProgressLabel: document.getElementById("bookProgressLabel"),
    bookCharCount: document.getElementById("bookCharCount"),
    btnToggleSpine: document.getElementById("btnToggleSpine"),
    headBreadcrumb: document.getElementById("headBreadcrumb"),
    regBtns: Array.from(document.querySelectorAll(".reg-btn")),
    modeBtns: Array.from(document.querySelectorAll(".mode-btn")),
    btnThemeToggle: document.getElementById("btnThemeToggle"),
    btnFontDec: document.getElementById("btnFontDec"),
    btnFontInc: document.getElementById("btnFontInc"),
    btnOpenGlossary: document.getElementById("btnOpenGlossary"),
    btnCloseGlossary: document.getElementById("btnCloseGlossary"),
    glossaryBackdrop: document.getElementById("glossaryBackdrop"),
    glossarySearch: document.getElementById("glossarySearch"),
    glossaryList: document.getElementById("glossaryList"),
    bookCanvas: document.getElementById("bookCanvas"),
    chapterRoman: document.getElementById("chapterRoman"),
    chapterTitleZh: document.getElementById("chapterTitleZh"),
    chapterTitleEn: document.getElementById("chapterTitleEn"),
    editionCaption: document.getElementById("editionCaption"),
    spreadRows: document.getElementById("spreadRows"),
    btnPrevChapter: document.getElementById("btnPrevChapter"),
    btnNextChapter: document.getElementById("btnNextChapter"),
  };

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function applyTheme(theme) {
    state.theme = theme;
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("nl_theme", theme);
    els.btnThemeToggle.textContent = theme === "obsidian" ? "☀ 棉纸" : "☾ 永夜";
  }

  function updateEditionCaption() {
    if (!state.currentDoc) return;
    const hasMod = Boolean(state.currentDoc.has_modern);
    if (state.mode === "dual_zh") {
      els.editionCaption.textContent = hasMod
        ? "左栏：古雅史诗珍藏版  ‖  右栏：现代流畅白话版"
        : "本章现代白话版正在精铸中，当前显示古雅史诗版";
    } else if (state.mode === "en") {
      els.editionCaption.textContent = "1912 Standard Ebooks 英文校勘底本";
    } else {
      const effectiveReg = state.register === "modern" && hasMod ? "现代流畅白话版" : "古雅史诗珍藏版";
      els.editionCaption.textContent = `当前中文译风：${effectiveReg}`;
    }
  }

  function applyMode(mode) {
    state.mode = mode;
    els.bookCanvas.setAttribute("data-mode", mode);
    localStorage.setItem("nl_mode", mode);
    els.modeBtns.forEach((b) => {
      b.classList.toggle("active", b.dataset.mode === mode);
    });
    updateEditionCaption();
  }

  function applyRegister(reg, rerender = true) {
    state.register = reg;
    localStorage.setItem("nl_register", reg);
    els.regBtns.forEach((b) => {
      b.classList.toggle("active", b.dataset.reg === reg);
    });
    if (rerender && state.currentDoc) {
      renderCurrentChapterRows();
    }
    updateEditionCaption();
  }

  function applyFontScale(delta) {
    state.fontScale = Math.max(-2, Math.min(4, state.fontScale + delta));
    localStorage.setItem("nl_font_scale", String(state.fontScale));
    const zhPx = 18.5 + state.fontScale * 1.25;
    const enPx = 15.5 + state.fontScale * 1.05;
    document.documentElement.style.setProperty("--font-size-zh", `${zhPx}px`);
    document.documentElement.style.setProperty("--font-size-en", `${enPx}px`);
  }

  function applySpineState() {
    els.appLayout.classList.toggle("spine-collapsed", state.spineCollapsed);
    localStorage.setItem("nl_spine_collapsed", state.spineCollapsed ? "1" : "0");
  }

  function buildGlossaryIndex(glossaryItems) {
    state.glossary = glossaryItems;
    state.aliasMap.clear();
    const aliases = [];
    for (const item of glossaryItems) {
      const list = item.aliases && item.aliases.length ? item.aliases : [item.zh];
      for (const al of list) {
        if (!state.aliasMap.has(al)) {
          state.aliasMap.set(al, item);
          aliases.push(al);
        }
      }
    }
    state.sortedAliases = aliases.sort((a, b) => b.length - a.length);
  }

  function formatPlainMarkup(raw) {
    let html = escapeHtml(raw);
    html = html.replace(/\*([^*]+)\*/g, "<em>$1</em>");
    html = html.replace(/\n+/g, "<br/>");
    return html;
  }

  function formatChineseWithGlossary(raw, isPoem = false) {
    let html = escapeHtml(raw);
    html = html.replace(/\*([^*]+)\*/g, "<em>$1</em>");

    const matchedEntries = [];
    const tokens = [];

    for (const alias of state.sortedAliases) {
      if (matchedEntries.length >= 2) break;
      const entry = state.aliasMap.get(alias);
      if (matchedEntries.some((e) => e.zh === entry.zh)) continue;
      const idx = html.indexOf(alias);
      if (idx !== -1) {
        const placeholder = `__GL_TOKEN_${tokens.length}__`;
        tokens.push({
          placeholder,
          replacement: `<span class="glossary-term" data-term="${escapeHtml(alias)}" tabindex="0">${alias}</span>`,
        });
        html = html.slice(0, idx) + placeholder + html.slice(idx + alias.length);
        matchedEntries.push(entry);
      }
    }

    for (const tk of tokens) {
      html = html.replace(tk.placeholder, tk.replacement);
    }
    if (!isPoem && /\n{2,}/.test(html)) {
      html = html
        .split(/\n{2,}/)
        .map((seg) => `<span class="sub-para">${seg.replace(/\n/g, "<br/>")}</span>`)
        .join("");
    } else {
      html = html.replace(/\n+/g, "<br/>");
    }
    return { html, firstEntry: matchedEntries[0] || null };
  }

  function createMarginCardHtml(kicker, title, desc) {
    return `
      <div class="margin-card">
        <span class="margin-card-kicker">${escapeHtml(kicker)}</span>
        <div class="margin-card-title">${escapeHtml(title)}</div>
        <p class="margin-card-desc">${escapeHtml(desc)}</p>
      </div>
    `;
  }

  function renderToc() {
    if (!state.manifest) return;
    const chapters = state.manifest.chapters;
    const modCount = state.manifest.modern_chapters_count || 0;
    const pct = Math.round((state.manifest.translated_words_en / state.manifest.total_words_en) * 100);
    els.bookProgressFill.style.width = `${pct}%`;

    if (modCount === chapters.length) {
      const dualTotal = (state.manifest.total_chars_zh || 0) + (state.manifest.total_chars_zh_modern || 0);
      els.bookProgressLabel.textContent = `双译本全 17 章 (100%)`;
      els.bookCharCount.textContent = `共 ${dualTotal.toLocaleString()} 字`;
    } else if (modCount > 0) {
      els.bookProgressLabel.textContent = `古雅全17章 · 白话 ${modCount}/17章`;
      els.bookCharCount.textContent = `${(state.manifest.total_chars_zh || 0).toLocaleString()} 字`;
    } else {
      els.bookProgressLabel.textContent = `已精译 17/17 章 (${pct}%)`;
      els.bookCharCount.textContent = `${(state.manifest.total_chars_zh || 0).toLocaleString()} 字`;
    }

    els.tocList.innerHTML = chapters
      .map((ch) => {
        const isActive = ch.chapter === state.currentChapter;
        const cls = ["toc-item", isActive ? "active" : "", !ch.translated ? "pending" : ""]
          .filter(Boolean)
          .join(" ");
        return `
          <button class="${cls}" data-ch="${ch.chapter}" type="button" ${!ch.translated ? "disabled" : ""}>
            <span>第${CN_NUMERALS[ch.chapter]}章 · ${escapeHtml(ch.title_zh)}</span>
            <span class="toc-meta">${ROMAN_NUMERALS[ch.chapter]}</span>
          </button>
        `;
      })
      .join("");

    els.tocList.querySelectorAll(".toc-item").forEach((btn) => {
      btn.addEventListener("click", () => loadChapter(Number(btn.dataset.ch), true));
    });
  }

  function renderCurrentChapterRows() {
    const doc = state.currentDoc;
    if (!doc) return;

    const chNum = doc.chapter;
    const pad = String(chNum).padStart(2, "0");
    const hasMod = Boolean(doc.has_modern);

    // Enable/disable modern pill based on availability
    const modBtn = els.regBtns.find((b) => b.dataset.reg === "modern");
    if (modBtn) {
      modBtn.disabled = !hasMod;
      modBtn.title = hasMod ? "自然好读的现代小说白话译本" : "本章现代白话版正在后台生成中";
    }

    const notesByPara = new Map();
    for (const n of doc.notes || []) {
      if (n.para_id && !notesByPara.has(n.para_id)) {
        notesByPara.set(n.para_id, n);
      }
    }

    const rowsHtml = [];
    let visibleIdx = 0;
    let autoShownGlossaryCount = 0;

    for (let i = 0; i < doc.paragraphs.length; i++) {
      const p = doc.paragraphs[i];
      if (i === 0 && p.en.trim().toLowerCase() === doc.title_en.trim().toLowerCase()) {
        continue;
      }
      visibleIdx += 1;
      const numLabel = `${pad}.${String(visibleIdx).padStart(2, "0")}`;

      const useModernRight =
        state.mode === "dual_zh"
          ? hasMod
          : state.register === "modern" && hasMod;

      const activeZhRaw = useModernRight && p.zh_modern ? p.zh_modern : p.zh;
      const isPoem = (p.en.includes("\n\n") && p.en.split("\n").length >= 6) || (activeZhRaw.match(/\n/g) || []).length >= 4;
      const enHtml = formatPlainMarkup(p.en);
      const classicalColHtml = formatPlainMarkup(p.zh);
      const { html: zhInnerHtml, firstEntry } = formatChineseWithGlossary(activeZhRaw, isPoem);
      const note = notesByPara.get(p.id);

      let defaultMarginHtml = "";
      let zhFinalHtml = zhInnerHtml;

      if (note) {
        zhFinalHtml += `<span class="note-badge" data-note-para="${escapeHtml(p.id)}" title="查看译注">译注</span>`;
        defaultMarginHtml = createMarginCardHtml("译者笺注 · NOTE", note.term || "典故与设定", note.note);
      } else if (firstEntry && autoShownGlossaryCount < 3 && visibleIdx <= 18) {
        defaultMarginHtml = createMarginCardHtml(
          `专名注 · ${firstEntry.en}`,
          firstEntry.zh,
          firstEntry.desc
        );
        autoShownGlossaryCount += 1;
      }

      rowsHtml.push(`
        <article class="para-row" id="${escapeHtml(p.id)}" data-para="${escapeHtml(p.id)}">
          <div class="para-num">${numLabel}</div>
          <p class="para-en ${isPoem ? "para-poem" : ""}">${enHtml}</p>
          <p class="para-classical-col ${isPoem ? "para-poem" : ""}">${classicalColHtml}</p>
          <div class="center-hairline" aria-hidden="true"></div>
          <p class="para-zh ${isPoem ? "para-poem" : ""}">${zhFinalHtml}</p>
          <aside class="margin-slot">${defaultMarginHtml}</aside>
        </article>
      `);
    }

    els.spreadRows.innerHTML = rowsHtml.join("");

    els.spreadRows.querySelectorAll(".glossary-term").forEach((span) => {
      const showTermCard = (ev) => {
        ev.stopPropagation();
        const entry = state.aliasMap.get(span.dataset.term);
        if (!entry) return;
        const row = span.closest(".para-row");
        if (!row) return;
        const slot = row.querySelector(".margin-slot");
        if (slot) {
          slot.innerHTML = createMarginCardHtml(`专名注 · ${entry.en}`, entry.zh, entry.desc);
        }
        els.spreadRows.querySelectorAll(".para-row.focused").forEach((r) => r.classList.remove("focused"));
        row.classList.add("focused");
      };
      span.addEventListener("click", showTermCard);
      span.addEventListener("mouseenter", showTermCard);
    });

    els.spreadRows.querySelectorAll(".note-badge").forEach((badge) => {
      const showNoteCard = (ev) => {
        ev.stopPropagation();
        const note = notesByPara.get(badge.dataset.notePara);
        if (!note) return;
        const row = badge.closest(".para-row");
        const slot = row && row.querySelector(".margin-slot");
        if (slot) {
          slot.innerHTML = createMarginCardHtml("译者笺注 · NOTE", note.term || "典故与设定", note.note);
        }
      };
      badge.addEventListener("click", showNoteCard);
      badge.addEventListener("mouseenter", showNoteCard);
    });

    updateEditionCaption();
  }

  async function loadChapter(chNum, scrollTop = false) {
    const chMeta = state.manifest.chapters.find((c) => c.chapter === chNum);
    if (!chMeta || !chMeta.translated) return;

    state.currentChapter = chNum;
    localStorage.setItem("nl_chapter", String(chNum));
    renderToc();

    const pad = String(chNum).padStart(2, "0");
    const res = await fetch(`./data/chapter-${pad}.json?t=${Date.now()}`);
    const doc = await res.json();
    state.currentDoc = doc;

    const roman = ROMAN_NUMERALS[chNum] || String(chNum);
    els.chapterRoman.textContent = roman;
    els.chapterTitleZh.textContent = doc.title_zh;
    els.chapterTitleEn.textContent = doc.title_en;
    els.headBreadcrumb.textContent = `CHAPTER ${roman} · 第${CN_NUMERALS[chNum]}章 · ${doc.title_zh}`;

    renderCurrentChapterRows();

    const prevMeta = state.manifest.chapters.find((c) => c.chapter === chNum - 1 && c.translated);
    const nextMeta = state.manifest.chapters.find((c) => c.chapter === chNum + 1 && c.translated);
    els.btnPrevChapter.disabled = !prevMeta;
    els.btnNextChapter.disabled = !nextMeta;
    els.btnPrevChapter.textContent = prevMeta
      ? `← 第${CN_NUMERALS[prevMeta.chapter]}章 · ${prevMeta.title_zh}`
      : "← 已是首章";
    els.btnNextChapter.textContent = nextMeta
      ? `第${CN_NUMERALS[nextMeta.chapter]}章 · ${nextMeta.title_zh} →`
      : "已至末章 →";

    if (scrollTop) {
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
  }

  function renderGlossaryDrawer(filterText = "") {
    const q = filterText.trim().toLowerCase();
    const grouped = new Map();
    for (const item of state.glossary) {
      if (
        q &&
        !item.zh.toLowerCase().includes(q) &&
        !item.en.toLowerCase().includes(q) &&
        !item.desc.toLowerCase().includes(q) &&
        !(item.aliases || []).some((a) => a.toLowerCase().includes(q))
      ) {
        continue;
      }
      if (!grouped.has(item.category)) grouped.set(item.category, []);
      grouped.get(item.category).push(item);
    }

    const parts = [];
    for (const [cat, entries] of grouped.entries()) {
      parts.push(`<h3 class="glossary-cat-title">${escapeHtml(cat)}</h3>`);
      for (const e of entries) {
        parts.push(`
          <div class="glossary-entry">
            <div class="glossary-entry-top">
              <span class="glossary-entry-zh">${escapeHtml(e.zh)}</span>
              <span class="glossary-entry-en">${escapeHtml(e.en)}</span>
            </div>
            <p class="glossary-entry-desc">${escapeHtml(e.desc)}</p>
          </div>
        `);
      }
    }
    els.glossaryList.innerHTML = parts.length
      ? parts.join("")
      : `<p style="color:var(--text-muted);font-size:13.5px;">未找到匹配的专有名词。</p>`;
  }

  function bindEvents() {
    els.btnToggleSpine.addEventListener("click", () => {
      state.spineCollapsed = !state.spineCollapsed;
      applySpineState();
    });

    els.regBtns.forEach((btn) => {
      btn.addEventListener("click", () => applyRegister(btn.dataset.reg, true));
    });

    els.modeBtns.forEach((btn) => {
      btn.addEventListener("click", () => applyMode(btn.dataset.mode));
    });

    els.btnThemeToggle.addEventListener("click", () => {
      applyTheme(state.theme === "obsidian" ? "vellum" : "obsidian");
    });

    els.btnFontDec.addEventListener("click", () => applyFontScale(-1));
    els.btnFontInc.addEventListener("click", () => applyFontScale(1));

    els.btnOpenGlossary.addEventListener("click", () => {
      renderGlossaryDrawer(els.glossarySearch.value);
      els.glossaryBackdrop.classList.add("open");
    });

    els.btnCloseGlossary.addEventListener("click", () => {
      els.glossaryBackdrop.classList.remove("open");
    });

    els.glossaryBackdrop.addEventListener("click", (e) => {
      if (e.target === els.glossaryBackdrop) {
        els.glossaryBackdrop.classList.remove("open");
      }
    });

    els.glossarySearch.addEventListener("input", () => {
      renderGlossaryDrawer(els.glossarySearch.value);
    });

    els.btnPrevChapter.addEventListener("click", () => {
      if (state.currentChapter > 1) loadChapter(state.currentChapter - 1, true);
    });

    els.btnNextChapter.addEventListener("click", () => {
      if (state.currentChapter < 17) loadChapter(state.currentChapter + 1, true);
    });

    document.addEventListener("keydown", (e) => {
      if (e.target.tagName === "INPUT") return;
      if (e.key === "Escape") {
        els.glossaryBackdrop.classList.remove("open");
      }
    });
  }

  async function init() {
    applyTheme(state.theme);
    applyRegister(state.register, false);
    applyMode(state.mode);
    applyFontScale(0);
    applySpineState();
    bindEvents();

    const [manifestRes, glossaryRes] = await Promise.all([
      fetch(`./data/manifest.json?t=${Date.now()}`),
      fetch("./data/glossary.json"),
    ]);
    state.manifest = await manifestRes.json();
    const glossaryData = await glossaryRes.json();
    buildGlossaryIndex(glossaryData);

    const requested = state.manifest.chapters.find(
      (c) => c.chapter === state.currentChapter && c.translated
    );
    const firstAvailable = state.manifest.chapters.find((c) => c.translated);
    const startChapter = requested ? requested.chapter : firstAvailable ? firstAvailable.chapter : 1;

    renderToc();
    await loadChapter(startChapter, false);
  }

  init().catch((err) => {
    console.error("Reader init error:", err);
    els.spreadRows.innerHTML = `<p style="text-align:center;color:var(--text-muted);padding:40px;">正在载入章节译文数据…</p>`;
  });
})();
