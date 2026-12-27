/* ==========================================================================
   arapca-kelime-panosu — panel etkileşimleri
   Arama, seviye filtresi, test modu, "Cevabı Göster", "Öğrendim" (localStorage),
   kart daraltma, sesli okuma (speechSynthesis), yazdırma ve metin bağlantısı.
   Dış bağımlılık yoktur; tümü tek dosyaya gömülür.
   ========================================================================== */
(function () {
  "use strict";

  var body = document.body;
  if (!body) return;

  var cards = Array.prototype.slice.call(document.querySelectorAll(".card"));
  var lessonId = body.getAttribute("data-lesson-id") || "lesson";
  var searchInput = document.getElementById("searchInput");
  var levelFilter = document.getElementById("levelFilter");
  var searchCount = document.getElementById("searchCount");
  var testModeBtn = document.getElementById("testModeBtn");
  var trToggleBtn = document.getElementById("trToggleBtn");
  var collapseAllBtn = document.getElementById("collapseAll");
  var printBtn = document.getElementById("printBtn");
  var progressText = document.getElementById("progressText");
  var progressBar = document.getElementById("progressBar");

  /* ---------- Yardımcılar ---------- */

  function normalize(value) {
    return String(value == null ? "" : value)
      .toLowerCase()
      .replace(/\u0307/g, "")
      .replace(/[\u064B-\u0652\u0670\u0640]/g, "")
      .replace(/[\u0622\u0623\u0625\u0671]/g, "\u0627")
      .replace(/\u0649/g, "\u064A")
      .replace(/\u0629/g, "\u0647")
      .replace(/\s+/g, " ")
      .trim();
  }

  function each(list, fn) {
    Array.prototype.forEach.call(list, fn);
  }

  function setText(el, text) {
    if (el) el.textContent = text;
  }

  /* ---------- Test modu + cevabı göster ---------- */

  var testMode = false;

  function setRevealed(card, on) {
    if (!card) return;
    card.classList.toggle("revealed", !!on);
    var btn = card.querySelector(".reveal-btn");
    if (btn) {
      btn.textContent = on ? "Cevabı Gizle" : "Cevabı Göster";
      btn.setAttribute("aria-pressed", String(!!on));
    }
  }

  function setTestMode(on) {
    testMode = !!on;
    body.classList.toggle("test-mode", testMode);
    if (testModeBtn) {
      testModeBtn.textContent = testMode ? "Test Modundan Çık" : "Test Modu";
      testModeBtn.setAttribute("aria-pressed", String(testMode));
    }
    if (trToggleBtn) {
      trToggleBtn.textContent = testMode ? "Türkçeyi Göster" : "Türkçeyi Gizle";
      trToggleBtn.setAttribute("aria-pressed", String(testMode));
    }
    if (testMode) {
      each(cards, function (card) {
        setRevealed(card, false);
      });
    }
  }

  if (testModeBtn) {
    testModeBtn.addEventListener("click", function () {
      setTestMode(!testMode);
    });
  }
  if (trToggleBtn) {
    trToggleBtn.addEventListener("click", function () {
      setTestMode(!testMode);
    });
  }

  each(document.querySelectorAll(".reveal-btn"), function (btn) {
    btn.addEventListener("click", function () {
      var card = btn.closest(".card");
      if (!card) return;
      setRevealed(card, !card.classList.contains("revealed"));
    });
  });

  /* ---------- Daraltma ---------- */

  function setCollapsed(card, on) {
    if (!card) return;
    card.classList.toggle("collapsed", !!on);
    var btn = card.querySelector(".card-toggle");
    if (btn) {
      btn.textContent = on ? "+" : "−";
      btn.setAttribute("aria-expanded", String(!on));
      var label = on ? "Kartı aç" : "Kartı daralt";
      btn.setAttribute("aria-label", label);
      btn.title = label;
    }
  }

  each(document.querySelectorAll(".card-toggle"), function (btn) {
    btn.addEventListener("click", function () {
      var card = btn.closest(".card");
      if (!card) return;
      setCollapsed(card, !card.classList.contains("collapsed"));
    });
  });

  if (collapseAllBtn) {
    collapseAllBtn.addEventListener("click", function () {
      var anyOpen = cards.some(function (card) {
        return !card.classList.contains("collapsed");
      });
      each(cards, function (card) {
        setCollapsed(card, anyOpen);
      });
      collapseAllBtn.textContent = anyOpen ? "Tümünü Aç" : "Tümünü Kapat";
    });
  }

  /* ---------- Seviye filtresi ---------- */

  var level = "all";

  function levelNoteFor(card) {
    var note = card.querySelector(".level-empty-note");
    if (note) return note;
    var row = card.querySelector(".ex[data-level]");
    if (!row) return null;
    var block = row;
    while (block && !block.classList.contains("block")) {
      block = block.parentElement;
    }
    if (!block) return null;
    note = document.createElement("p");
    note.className = "level-empty-note";
    note.textContent = "Bu seviyede örnek yok";
    note.hidden = true;
    block.appendChild(note);
    return note;
  }

  function applyLevel() {
    each(cards, function (card) {
      var rows = card.querySelectorAll(".ex[data-level]");
      if (!rows.length) return;
      var visible = 0;
      each(rows, function (row) {
        var hide = level !== "all" && row.getAttribute("data-level") !== level;
        row.hidden = hide;
        if (!hide) visible += 1;
      });
      var note = levelNoteFor(card);
      if (note) note.hidden = !(level !== "all" && visible === 0);
    });
  }

  if (levelFilter) {
    levelFilter.addEventListener("change", function () {
      level = levelFilter.value || "all";
      applyLevel();
    });
  }

  /* ---------- Arama ---------- */

  var query = "";

  function applySearch() {
    var needle = normalize(query);
    var shown = 0;
    each(cards, function (card) {
      var hit = !needle || normalize(card.getAttribute("data-search")).indexOf(needle) !== -1;
      card.hidden = !hit;
      if (hit) shown += 1;
    });
    if (searchCount) {
      searchCount.textContent = needle ? shown + " / " + cards.length + " kart" : "";
    }
  }

  if (searchInput) {
    searchInput.addEventListener("input", function () {
      query = searchInput.value;
      applySearch();
    });
  }

  /* ---------- Öğrendim + ilerleme ---------- */

  var LEARN_KEY = "alp:" + lessonId + ":learned";
  var learned = [];

  try {
    var raw = window.localStorage.getItem(LEARN_KEY);
    var parsed = raw ? JSON.parse(raw) : [];
    if (Array.isArray(parsed)) learned = parsed;
  } catch (error) {
    learned = [];
  }

  function isLearned(id) {
    return learned.indexOf(id) !== -1;
  }

  function saveLearned() {
    try {
      window.localStorage.setItem(LEARN_KEY, JSON.stringify(learned));
    } catch (error) {
      /* Gizli mod / kota: kayıt tutulamazsa arayüz çalışmaya devam eder. */
    }
  }

  function updateProgress() {
    var done = cards.filter(function (card) {
      return isLearned(card.id);
    }).length;
    if (progressText) progressText.textContent = done + " / " + cards.length;
    if (progressBar) {
      progressBar.style.width = cards.length ? (done / cards.length) * 100 + "%" : "0%";
    }
  }

  each(document.querySelectorAll(".learn-btn"), function (btn) {
    var card = btn.closest(".card");
    if (!card) return;
    var apply = function (on) {
      card.classList.toggle("learned", !!on);
      btn.setAttribute("aria-pressed", String(!!on));
      btn.textContent = on ? "✓ Öğrenildi" : "Öğrendim";
    };
    apply(isLearned(card.id));
    btn.addEventListener("click", function () {
      var id = card.id;
      if (isLearned(id)) {
        learned = learned.filter(function (item) {
          return item !== id;
        });
      } else {
        learned.push(id);
      }
      apply(isLearned(id));
      updateProgress();
      saveLearned();
    });
  });

  updateProgress();

  /* ---------- Sesli okuma ---------- */

  document.addEventListener("click", function (event) {
    var btn = event.target.closest ? event.target.closest("[data-tts]") : null;
    if (!btn) return;
    event.preventDefault();
    var text = btn.getAttribute("data-tts-text") || "";
    if (!text) return;
    var synth = window.speechSynthesis;
    var Utterance = window.SpeechSynthesisUtterance;
    if (!synth || typeof Utterance !== "function") return;
    try {
      if (synth.cancel) synth.cancel();
      var utterance = new Utterance(text);
      utterance.lang = "ar-SA";
      utterance.rate = 0.85;
      synth.speak(utterance);
    } catch (error) {
      /* Ses motoru yoksa sessizce geç. */
    }
  });

  /* ---------- Yazdırma ---------- */

  if (printBtn) {
    printBtn.addEventListener("click", function () {
      window.print();
    });
  }

  /* ---------- Metindeki vurgudan karta git ---------- */

  each(document.querySelectorAll(".text-mark"), function (link) {
    link.addEventListener("click", function () {
      var href = link.getAttribute("href") || "";
      if (href.charAt(0) !== "#") return;
      var target = document.getElementById(href.slice(1));
      if (!target) return;
      if (target.hidden) {
        query = "";
        if (searchInput) searchInput.value = "";
        applySearch();
      }
      setCollapsed(target, false);
      target.classList.remove("target-flash");
      /* Aynı karta art arda tıklamada animasyonu yeniden başlat. */
      void target.offsetWidth;
      target.classList.add("target-flash");
      window.setTimeout(function () {
        target.classList.remove("target-flash");
      }, 1800);
    });
  });

  /* İlk durum: arama sayacı ve seviye filtresi tutarlı olsun. */
  applySearch();
  applyLevel();
})();
