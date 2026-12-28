/* readme-refit project page — theme toggle, motion pause, copy buttons,
   toolkit tabs, REFIT/DRAFT/AUDIT mode picker, 80-direction atlas explorer,
   reveal on scroll, scroll progress, nav spy. */
(function () {
  'use strict';
  var root = document.documentElement;

  /* ---------- theme: auto -> light -> dark ---------- */
  var THEME_KEY = 'rrf-theme';
  var themeBtn = document.getElementById('themeBtn');
  var THEME_LABEL = { auto: '主题：自动', light: '主题：浅色', dark: '主题：深色' };
  var THEME_ORDER = ['auto', 'light', 'dark'];
  var theme = 'auto';
  try { theme = localStorage.getItem(THEME_KEY) || 'auto'; } catch (e) { theme = 'auto'; }
  if (THEME_ORDER.indexOf(theme) < 0) theme = 'auto';

  function applyTheme(next) {
    theme = next;
    if (theme === 'auto') root.removeAttribute('data-theme');
    else root.setAttribute('data-theme', theme);
    document.querySelectorAll('picture[data-art] source').forEach(function (source) {
      source.media = theme === 'auto' ? '(prefers-color-scheme: dark)' : (theme === 'dark' ? 'all' : 'not all');
    });
    if (themeBtn) {
      themeBtn.textContent = THEME_LABEL[theme];
      themeBtn.setAttribute('aria-label', THEME_LABEL[theme] + '，点击切换');
    }
    try { localStorage.setItem(THEME_KEY, theme); } catch (e) { /* storage blocked */ }
  }
  applyTheme(theme);
  if (themeBtn) {
    themeBtn.addEventListener('click', function () {
      applyTheme(THEME_ORDER[(THEME_ORDER.indexOf(theme) + 1) % THEME_ORDER.length]);
    });
  }

  /* ---------- motion pause ---------- */
  var motionBtn = document.getElementById('motionBtn');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function setMotion(paused) {
    root.classList.toggle('motion-paused', paused);
    if (motionBtn) {
      motionBtn.textContent = paused ? '动效：关' : '动效：开';
      motionBtn.setAttribute('aria-pressed', paused ? 'true' : 'false');
    }
  }
  setMotion(!!reduce);
  if (motionBtn) {
    motionBtn.addEventListener('click', function () {
      setMotion(!root.classList.contains('motion-paused'));
    });
  }

  /* ---------- copy buttons ---------- */
  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand('copy'); resolve(); } catch (err) { reject(err); }
      document.body.removeChild(ta);
    });
  }
  Array.prototype.forEach.call(document.querySelectorAll('.copy[data-copy]'), function (btn) {
    var idle = btn.textContent;
    btn.addEventListener('click', function () {
      copyText(btn.getAttribute('data-copy')).then(function () {
        btn.textContent = '已复制';
      }).catch(function () {
        btn.textContent = '请手动复制';
      }).then(function () {
        setTimeout(function () { btn.textContent = idle; }, 1600);
      });
    });
  });

  function esc(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  /* ---------- toolkit tabs (all panels stay visible without JS) ---------- */
  var tabs = document.getElementById('toolkitTabs');
  if (tabs) {
    var tabBtns = tabs.querySelectorAll('.tab-btn');
    var panels = tabs.querySelectorAll('.tab-panel');
    function selectTab(name) {
      Array.prototype.forEach.call(tabBtns, function (b) {
        b.setAttribute('aria-pressed', b.getAttribute('data-tab') === name ? 'true' : 'false');
      });
      Array.prototype.forEach.call(panels, function (p) {
        if (p.getAttribute('data-panel') === name) p.removeAttribute('hidden');
        else p.setAttribute('hidden', '');
      });
    }
    Array.prototype.forEach.call(tabBtns, function (b) {
      b.addEventListener('click', function () { selectTab(b.getAttribute('data-tab')); });
    });
    selectTab('refs');
  }

  /* ---------- REFIT / DRAFT / AUDIT mode picker ---------- */
  var MODES = {
    refit: {
      title: 'REFIT · 保留原文的翻新（默认）',
      when: '<strong>已有 README</strong>，想美化 / 排版 / 加插图 / 整理徽章 / 深色适配',
      rule: '<strong>内容锁</strong>：只做 P0 呈现 + P1 增量；P2 文本修改先征得同意',
      out: '新 README + 可选 <code>assets/editorial/*</code> + 内容锁与变更报告'
    },
    draft: {
      title: 'DRAFT · 没有 README 时从零写',
      when: '没有 README，或用户明确要求「按仓库写一份」',
      rule: '只写<strong>仓库可证实的事实</strong>；未知进 Needs confirmation，不编造',
      out: '<code>README.md</code> + <code>repo-brief.md</code>'
    },
    audit: {
      title: 'AUDIT · 只读体检',
      when: '只想看问题 / 打分，不改文件',
      rule: '<strong>只读</strong>，不动仓库里的任何文件',
      out: '评分 + FAIL / WARN + 优化顺序'
    }
  };
  var modeBtns = document.querySelectorAll('.mode-btn');
  var modePanel = document.getElementById('modePanel');
  function selectMode(name) {
    var m = MODES[name];
    if (!m || !modePanel) return;
    Array.prototype.forEach.call(modeBtns, function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-mode') === name ? 'true' : 'false');
    });
    modePanel.innerHTML =
      '<p class="mode-title">' + m.title + '</p>' +
      '<div class="mode-rows">' +
      '<div class="mode-row"><small>什么时候用</small><b>' + m.when + '</b></div>' +
      '<div class="mode-row"><small>文字规则</small><b>' + m.rule + '</b></div>' +
      '<div class="mode-row"><small>主产物</small><b>' + m.out + '</b></div>' +
      '</div>';
  }
  Array.prototype.forEach.call(modeBtns, function (b) {
    b.addEventListener('click', function () { selectMode(b.getAttribute('data-mode')); });
  });

  /* ---------- 80-direction atlas explorer (parsed from illustration-atlas.md) ---------- */
  var atlasEl = document.getElementById('atlasData');
  var famsBox = document.getElementById('atlasFams');
  var metaBox = document.getElementById('atlasMeta');
  var gridBox = document.getElementById('atlasGrid');
  if (atlasEl && famsBox && metaBox && gridBox) {
    var ATLAS = [];
    try { ATLAS = JSON.parse(atlasEl.textContent); } catch (e) { ATLAS = []; }
    function showFamily(letter) {
      var fam = null;
      for (var i = 0; i < ATLAS.length; i++) if (ATLAS[i].letter === letter) fam = ATLAS[i];
      if (!fam) return;
      Array.prototype.forEach.call(famsBox.children, function (b) {
        b.setAttribute('aria-pressed', b.getAttribute('data-fam') === letter ? 'true' : 'false');
      });
      metaBox.innerHTML = '<h3>' + esc(fam.letter) + ' · ' + esc(fam.zh) + '</h3><span>' + esc(fam.en) + ' · 8 种</span>';
      gridBox.innerHTML = fam.items.map(function (it) {
        return '<article class="dir">' +
          '<div class="top"><span class="id">' + esc(it.id) + '</span><h4>' + esc(it.zh) + '</h4></div>' +
          '<span class="en">' + esc(it.en) + '</span>' +
          '<p>' + esc(it.gist) + '</p>' +
          '<span class="ref">参照气质：' + esc(it.ref) + '</span>' +
          '</article>';
      }).join('');
    }
    if (ATLAS.length) {
      famsBox.innerHTML = ATLAS.map(function (f, i) {
        return '<button class="fam-btn" type="button" data-fam="' + esc(f.letter) + '" aria-pressed="' + (i === 0 ? 'true' : 'false') + '"><b>' + esc(f.letter) + '</b>' + esc(f.zh) + '</button>';
      }).join('');
      Array.prototype.forEach.call(famsBox.children, function (b) {
        b.addEventListener('click', function () { showFamily(b.getAttribute('data-fam')); });
      });
      showFamily('A');
    }
  }

  /* ---------- reveal on scroll ---------- */
  var reveal = document.querySelectorAll('[data-reveal]');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          en.target.classList.add('in');
          io.unobserve(en.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.06 });
    Array.prototype.forEach.call(reveal, function (el) { io.observe(el); });
  } else {
    Array.prototype.forEach.call(reveal, function (el) { el.classList.add('in'); });
  }

  /* ---------- scroll progress + nav spy ---------- */
  var progress = document.getElementById('progress');
  var navLinks = document.querySelectorAll('.nav a');
  var sections = [];
  Array.prototype.forEach.call(navLinks, function (a) {
    var id = a.getAttribute('href').slice(1);
    var sec = document.getElementById(id);
    if (sec) sections.push({ id: id, el: sec, link: a });
  });
  function onScroll() {
    var doc = document.documentElement;
    var max = doc.scrollHeight - window.innerHeight;
    var y = window.scrollY || doc.scrollTop || 0;
    if (progress) progress.style.width = (max > 0 ? Math.min(100, (y / max) * 100) : 0) + '%';
    var current = null;
    var mark = y + 120;
    for (var i = 0; i < sections.length; i++) {
      if (sections[i].el.offsetTop <= mark) current = sections[i].id;
    }
    for (var j = 0; j < sections.length; j++) {
      if (sections[j].id === current) sections[j].link.classList.add('active');
      else sections[j].link.classList.remove('active');
    }
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  onScroll();
})();
