/* Paper Walkthrough & Audit — Zero-build Markdown + KaTeX + Mermaid SPA router */
(function (root) {
  'use strict';

  var PAGES = [
    { slug: 'index', file: './index.md', title: 'Home', group: 'Guide', status: 'ready' },
    { slug: 'plan', file: './plan.md', title: 'Walkthrough Plan', group: 'Guide', status: 'ready' },
    { slug: 'phase-00-primer', file: './phase-00-primer.md', title: 'Phase 0: Primer & Foundations', group: 'Phases', status: 'planned' },
    { slug: 'final-forensic-audit', file: './final-forensic-audit.md', title: 'Final Forensic Audit', group: 'Forensic Audit', status: 'planned' }
  ];

  var PAGE_MAP = {};
  var READY_PAGES = [];
  for (var p = 0; p < PAGES.length; p++) {
    PAGE_MAP[PAGES[p].slug] = PAGES[p];
    if (PAGES[p].status === 'ready') {
      READY_PAGES.push(PAGES[p]);
    }
  }

  var TOKEN_PREFIX = 'MDPH';
  var TOKEN_SUFFIX = 'END';

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function makeSlugger() {
    var counts = Object.create(null);
    return function slugify(text) {
      var base = String(text || '')
        .toLowerCase()
        .replace(/[^\p{L}\p{N}\s-]/gu, '')
        .trim()
        .replace(/\s+/g, '-')
        .replace(/-+/g, '-');
      if (!base) base = 'section';
      if (Object.prototype.hasOwnProperty.call(counts, base)) {
        counts[base] += 1;
        return base + '-' + counts[base];
      }
      counts[base] = 0;
      return base;
    };
  }

  /*
   * Math-safe pre-parser:
   * 1. Stash fenced code blocks (``` or ~~~) and inline code spans (`...`).
   * 2. Stash display math ($$...$$) and inline math ($...$, respecting \$).
   * Runs in a single left-to-right pass so Markdown never touches math or code,
   * and math delimiters inside code are never misinterpreted.
   */
  function stashProtected(raw) {
    var src = String(raw || '').replace(/\r\n?/g, '\n');
    // Pick a collision-free prefix if the source happens to contain BSDPH.
    var prefix = TOKEN_PREFIX;
    while (src.indexOf(prefix) !== -1) {
      prefix += 'X';
    }

    var tokens = [];
    var out = [];
    var len = src.length;
    var i = 0;

    function pushToken(item) {
      var id = tokens.length;
      tokens.push(item);
      out.push(prefix + id + TOKEN_SUFFIX);
    }

    function isLineStart(pos) {
      if (pos === 0) return true;
      var k = pos - 1;
      while (k >= 0 && (src[k] === ' ' || src[k] === '\t')) k--;
      return k < 0 || src[k] === '\n';
    }

    function findClosingFence(start, ch, minCount) {
      var pos = start;
      while (pos < len) {
        var lineEnd = src.indexOf('\n', pos);
        if (lineEnd === -1) lineEnd = len;
        var line = src.slice(pos, lineEnd);
        var j = 0;
        while (j < line.length && (line[j] === ' ' || line[j] === '\t')) j++;
        var count = 0;
        while (j + count < line.length && line[j + count] === ch) count++;
        if (count >= minCount && line.slice(j + count).trim() === '') {
          return { contentEnd: pos, afterLine: lineEnd < len ? lineEnd + 1 : lineEnd };
        }
        if (lineEnd === len) break;
        pos = lineEnd + 1;
      }
      return null;
    }

    function findClosingDisplayMath(start) {
      var pos = start;
      while (pos < len) {
        var c = src[pos];
        if (c === '\\' && pos + 1 < len) {
          pos += 2;
          continue;
        }
        if (c === '$' && pos + 1 < len && src[pos + 1] === '$') {
          return pos;
        }
        pos += 1;
      }
      return -1;
    }

    function findClosingInlineMath(start) {
      var pos = start;
      while (pos < len) {
        var c = src[pos];
        if (c === '\\' && pos + 1 < len) {
          pos += 2;
          continue;
        }
        if (c === '\n' && pos + 1 < len && src[pos + 1] === '\n') {
          return -1;
        }
        if (c === '$') {
          var prev = src[pos - 1];
          if (prev !== ' ' && prev !== '\t' && prev !== '\n') {
            return pos;
          }
          return -1;
        }
        pos += 1;
      }
      return -1;
    }

    while (i < len) {
      var ch = src[i];

      // 1. Fenced code block
      if ((ch === '`' || ch === '~') && isLineStart(i)) {
        var run = 0;
        while (i + run < len && src[i + run] === ch) run++;
        if (run >= 3) {
          var infoEnd = src.indexOf('\n', i + run);
          if (infoEnd === -1) infoEnd = len;
          var info = src.slice(i + run, infoEnd).trim();
          var bodyStart = infoEnd < len ? infoEnd + 1 : infoEnd;
          var close = findClosingFence(bodyStart, ch, run);
          if (close) {
            var lang = info.split(/\s+/)[0] || '';
            var code = src.slice(bodyStart, close.contentEnd);
            if (code.endsWith('\n')) code = code.slice(0, -1);
            pushToken({ type: 'codeblock', lang: lang.toLowerCase(), code: code });
            i = close.afterLine;
            if (i < len) out.push('\n');
            continue;
          }
        }
      }

      // 2. Inline code span
      if (ch === '`') {
        var ticks = 0;
        while (i + ticks < len && src[i + ticks] === '`') ticks++;
        var search = i + ticks;
        var found = -1;
        while (search < len) {
          if (src[search] === '\n' && search + 1 < len && src[search + 1] === '\n') {
            break;
          }
          if (src[search] === '`') {
            var closeTicks = 0;
            while (search + closeTicks < len && src[search + closeTicks] === '`') closeTicks++;
            if (closeTicks === ticks) {
              found = search;
              break;
            }
            search += closeTicks;
            continue;
          }
          search += 1;
        }
        if (found !== -1) {
          var span = src.slice(i + ticks, found);
          if (span.length >= 2 && span[0] === ' ' && span[span.length - 1] === ' ' && span.trim() !== '') {
            span = span.slice(1, -1);
          }
          pushToken({ type: 'codespan', code: span });
          i = found + ticks;
          continue;
        }
        out.push(src.slice(i, i + ticks));
        i += ticks;
        continue;
      }

      // 3. Escaped dollar sign outside math
      if (ch === '\\' && i + 1 < len && src[i + 1] === '$') {
        out.push('\\$');
        i += 2;
        continue;
      }

      // 4. Display math $$...$$
      if (ch === '$' && i + 1 < len && src[i + 1] === '$') {
        var closeDisplay = findClosingDisplayMath(i + 2);
        if (closeDisplay !== -1) {
          var displayTex = src.slice(i + 2, closeDisplay).trim();
          pushToken({ type: 'math', display: true, tex: displayTex });
          i = closeDisplay + 2;
          continue;
        }
      }

      // 5. Inline math $...$
      if (ch === '$') {
        var next = i + 1 < len ? src[i + 1] : '';
        if (next && next !== '$' && next !== ' ' && next !== '\t' && next !== '\n') {
          var closeInline = findClosingInlineMath(i + 1);
          if (closeInline !== -1) {
            var inlineTex = src.slice(i + 1, closeInline);
            pushToken({ type: 'math', display: false, tex: inlineTex });
            i = closeInline + 1;
            continue;
          }
        }
      }

      out.push(ch);
      i += 1;
    }

    return { text: out.join(''), tokens: tokens, prefix: prefix };
  }

  function renderToken(tok, katexApi) {
    if (tok.type === 'codeblock') {
      if (tok.lang === 'mermaid') {
        return '<div class="mermaid-wrap"><div class="mermaid">' + escapeHtml(tok.code) + '</div></div>';
      }
      var cls = tok.lang ? ' class="language-' + escapeHtml(tok.lang) + '"' : '';
      return '<pre><code' + cls + '>' + escapeHtml(tok.code) + '</code></pre>';
    }
    if (tok.type === 'codespan') {
      return '<code>' + escapeHtml(tok.code) + '</code>';
    }
    if (tok.type === 'math') {
      if (katexApi && typeof katexApi.renderToString === 'function') {
        var html = katexApi.renderToString(tok.tex, {
          displayMode: !!tok.display,
          throwOnError: false,
          strict: false
        });
        return tok.display ? '<div class="math-display">' + html + '</div>' : html;
      }
      var fallback = escapeHtml(tok.tex);
      return tok.display
        ? '<div class="math-display">$$' + fallback + '$$</div>'
        : '<span>$' + fallback + '$</span>';
    }
    return '';
  }

  function restoreProtected(html, tokens, prefix, katexApi) {
    var blockRe = new RegExp('<p>\\s*' + prefix + '(\\d+)' + TOKEN_SUFFIX + '\\s*<\\/p>', 'g');
    var inlineRe = new RegExp(prefix + '(\\d+)' + TOKEN_SUFFIX, 'g');

    var result = html.replace(blockRe, function (match, idxStr) {
      var tok = tokens[Number(idxStr)];
      if (!tok) return match;
      if (tok.type === 'codeblock' || (tok.type === 'math' && tok.display)) {
        return renderToken(tok, katexApi);
      }
      return '<p>' + renderToken(tok, katexApi) + '</p>';
    });

    result = result.replace(inlineRe, function (match, idxStr) {
      var tok = tokens[Number(idxStr)];
      if (!tok) return match;
      return renderToken(tok, katexApi);
    });

    return result;
  }

  function renderMarkdown(raw, markedApi, katexApi) {
    var stashed = stashProtected(raw);
    var parsed = markedApi.parse(stashed.text, { gfm: true, breaks: false });
    return restoreProtected(parsed, stashed.tokens, stashed.prefix, katexApi);
  }

  function parseHash(rawHash, fallbackSlug) {
    var h = String(rawHash || '').replace(/^#/, '');
    if (!h || h === '/') {
      return { slug: 'index', anchor: null, isSamePageAnchor: false };
    }
    if (h[0] === '/') {
      var rest = h.slice(1);
      var hashIdx = rest.indexOf('#');
      var slugPart = hashIdx === -1 ? rest : rest.slice(0, hashIdx);
      var anchorPart = hashIdx === -1 ? null : decodeURIComponent(rest.slice(hashIdx + 1));
      slugPart = slugPart.replace(/^(?:\.\/|\/|docs\/)+/i, '').replace(/\.md$/i, '').replace(/\/+$/, '');
      if (!slugPart) slugPart = 'index';
      return { slug: slugPart, anchor: anchorPart || null, isSamePageAnchor: false };
    }
    return { slug: fallbackSlug || 'index', anchor: decodeURIComponent(h), isSamePageAnchor: true };
  }

  function resolveRelativeMdHref(href, currentSlug) {
    if (!href) return null;
    if (/^(?:https?:|mailto:|tel:|data:|javascript:)/i.test(href)) return null;
    if (href.indexOf('#/') === 0) return null;
    var hashIdx = href.indexOf('#');
    var pathPart = hashIdx === -1 ? href : href.slice(0, hashIdx);
    var anchorPart = hashIdx === -1 ? null : href.slice(hashIdx + 1);
    if (!pathPart && anchorPart) {
      return '#/' + (currentSlug || 'index') + '#' + anchorPart;
    }
    if (!/\.md$/i.test(pathPart)) return null;
    var cleaned = pathPart.replace(/^(?:\.\/|\/|docs\/)+/i, '').replace(/\.md$/i, '').replace(/\/+$/, '');
    if (cleaned === 'index' || cleaned === '') {
      return anchorPart ? '#/index#' + anchorPart : '#/';
    }
    if (Object.prototype.hasOwnProperty.call(PAGE_MAP, cleaned)) {
      return anchorPart ? '#/' + cleaned + '#' + anchorPart : '#/' + cleaned;
    }
    return null;
  }

  // Export pure pipeline functions when loaded under Node for automated checks.
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
      PAGES: PAGES,
      stashProtected: stashProtected,
      restoreProtected: restoreProtected,
      renderMarkdown: renderMarkdown,
      escapeHtml: escapeHtml,
      makeSlugger: makeSlugger,
      parseHash: parseHash,
      resolveRelativeMdHref: resolveRelativeMdHref
    };
  }

  // Stop here if running outside a browser.
  if (typeof window === 'undefined' || typeof document === 'undefined') {
    return;
  }

  var state = {
    currentSlug: null,
    currentAnchor: null,
    mermaidSources: [],
    tocObserver: null,
    loadSeq: 0
  };

  var els = {};

  function getTheme() {
    return document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
  }

  function applyTheme(theme) {
    var t = theme === 'dark' ? 'dark' : 'light';
    document.documentElement.setAttribute('data-theme', t);
    try {
      localStorage.setItem('paper-audit-theme', t);
    } catch (e) {
      // Ignore storage errors in private browsing.
    }
    if (els.themeIcon) els.themeIcon.textContent = t === 'dark' ? '\u2600' : '\u263E';
    if (els.themeLabel) els.themeLabel.textContent = t === 'dark' ? 'Light' : 'Dark';
    renderMermaidDiagrams();
  }

  function renderMermaidDiagrams() {
    if (!window.mermaid || state.mermaidSources.length === 0) return;
    var theme = getTheme() === 'dark' ? 'dark' : 'default';
    window.mermaid.initialize({
      startOnLoad: false,
      theme: theme,
      securityLevel: 'strict'
    });
    var nodes = [];
    for (var i = 0; i < state.mermaidSources.length; i++) {
      var entry = state.mermaidSources[i];
      entry.el.removeAttribute('data-processed');
      entry.el.textContent = entry.source;
      nodes.push(entry.el);
    }
    try {
      var maybePromise = window.mermaid.run({ nodes: nodes });
      if (maybePromise && typeof maybePromise.catch === 'function') {
        maybePromise.catch(function (err) {
          console.error('Mermaid render error:', err);
        });
      }
    } catch (err) {
      console.error('Mermaid render error:', err);
    }
  }

  function buildSidebar() {
    if (!els.sidebarNav) return;
    var groups = [];
    var byGroup = Object.create(null);
    for (var i = 0; i < PAGES.length; i++) {
      var page = PAGES[i];
      if (!byGroup[page.group]) {
        byGroup[page.group] = [];
        groups.push(page.group);
      }
      byGroup[page.group].push(page);
    }

    var html = [];
    for (var g = 0; g < groups.length; g++) {
      var name = groups[g];
      html.push('<div class="nav-group-label">' + escapeHtml(name) + '</div>');
      html.push('<ul class="nav-list">');
      var items = byGroup[name];
      for (var k = 0; k < items.length; k++) {
        var item = items[k];
        html.push('<li class="nav-item">');
        if (item.status === 'ready') {
          var href = item.slug === 'index' ? '#/' : '#/' + item.slug;
          var badgeCls = item.badge === 'Debate'
            ? 'badge-debate'
            : (item.badge === 'Audit'
              ? 'badge-audit'
              : ((item.badge === 'Lean' || item.badge === 'Formal')
                ? 'badge-formal'
                : (item.badge === 'Verdict'
                  ? 'badge-verdict'
                  : (item.badge === 'Final'
                    ? 'badge-final'
                    : (item.badge === 'Log'
                      ? 'badge-log'
                      : ((item.badge === 'Forensics' || item.badge === 'Obfuscation') ? 'badge-forensics' : 'badge-ready'))))));
          var badge = item.badge
            ? '<span class="nav-badge ' + badgeCls + '">' + escapeHtml(item.badge) + '</span>'
            : '';
          html.push(
            '<a class="nav-link" data-slug="' + escapeHtml(item.slug) + '" href="' + href + '">' +
              '<span>' + escapeHtml(item.title) + '</span>' + badge +
            '</a>'
          );
        } else {
          html.push(
            '<span class="nav-planned" aria-disabled="true">' +
              '<span>' + escapeHtml(item.title) + '</span>' +
              '<span class="nav-badge badge-planned">Planned</span>' +
            '</span>'
          );
        }
        html.push('</li>');
      }
      html.push('</ul>');
    }
    els.sidebarNav.innerHTML = html.join('');
  }

  function updateSidebarActive(slug) {
    if (!els.sidebarNav) return;
    var links = els.sidebarNav.querySelectorAll('.nav-link');
    for (var i = 0; i < links.length; i++) {
      var link = links[i];
      if (link.getAttribute('data-slug') === slug) {
        link.classList.add('active');
        link.setAttribute('aria-current', 'page');
      } else {
        link.classList.remove('active');
        link.removeAttribute('aria-current');
      }
    }
  }

  function closeMobileSidebar() {
    if (els.sidebar) els.sidebar.classList.remove('open');
    if (els.backdrop) els.backdrop.hidden = true;
    if (els.menuToggle) els.menuToggle.setAttribute('aria-expanded', 'false');
  }

  function openMobileSidebar() {
    if (els.sidebar) els.sidebar.classList.add('open');
    if (els.backdrop) els.backdrop.hidden = false;
    if (els.menuToggle) els.menuToggle.setAttribute('aria-expanded', 'true');
  }

  function enhanceCallouts(container) {
    var alertMap = {
      NOTE: { cls: 'callout-note', label: 'Note' },
      TIP: { cls: 'callout-tip', label: 'Tip' },
      IMPORTANT: { cls: 'callout-important', label: 'Important' },
      WARNING: { cls: 'callout-warning', label: 'Warning' },
      CAUTION: { cls: 'callout-caution', label: 'Caution' }
    };
    var blockquotes = container.querySelectorAll('blockquote');
    for (var i = 0; i < blockquotes.length; i++) {
      var bq = blockquotes[i];
      var firstP = bq.querySelector(':scope > p');
      if (!firstP) continue;
      var match = firstP.innerHTML.match(/^\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(?:<br\s*\/?>|\n)?/i);
      if (!match) continue;
      var info = alertMap[match[1].toUpperCase()];
      firstP.innerHTML = firstP.innerHTML.slice(match[0].length);
      if (!firstP.textContent.trim() && !firstP.querySelector('*')) {
        firstP.remove();
      }
      var wrapper = document.createElement('div');
      wrapper.className = 'callout ' + info.cls;
      var titleEl = document.createElement('div');
      titleEl.className = 'callout-title';
      titleEl.textContent = info.label;
      wrapper.appendChild(titleEl);
      while (bq.firstChild) wrapper.appendChild(bq.firstChild);
      bq.replaceWith(wrapper);
    }
  }

  function wrapTables(container) {
    var tables = container.querySelectorAll('table');
    for (var i = 0; i < tables.length; i++) {
      var table = tables[i];
      if (table.parentElement && table.parentElement.classList.contains('table-wrap')) continue;
      var wrap = document.createElement('div');
      wrap.className = 'table-wrap';
      table.parentNode.insertBefore(wrap, table);
      wrap.appendChild(table);
    }
  }

  function getHeadingLabel(el) {
    var clone = el.cloneNode(true);
    var removable = clone.querySelectorAll('.katex-mathml, .heading-anchor');
    for (var i = 0; i < removable.length; i++) {
      removable[i].remove();
    }
    return clone.textContent.replace(/\s+/g, ' ').trim();
  }

  function assignHeadingIdsAndBuildToc(container) {
    if (state.tocObserver) {
      state.tocObserver.disconnect();
      state.tocObserver = null;
    }

    var slugify = makeSlugger();
    var headings = container.querySelectorAll('h1, h2, h3, h4');
    var tocItems = [];

    for (var i = 0; i < headings.length; i++) {
      var h = headings[i];
      var label = getHeadingLabel(h);
      var id = h.id || slugify(label);
      h.id = id;

      if (h.tagName === 'H2' || h.tagName === 'H3') {
        tocItems.push({ id: id, text: label, depth: h.tagName === 'H3' ? 3 : 2, el: h });
      }

      if (!h.querySelector('.heading-anchor')) {
        var anchor = document.createElement('a');
        anchor.className = 'heading-anchor';
        anchor.href = '#/' + state.currentSlug + '#' + id;
        anchor.setAttribute('aria-label', 'Link to section ' + label);
        anchor.textContent = '#';
        h.appendChild(anchor);
      }
    }

    if (!els.tocNav) return;
    if (tocItems.length === 0) {
      els.tocNav.innerHTML = '<p class="toc-empty">No sections</p>';
      return;
    }

    var list = document.createElement('ul');
    list.className = 'toc-list';
    for (var t = 0; t < tocItems.length; t++) {
      var item = tocItems[t];
      var li = document.createElement('li');
      li.className = 'toc-item depth-' + item.depth;
      var a = document.createElement('a');
      a.className = 'toc-link';
      a.href = '#/' + state.currentSlug + '#' + item.id;
      a.setAttribute('data-toc-id', item.id);
      a.textContent = item.text;
      li.appendChild(a);
      list.appendChild(li);
    }
    els.tocNav.innerHTML = '';
    els.tocNav.appendChild(list);

    if ('IntersectionObserver' in window) {
      var activeMap = Object.create(null);
      state.tocObserver = new IntersectionObserver(function (entries) {
        for (var e = 0; e < entries.length; e++) {
          activeMap[entries[e].target.id] = entries[e].isIntersecting;
        }
        var currentId = null;
        for (var j = 0; j < tocItems.length; j++) {
          if (activeMap[tocItems[j].id]) {
            currentId = tocItems[j].id;
            break;
          }
        }
        if (currentId) {
          highlightTocLink(currentId);
        }
      }, { rootMargin: '-72px 0px -65% 0px', threshold: [0, 1] });

      for (var m = 0; m < tocItems.length; m++) {
        state.tocObserver.observe(tocItems[m].el);
      }
    }
  }

  function highlightTocLink(id) {
    if (!els.tocNav) return;
    var links = els.tocNav.querySelectorAll('.toc-link');
    for (var i = 0; i < links.length; i++) {
      var l = links[i];
      if (l.getAttribute('data-toc-id') === id) {
        l.classList.add('active');
      } else {
        l.classList.remove('active');
      }
    }
  }

  function buildPager(slug) {
    if (!els.pager) return;
    var idx = -1;
    for (var i = 0; i < READY_PAGES.length; i++) {
      if (READY_PAGES[i].slug === slug) {
        idx = i;
        break;
      }
    }
    if (idx === -1) {
      els.pager.innerHTML = '';
      return;
    }
    var parts = [];
    if (idx > 0) {
      var prev = READY_PAGES[idx - 1];
      var prevHref = prev.slug === 'index' ? '#/' : '#/' + prev.slug;
      parts.push(
        '<a class="pager-link pager-prev" href="' + prevHref + '">' +
          '<span class="pager-dir">&larr; Previous</span>' +
          '<span class="pager-title">' + escapeHtml(prev.title) + '</span>' +
        '</a>'
      );
    }
    if (idx + 1 < READY_PAGES.length) {
      var next = READY_PAGES[idx + 1];
      parts.push(
        '<a class="pager-link pager-next" href="#/' + escapeHtml(next.slug) + '">' +
          '<span class="pager-dir">Next &rarr;</span>' +
          '<span class="pager-title">' + escapeHtml(next.title) + '</span>' +
        '</a>'
      );
    }
    els.pager.innerHTML = parts.join('');
  }

  function rewriteContentLinks(container) {
    var links = container.querySelectorAll('a[href]');
    for (var i = 0; i < links.length; i++) {
      var link = links[i];
      var rawHref = link.getAttribute('href');
      var routed = resolveRelativeMdHref(rawHref, state.currentSlug);
      if (routed) {
        link.setAttribute('href', routed);
      }
    }
  }

  function scrollToAnchor(anchor) {
    if (!anchor) return false;
    var target = document.getElementById(anchor);
    if (!target) {
      // Try case-insensitive or slugified fallback.
      var slug = makeSlugger()(anchor);
      target = document.getElementById(slug);
    }
    if (target) {
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      highlightTocLink(target.id);
      return true;
    }
    return false;
  }

  function interceptLinkClicks(event) {
    var target = event.target && event.target.nodeType === 1
      ? event.target
      : (event.target && event.target.parentElement);
    if (!target || typeof target.closest !== 'function') return;
    var link = target.closest('a');
    if (!link) return;
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    if (link.target && link.target !== '_self') return;
    var rawHref = link.getAttribute('href');
    if (!rawHref) return;

    var routed = resolveRelativeMdHref(rawHref, state.currentSlug);
    if (routed) {
      event.preventDefault();
      closeMobileSidebar();
      if (window.location.hash === routed) {
        var parsedRouted = parseHash(routed, state.currentSlug);
        if (parsedRouted.anchor) {
          scrollToAnchor(parsedRouted.anchor);
        } else {
          window.scrollTo({ top: 0, behavior: 'smooth' });
        }
      } else {
        window.location.hash = routed;
      }
      return;
    }

    if (rawHref.indexOf('#/') === 0) {
      closeMobileSidebar();
      var parsedHash = parseHash(rawHref, state.currentSlug);
      var currentParsed = parseHash(window.location.hash, state.currentSlug);
      if (parsedHash.slug === state.currentSlug &&
          (window.location.hash === rawHref || (rawHref === '#/' && (!window.location.hash || window.location.hash === '#/' || currentParsed.slug === 'index' && !parsedHash.anchor)))) {
        event.preventDefault();
        if (parsedHash.anchor) {
          scrollToAnchor(parsedHash.anchor);
        } else {
          window.scrollTo({ top: 0, behavior: 'smooth' });
        }
      }
    }
  }

  function loadPage(slug, anchor) {
    var page = PAGE_MAP[slug];
    if (!page || page.status !== 'ready') {
      state.currentSlug = null;
      els.content.innerHTML =
        '<div class="error-box">' +
          '<strong>Page not available yet.</strong> ' +
          '<code>' + escapeHtml(slug) + '</code> is either not published or still planned. ' +
          'Return to <a href="#/">Home</a>.' +
        '</div>';
      els.pager.innerHTML = '';
      if (els.tocNav) els.tocNav.innerHTML = '<p class="toc-empty">No sections</p>';
      updateSidebarActive(null);
      return;
    }

    state.currentSlug = page.slug;
    state.currentAnchor = anchor;
    state.loadSeq += 1;
    var reqId = state.loadSeq;
    updateSidebarActive(page.slug);
    document.title = page.slug === 'index' ? 'Paper Walkthrough' : page.title + ' — Paper Walkthrough';
    els.content.innerHTML = '<p class="loading">Loading ' + escapeHtml(page.title) + '&hellip;</p>';
    state.mermaidSources = [];

    var fetchOpts = { cache: 'no-cache' };
    var controller = typeof AbortController !== 'undefined' ? new AbortController() : null;
    var timeoutId = null;
    if (controller) {
      fetchOpts.signal = controller.signal;
      timeoutId = setTimeout(function () {
        controller.abort();
      }, 15000);
    }

    fetch(page.file, fetchOpts)
      .then(function (res) {
        if (!res.ok) throw new Error('HTTP ' + res.status + ' while loading ' + page.file);
        return res.text();
      })
      .then(function (md) {
        if (timeoutId !== null) {
          clearTimeout(timeoutId);
          timeoutId = null;
        }
        if (reqId !== state.loadSeq) return;
        if (!window.marked) {
          throw new Error('Marked library failed to load from CDN.');
        }
        var html = renderMarkdown(md, window.marked, window.katex);
        els.content.innerHTML = html;

        rewriteContentLinks(els.content);
        enhanceCallouts(els.content);
        wrapTables(els.content);
        assignHeadingIdsAndBuildToc(els.content);
        buildPager(page.slug);

        // Capture Mermaid sources before rendering so theme toggles can re-render cleanly.
        var mermaidEls = els.content.querySelectorAll('.mermaid');
        state.mermaidSources = [];
        for (var i = 0; i < mermaidEls.length; i++) {
          state.mermaidSources.push({
            el: mermaidEls[i],
            source: mermaidEls[i].textContent
          });
        }
        renderMermaidDiagrams();

        if (anchor) {
          requestAnimationFrame(function () {
            scrollToAnchor(anchor);
          });
        } else {
          window.scrollTo({ top: 0, behavior: 'auto' });
        }
      })
      .catch(function (err) {
        if (timeoutId !== null) {
          clearTimeout(timeoutId);
          timeoutId = null;
        }
        if (reqId !== state.loadSeq) return;
        var msg = (err && err.name === 'AbortError')
          ? 'Request timed out after 15 seconds. Try hard-refreshing (Ctrl+F5).'
          : (err && err.message ? err.message : String(err));
        els.content.innerHTML =
          '<div class="error-box">' +
            '<strong>Could not load <code>' + escapeHtml(page.file) + '</code>.</strong><br/>' +
            escapeHtml(msg) +
          '</div>';
        els.pager.innerHTML = '';
      });
  }

  function handleRoute() {
    var route = parseHash(window.location.hash, state.currentSlug);
    if (route.isSamePageAnchor && route.anchor && state.currentSlug) {
      scrollToAnchor(route.anchor);
      return;
    }
    if (route.slug === state.currentSlug) {
      if (route.anchor) {
        scrollToAnchor(route.anchor);
      } else {
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }
      return;
    }
    loadPage(route.slug, route.anchor);
  }

  function init() {
    els.fileNotice = document.getElementById('file-notice');
    els.menuToggle = document.getElementById('menu-toggle');
    els.themeToggle = document.getElementById('theme-toggle');
    els.themeIcon = document.getElementById('theme-icon');
    els.themeLabel = document.getElementById('theme-label');
    els.sidebar = document.getElementById('sidebar');
    els.sidebarNav = document.getElementById('sidebar-nav');
    els.backdrop = document.getElementById('sidebar-backdrop');
    els.content = document.getElementById('content');
    els.pager = document.getElementById('pager');
    els.tocNav = document.getElementById('toc-nav');

    if (window.location.protocol === 'file:' && els.fileNotice) {
      els.fileNotice.hidden = false;
    }

    buildSidebar();
    applyTheme(getTheme());

    if (els.themeToggle) {
      els.themeToggle.addEventListener('click', function () {
        applyTheme(getTheme() === 'dark' ? 'light' : 'dark');
      });
    }

    if (els.menuToggle) {
      els.menuToggle.addEventListener('click', function () {
        if (els.sidebar && els.sidebar.classList.contains('open')) {
          closeMobileSidebar();
        } else {
          openMobileSidebar();
        }
      });
    }

    if (els.backdrop) {
      els.backdrop.addEventListener('click', closeMobileSidebar);
    }

    document.addEventListener('click', interceptLinkClicks);
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') closeMobileSidebar();
    });
    window.addEventListener('hashchange', handleRoute);

    handleRoute();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})(typeof globalThis !== 'undefined' ? globalThis : this);
