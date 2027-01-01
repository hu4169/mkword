/* ==========================================================================
   StarSprout · 星芽村 — MKWord星球
   Vanilla JS: theme drawer, starfield, pixel planet parallax, process tabs, lightbox.
   ========================================================================== */
(function () {
  "use strict";

  var root = document.documentElement;
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  var stored = null;
  try { stored = localStorage.getItem("mkw-theme"); } catch (e) { /* ignore */ }
  var queryTheme = null;
  try { queryTheme = new URLSearchParams(window.location.search).get("theme"); } catch (e) { /* ignore */ }
  var themeSetting = (queryTheme === "light" || queryTheme === "dark" || queryTheme === "follow")
    ? queryTheme
    : ((stored === "light" || stored === "dark" || stored === "follow") ? stored : "follow");
  var systemDark = window.matchMedia("(prefers-color-scheme: dark)");

  /* ------------------------------------------------------------ utilities */
  function $(id) { return document.getElementById(id); }
  function qsa(sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); }
  function clamp(v, a, b) { return Math.min(b, Math.max(a, v)); }

  /* --------------------------------------------------------------- theme */
  var metaTheme = document.querySelector('meta[name="theme-color"]');
  var themeInputs = qsa('input[name="theme-setting"]');
  var themeOptionLabels = qsa(".theme-option");
  var themeStatusText = $("themeStatusText");
  var themeStatusDot = $("themeStatusDot");

  function resolveTheme(setting) {
    if (setting === "follow") return systemDark.matches ? "dark" : "light";
    return setting;
  }

  function updateThemeUI() {
    var resolved = resolveTheme(themeSetting);
    root.dataset.theme = resolved;
    root.dataset.themeSetting = themeSetting;
    themeInputs.forEach(function (input) {
      input.checked = input.value === themeSetting;
    });
    themeOptionLabels.forEach(function (label) {
      var active = label.dataset.themeValue === themeSetting;
      label.classList.toggle("is-active", active);
    });
    if (metaTheme) metaTheme.setAttribute("content", resolved === "dark" ? "#07101d" : "#F2E8D7");
    if (themeStatusText) {
      if (themeSetting === "light") {
        themeStatusText.textContent = "当前背景：浅色 · 暖纸、橡木与森林绿";
      } else if (themeSetting === "dark") {
        themeStatusText.textContent = "当前背景：深色 · 星夜、青绿与橡木金";
      } else {
        themeStatusText.textContent = "当前跟随背景：系统为" + (resolved === "dark" ? "深色" : "浅色") + "，自动匹配中";
      }
    }
    if (themeStatusDot) {
      themeStatusDot.style.background = resolved === "dark" ? "var(--accent)" : "var(--accent-2)";
    }
    drawStars(performance.now());
  }

  function setThemeSetting(value, persist) {
    if (value !== "light" && value !== "dark" && value !== "follow") return;
    themeSetting = value;
    if (persist !== false) {
      try { localStorage.setItem("mkw-theme", value); } catch (e) { /* ignore */ }
    }
    updateThemeUI();
  }

  themeInputs.forEach(function (input) {
    input.addEventListener("change", function () {
      if (input.checked) setThemeSetting(input.value);
    });
  });

  function handleSystemThemeChange() {
    if (themeSetting === "follow") updateThemeUI();
  }
  if (systemDark.addEventListener) {
    systemDark.addEventListener("change", handleSystemThemeChange);
  } else if (systemDark.addListener) {
    systemDark.addListener(handleSystemThemeChange);
  }

  // Give the radios predictable arrow-key behaviour inside the drawer.
  var optionsFieldset = document.querySelector(".theme-options");
  if (optionsFieldset) {
    optionsFieldset.addEventListener("keydown", function (ev) {
      var keys = ["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "Home", "End"];
      if (keys.indexOf(ev.key) === -1) return;
      var order = ["light", "dark", "follow"];
      var index = order.indexOf(themeSetting);
      if (ev.key === "Home") index = 0;
      else if (ev.key === "End") index = order.length - 1;
      else if (ev.key === "ArrowUp" || ev.key === "ArrowLeft") index = (index + order.length - 1) % order.length;
      else index = (index + 1) % order.length;
      ev.preventDefault();
      setThemeSetting(order[index]);
      var nextInput = document.querySelector('input[name="theme-setting"][value="' + order[index] + '"]');
      if (nextInput) nextInput.focus();
    });
  }

  /* ------------------------------------------------------------ settings */
  var drawer = $("settingsDrawer");
  var backdrop = $("drawerBackdrop");
  var trigger = $("settingsTrigger");
  var drawerClose = $("drawerClose");
  var pageRegions = [document.querySelector(".site-header"), document.querySelector("main"), document.querySelector(".site-footer")].filter(Boolean);
  var drawerOpen = false;
  var lastFocus = null;

  function focusableInDrawer() {
    return qsa('a[href], button:not([disabled]), input:not([disabled]), [tabindex]:not([tabindex="-1"])', drawer)
      .filter(function (el) { return !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length); });
  }

  function onDrawerKeydown(ev) {
    if (!drawerOpen) return;
    if (ev.key === "Escape") {
      ev.preventDefault();
      closeDrawer();
      return;
    }
    if (ev.key !== "Tab") return;
    var items = focusableInDrawer();
    if (!items.length) { ev.preventDefault(); return; }
    var first = items[0];
    var last = items[items.length - 1];
    var active = document.activeElement;
    if (ev.shiftKey && (active === first || !drawer.contains(active))) {
      ev.preventDefault();
      last.focus();
    } else if (!ev.shiftKey && (active === last || !drawer.contains(active))) {
      ev.preventDefault();
      first.focus();
    }
  }

  function openDrawer() {
    if (drawerOpen) return;
    drawerOpen = true;
    lastFocus = document.activeElement;
    drawer.classList.add("is-open");
    backdrop.classList.add("is-open");
    drawer.setAttribute("aria-hidden", "false");
    trigger.setAttribute("aria-expanded", "true");
    document.body.classList.add("drawer-open");
    pageRegions.forEach(function (region) { region.inert = true; });
    document.addEventListener("keydown", onDrawerKeydown);
    window.setTimeout(function () {
      if (drawerOpen) drawerClose.focus();
    }, 80);
  }

  function closeDrawer() {
    if (!drawerOpen) return;
    drawerOpen = false;
    drawer.classList.remove("is-open");
    backdrop.classList.remove("is-open");
    drawer.setAttribute("aria-hidden", "true");
    trigger.setAttribute("aria-expanded", "false");
    document.body.classList.remove("drawer-open");
    pageRegions.forEach(function (region) { region.inert = false; });
    document.removeEventListener("keydown", onDrawerKeydown);
    var focusIsUseful = lastFocus && lastFocus !== document.body && lastFocus !== document.documentElement &&
      document.contains(lastFocus) && typeof lastFocus.focus === "function" && !drawer.contains(lastFocus);
    var toFocus = focusIsUseful ? lastFocus : trigger;
    // Move focus back immediately (more reliable than waiting for the closing transition).
    toFocus.focus();
  }

  if (trigger && drawer && backdrop) {
    trigger.addEventListener("click", function () {
      if (drawerOpen) closeDrawer(); else openDrawer();
    });
    drawerClose.addEventListener("click", closeDrawer);
    backdrop.addEventListener("click", closeDrawer);
  }

  /* --------------------------------------------------------- header state */
  var header = document.querySelector(".site-header");
  var scrollTicking = false;
  function updateHeader() {
    scrollTicking = false;
    if (!header) return;
    header.classList.toggle("is-scrolled", window.scrollY > 24);
  }
  window.addEventListener("scroll", function () {
    if (scrollTicking) return;
    scrollTicking = true;
    window.requestAnimationFrame(updateHeader);
  }, { passive: true });
  updateHeader();

  /* --------------------------------------------------------- starfield */
  var canvas = $("starfield");
  var ctx = canvas ? canvas.getContext("2d") : null;
  var stars = [];
  var starW = 0, starH = 0, starDpr = 1;
  var starRaf = 0;
  var starStart = performance.now();

  function mulberry32(seed) {
    return function () {
      seed |= 0; seed = (seed + 0x6D2B79F5) | 0;
      var t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function makeStars() {
    if (!canvas) return;
    starW = window.innerWidth;
    starH = window.innerHeight;
    starDpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.max(1, Math.floor(starW * starDpr));
    canvas.height = Math.max(1, Math.floor(starH * starDpr));
    ctx.setTransform(starDpr, 0, 0, starDpr, 0, 0);
    var rng = mulberry32(20270102);
    var area = starW * starH;
    var count = clamp(Math.round(area / 8200), 70, 240);
    stars = [];
    for (var i = 0; i < count; i++) {
      var typeRoll = rng();
      var kind = typeRoll < 0.18 ? "pixel" : (typeRoll < 0.3 ? "gold" : (typeRoll < 0.4 ? "teal" : "white"));
      stars.push({
        x: rng() * starW,
        y: rng() * starH,
        r: 0.45 + rng() * 1.25,
        base: 0.22 + rng() * 0.65,
        speed: 0.35 + rng() * 1.3,
        phase: rng() * Math.PI * 2,
        kind: kind
      });
    }
  }

  var STAR_COLORS = {
    dark: { white: "245, 235, 219", gold: "240, 190, 117", teal: "122, 226, 211", pixel: "246, 225, 190" },
    light: { white: "128, 113, 91", gold: "167, 112, 57", teal: "45, 118, 108", pixel: "150, 106, 62" }
  };

  function drawStars(now) {
    if (!ctx || !canvas) return;
    var resolved = root.dataset.theme === "dark" ? "dark" : "light";
    var colors = STAR_COLORS[resolved];
    var isDark = resolved === "dark";
    ctx.clearRect(0, 0, starW, starH);
    for (var i = 0; i < stars.length; i++) {
      var s = stars[i];
      var twinkle = 0.68 + 0.32 * Math.sin((now - starStart) * 0.001 * s.speed + s.phase);
      var alpha = s.base * twinkle * (isDark ? 1 : 0.52);
      if (alpha <= 0.015) continue;
      ctx.fillStyle = "rgba(" + colors[s.kind] + "," + alpha.toFixed(3) + ")";
      if (s.kind === "pixel") {
        var sz = Math.max(2, Math.round(s.r * 2.1));
        ctx.fillRect(Math.round(s.x), Math.round(s.y), sz, sz);
      } else {
        ctx.beginPath();
        ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
        ctx.fill();
      }
    }
    // A couple of deliberately larger pixel glints for the dark sky.
    if (isDark) {
      var px = [[0.11, 0.22], [0.84, 0.17], [0.72, 0.42], [0.21, 0.75], [0.56, 0.88]];
      px.forEach(function (p, idx) {
        var tw = 0.55 + 0.45 * Math.sin(now * 0.00055 + idx * 1.7);
        ctx.fillStyle = "rgba(" + (idx % 2 ? "240, 190, 117" : "122, 226, 211") + "," + (0.35 + tw * 0.4).toFixed(2) + ")";
        var x = Math.round(starW * p[0]), y = Math.round(starH * p[1]);
        ctx.fillRect(x - 1, y - 1, 3, 3);
        ctx.fillStyle = "rgba(246, 235, 219," + (0.10 + tw * 0.12).toFixed(2) + ")";
        ctx.fillRect(x - 4, y, 9, 1);
        ctx.fillRect(x, y - 4, 1, 9);
      });
    }
  }

  function animateStars(now) {
    drawStars(now);
    if (!reduceMotion.matches) starRaf = window.requestAnimationFrame(animateStars);
  }

  function startStars() {
    if (!canvas || !ctx) return;
    makeStars();
    drawStars(performance.now());
    if (starRaf) window.cancelAnimationFrame(starRaf);
    if (!reduceMotion.matches) starRaf = window.requestAnimationFrame(animateStars);
  }

  var starResizeTimer = 0;
  window.addEventListener("resize", function () {
    window.clearTimeout(starResizeTimer);
    starResizeTimer = window.setTimeout(function () {
      makeStars();
      drawStars(performance.now());
    }, 160);
  });
  if (reduceMotion.addEventListener) {
    reduceMotion.addEventListener("change", function () {
      if (reduceMotion.matches) {
        if (starRaf) window.cancelAnimationFrame(starRaf);
        starRaf = 0;
        drawStars(performance.now());
      } else if (!starRaf) {
        starRaf = window.requestAnimationFrame(animateStars);
      }
    });
  }
  startStars();

  /* ------------------------------------------------ planet pointer parallax */
  var hero = $("hero");
  var planetTilt = $("planetTilt");
  var finePointer = window.matchMedia("(hover: hover) and (pointer: fine)");
  if (hero && planetTilt && finePointer.matches) {
    var parallaxRaf = 0;
    var pendingX = 0, pendingY = 0;
    function applyTilt() {
      parallaxRaf = 0;
      hero.style.setProperty("--tilt-y", (pendingX * 5.2).toFixed(2) + "deg");
      hero.style.setProperty("--tilt-x", (-pendingY * 3.8).toFixed(2) + "deg");
    }
    hero.addEventListener("pointermove", function (ev) {
      if (reduceMotion.matches) return;
      var rect = hero.getBoundingClientRect();
      pendingX = clamp((ev.clientX - (rect.left + rect.width / 2)) / (rect.width / 2), -1, 1);
      pendingY = clamp((ev.clientY - (rect.top + rect.height * 0.42)) / (rect.height / 2), -1, 1);
      if (!parallaxRaf) parallaxRaf = window.requestAnimationFrame(applyTilt);
    }, { passive: true });
    hero.addEventListener("pointerleave", function () {
      pendingX = 0; pendingY = 0;
      if (!parallaxRaf) parallaxRaf = window.requestAnimationFrame(applyTilt);
    });
  }

  /* --------------------------------------------------------------- reveals */
  var revealItems = qsa(".reveal");
  if ("IntersectionObserver" in window && !reduceMotion.matches) {
    var revealObserver = new IntersectionObserver(function (entries, observer) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("in-view");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.1, rootMargin: "0px 0px -6% 0px" });
    revealItems.forEach(function (el) { revealObserver.observe(el); });
  } else {
    revealItems.forEach(function (el) { el.classList.add("in-view"); });
  }

  /* ---------------------------------------------------------- process tabs */
  var STEPS = [
    {
      code: "00", title: "初始白模", kicker: "BLOCKOUT", badge: "00 · 白模",
      desc: "只有体块：地形、湖、房屋、人物和码头。关掉所有倒角，统一暖灰黏土，用软棚光先把比例与轮廓搭稳。",
      facts: ["无倒角", "暖灰黏土", "软棚光"],
      image: "/mkword/assets/web/stage_00.webp", alt: "第 00 步：初始白模，只有体块与比例"
    },
    {
      code: "01", title: "一些倒角，增加受光面", kicker: "BEVEL", badge: "01 · 倒角",
      desc: "所有硬表面与角色加上 Bevel 倒角：屋顶板、窗框、人物肩线和帽檐出现细窄高光带。黏土材质保留，方便一眼看清几何变化。",
      facts: ["Bevel 2–4 段", "宽度 0.02–0.17", "加权法线"],
      image: "/mkword/assets/web/stage_01.webp", alt: "第 01 步：倒角后的黏土白模，屋顶、窗框与人物边缘出现受光带"
    },
    {
      code: "02", title: "明确主光，保留暗部", kicker: "KEY LIGHT", badge: "02 · 主光",
      desc: "回到星海。左前上方的暖色太阳成为唯一主光，压低环境光；右侧与底部的暗部被保留下来，只由宇宙冷光轻轻托住。",
      facts: ["暖色太阳主光", "2.8° 光影", "环境光 0.40"],
      image: "/mkword/assets/web/stage_02.webp", alt: "第 02 步：暖色主光下的黏土白模，暗部清晰"
    },
    {
      code: "03", title: "加强接触位置的层次", kicker: "CONTACT", badge: "03 · 接触",
      desc: "给材质加入环境遮蔽节点，同时让石基、台阶、树根、鞋底和岩石真实落地。墙脚、屋檐下与角色脚边的接触暗部变深，物体不再有漂浮感。",
      facts: ["AO 8 采样", "接触距离 1.05", "墙脚 / 树根 / 鞋底"],
      image: "/mkword/assets/web/stage_03.webp", alt: "第 03 步：加入接触遮蔽后的黏土白模"
    },
    {
      code: "04", title: "区分一下粗糙度与反射", kicker: "MATERIALS", badge: "04 · 材质",
      desc: "草地、雪、岩石、陶瓦、玻璃、金属与布料各自拥有不同的粗糙度、金属度和清漆。窗户暂时是深色反光玻璃，水面仍是低反射的哑光蓝。",
      facts: ["粗糙度 0.06–0.88", "金属度 0.82+", "清漆 / Sheen / 布料"],
      image: "/mkword/assets/web/stage_04.webp", alt: "第 04 步：引入 PBR 材质后的彩色星球，水面仍是哑光"
    },
    {
      code: "05", title: "为水面添加波纹、反射与边缘过渡", kicker: "WATER", badge: "05 · 水面",
      desc: "深度顶点色把浅滩染成青绿、湖心压成靛蓝；Wave 与 Noise 两层法线叠加低粗糙度清漆反射，岸线生成渐隐泡沫带，船与灯柱旁出现涟漪环。",
      facts: ["法线层 × 2", "水深 0–1.25", "岸线泡沫 + 涟漪"],
      image: "/mkword/assets/web/stage_05.webp", alt: "第 05 步：水面出现波纹、反射、深浅水色与岸线泡沫"
    },
    {
      code: "06", title: "统一风格，拉开疏密", kicker: "STYLE & DENSITY", badge: "06 · 疏密",
      desc: "地形切到最终配色；山脚与湖岸用聚簇森林、灌木和岩石压密，中央草甸刻意留白。加入野花、草簇、四朵积木云、CAFÉ 招牌与冷色大气辉光。",
      facts: ["35 棵树", "42 朵野花", "聚簇 × 留白"],
      image: "/mkword/assets/web/stage_06.webp", alt: "第 06 步：加入森林、花甸、云朵与大气辉光后的星球"
    },
    {
      code: "07", title: "统一冷暖与饱和度", kicker: "COLOR GRADE", badge: "07 · 调色",
      desc: "Color Balance 让暗部偏冷、高光偏暖，Hue/Sat 提起饱和度与明度，轻加对比；散落的颜色被收进同一个蓝夜与暖橙的故事里。",
      facts: ["冷暗部 / 暖高光", "Sat 1.065", "对比 +2.0"],
      image: "/mkword/assets/web/stage_07.webp", alt: "第 07 步：统一冷暖与饱和度后的深蓝夜色星球"
    },
    {
      code: "08", title: "开远近补足局部光", kicker: "LIGHTING", badge: "08 · 灯光",
      desc: "窗、门灯、路桩灯、码头灯、篝火和远岸晶灯全部点亮；近景暖色补光提亮人脸，远景冷色轮廓与侧补光把暗部从星空里托出来，再加一点 Bloom。",
      facts: ["16 盏灯", "暖近光 × 冷远光", "Bloom 0.24"],
      image: "/mkword/assets/web/stage_08.webp", alt: "第 08 步：点亮窗灯、路灯、篝火与远岸晶灯后的最终星球"
    }
  ];

  var processImage = $("processImage");
  var processBadge = $("processBadge");
  var processZoom = $("processZoom");
  var processPrev = $("processPrev");
  var processNext = $("processNext");
  var processProgress = $("processProgress");
  var processPanel = $("processPanel");
  var processCode = $("processCode");
  var processKicker = $("processKicker");
  var processTitle = $("processTitle");
  var processDesc = $("processDesc");
  var processFacts = $("processFacts");
  var processTabs = $("processTabs");
  var stepTabs = qsa(".step-thumb");
  var currentStep = 8;

  function selectStep(index, focusTab) {
    var next = (index + STEPS.length) % STEPS.length;
    var s = STEPS[next];
    currentStep = next;
    if (processImage) {
      processImage.src = s.image;
      processImage.alt = s.alt;
    }
    if (processBadge) processBadge.textContent = s.badge;
    if (processCode) processCode.textContent = s.code;
    if (processKicker) processKicker.textContent = s.kicker;
    if (processTitle) processTitle.textContent = s.title;
    if (processDesc) processDesc.textContent = s.desc;
    if (processFacts) {
      processFacts.innerHTML = "";
      s.facts.forEach(function (fact) {
        var li = document.createElement("li");
        li.textContent = fact;
        processFacts.appendChild(li);
      });
    }
    if (processProgress) processProgress.style.width = ((next / (STEPS.length - 1)) * 100) + "%";
    if (processPanel) processPanel.setAttribute("aria-labelledby", "step-tab-" + next);
    stepTabs.forEach(function (tab) {
      var selected = Number(tab.dataset.index) === next;
      tab.setAttribute("aria-selected", selected ? "true" : "false");
      tab.tabIndex = selected ? 0 : -1;
      if (selected && focusTab) tab.focus();
    });
  }

  stepTabs.forEach(function (tab) {
    tab.addEventListener("click", function () { selectStep(Number(tab.dataset.index)); });
  });

  function onProcessKeydown(ev) {
    if (ev.altKey || ev.ctrlKey || ev.metaKey) return;
    var key = ev.key;
    if (["ArrowLeft", "ArrowRight", "Home", "End"].indexOf(key) === -1) return;
    // Only intercept when focus is in the process controls, the tab strip, or the prev/next buttons.
    var active = document.activeElement;
    if (!active) return;
    var inProcess = (processTabs && processTabs.contains(active)) || active === processPrev || active === processNext ||
      (document.querySelector(".process-shell") && document.querySelector(".process-shell").contains(active));
    if (!inProcess) return;
    var next = currentStep;
    if (key === "ArrowLeft") next = currentStep - 1;
    else if (key === "ArrowRight") next = currentStep + 1;
    else if (key === "Home") next = 0;
    else next = STEPS.length - 1;
    ev.preventDefault();
    selectStep(next, processTabs && processTabs.contains(active));
  }
  if (processTabs) processTabs.addEventListener("keydown", onProcessKeydown);
  if (processPrev) processPrev.addEventListener("click", function () { selectStep(currentStep - 1); });
  if (processNext) processNext.addEventListener("click", function () { selectStep(currentStep + 1); });
  var processShell = document.querySelector(".process-shell");
  if (processShell) processShell.addEventListener("keydown", onProcessKeydown);

  selectStep(8);

  /* -------------------------------------------------------------- lightbox */
  var lightbox = $("lightbox");
  var lightboxImg = $("lightboxImg");
  var lightboxTitle = $("lightboxTitle");
  var lightboxDesc = $("lightboxDesc");
  var lightboxClose = $("lightboxClose");

  function openLightbox(src, title, desc, alt) {
    if (!lightbox || !lightboxImg) return;
    lightboxImg.src = src;
    lightboxImg.alt = alt || title || "";
    if (lightboxTitle) lightboxTitle.textContent = title || "";
    if (lightboxDesc) lightboxDesc.textContent = desc || "";
    if (typeof lightbox.showModal === "function") {
      if (!lightbox.open) lightbox.showModal();
    } else {
      lightbox.setAttribute("open", "");
    }
  }

  function closeLightbox() {
    if (!lightbox) return;
    if (typeof lightbox.close === "function") {
      if (lightbox.open) lightbox.close();
    } else {
      lightbox.removeAttribute("open");
    }
  }

  qsa("[data-lightbox-src]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var img = btn.querySelector("img");
      openLightbox(btn.dataset.lightboxSrc, btn.dataset.lightboxTitle, btn.dataset.lightboxDesc, img ? img.alt : "");
    });
  });

  if (processZoom) {
    processZoom.addEventListener("click", function () {
      var s = STEPS[currentStep];
      openLightbox(s.image, s.code + " · " + s.title, s.desc, s.alt);
    });
  }
  if (lightbox) {
    if (lightboxClose) lightboxClose.addEventListener("click", closeLightbox);
    lightbox.addEventListener("click", function (ev) {
      if (ev.target === lightbox) closeLightbox();
    });
    lightbox.addEventListener("cancel", function (ev) {
      ev.preventDefault();
      closeLightbox();
    });
  }

  /* ------------------------------------------------------------- initialise */
  // Sync the radios, status copy and canvas with whatever the inline head script resolved.
  updateThemeUI();
  window.addEventListener("load", function () {
    if (!reduceMotion.matches) {
      revealItems.forEach(function (el) {
        var rect = el.getBoundingClientRect();
        if (rect.top < window.innerHeight * 0.96) el.classList.add("in-view");
      });
    }
  });
})();
