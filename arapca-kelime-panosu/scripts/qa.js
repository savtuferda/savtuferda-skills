// Panel QA: node scripts/qa.js <html> <outDir>
//
// Ders-bağımsızdır: toplam kart sayısı, arama terimi ve seviye filtresi
// sayfadaki veriden türetilir; hiçbir ders/kelime/seviye sabit değildir.
//
// Derlenmiş tek dosyalık paneli Chromium'da açar; masaüstü (1360×900) ve mobil
// (390×844) görünümde konsol hatası / yatay taşma arar, ardından arama, seviye
// filtresi, test modu, "Öğrendim", daraltma, TTS, yazdırma ve metin bağlantısını
// tıklayarak denetler. Ekran görüntülerini outDir'e yazar.
//
// Çıktı: hata yoksa "OK: ..." ve 0; varsa "PROBLEMS:" listesi ve 1 çıkış kodu.
const path = require("path");
const fs = require("fs");
const { pathToFileURL } = require("url");

// Playwright'ı önce skill kökünden, sonra çalışma dizininden, en son
// SAVTUFERDA_SKILL_ROOT ortam değişkeniyle verilen komşu skill kurulumundan
// çözer. Seçilen yol her durumda loglanır.
function loadPlaywright() {
  const tried = [];
  const candidates = [];

  candidates.push({
    label: "skill",
    resolve: () => require.resolve("playwright"),
    load: (resolved) => require(resolved),
  });
  candidates.push({
    label: "cwd",
    resolve: () => {
      const fromCwd = require("module").createRequire(path.join(process.cwd(), "noop.js"));
      return fromCwd.resolve("playwright");
    },
    load: (resolved) => require(resolved),
  });

  const siblingRoot = process.env.SAVTUFERDA_SKILL_ROOT;
  if (siblingRoot) {
    candidates.push({
      label: "SAVTUFERDA_SKILL_ROOT",
      resolve: () => require.resolve(path.join(siblingRoot, "node_modules", "playwright")),
      load: (resolved) => require(resolved),
    });
  }

  for (const candidate of candidates) {
    try {
      const resolved = candidate.resolve();
      return { playwright: candidate.load(resolved), from: resolved, source: candidate.label };
    } catch (error) {
      tried.push(candidate.label + ": " + String(error.message || error).split("\n")[0]);
    }
  }

  console.error(
    "Playwright bulunamadı. Çalışma dizininizde şunları çalıştırın:\n" +
      "  npm i -D playwright\n" +
      "  npx playwright install chromium\n" +
      "Alternatif: SAVTUFERDA_SKILL_ROOT=<savtuferda-lesson-page kökü> ile tekrar deneyin."
  );
  if (tried.length) console.error("Denenen yollar:\n- " + tried.join("\n- "));
  process.exit(2);
}

const loaded = loadPlaywright();
const { chromium } = loaded.playwright;
console.log("Playwright: " + loaded.from + " (" + loaded.source + ")");

const htmlPath = process.argv[2];
const outDir = process.argv[3] || "qa";
if (!htmlPath) {
  console.error("kullanım: node scripts/qa.js <html> <outDir>");
  process.exit(2);
}

const fileUrl = pathToFileURL(path.resolve(htmlPath)).href;
const problems = [];
const shots = [];

function check(condition, message) {
  if (!condition) problems.push(message);
}

// Google Fonts ağa çıkmasın: QA ortamı çevrimdışı olabileceği için istek boş
// CSS ile karşılanır; böylece font hatası konsol hatası gibi görünmez.
async function stubFonts(page) {
  await page.route("https://fonts.googleapis.com/**", (route) =>
    route.fulfill({ status: 200, contentType: "text/css", body: "" })
  );
  await page.route("https://fonts.gstatic.com/**", (route) =>
    route.fulfill({ status: 200, contentType: "font/woff2", body: "" })
  );
}

function watchPage(page, label) {
  page.on("pageerror", (error) => problems.push(`${label}: pageerror: ${error.message}`));
  page.on("console", (message) => {
    if (message.type() === "error") problems.push(`${label}: console: ${message.text()}`);
  });
}

async function overflowPixels(page) {
  return page.evaluate(() => {
    const root = document.documentElement;
    const body = document.body;
    const widest = Math.max(
      root ? root.scrollWidth : 0,
      body ? body.scrollWidth : 0
    );
    return widest - window.innerWidth;
  });
}

async function screenshot(page, name, options) {
  const target = path.join(outDir, name);
  await page.screenshot(Object.assign({ path: target }, options || {}));
  shots.push(name);
}

(async () => {
  fs.mkdirSync(outDir, { recursive: true });

  const browser = await chromium.launch();

  try {
    /* ---------- Masaüstü: yükleme, taşma, etkileşimler ---------- */
    const page = await browser.newPage({ viewport: { width: 1360, height: 900 } });
    watchPage(page, "desktop");
    await stubFonts(page);
    await page.goto(fileUrl, { waitUntil: "load" });
    await page.waitForTimeout(250);
    // Önceki QA çalışmasından kalan öğrenme kaydını temizle.
    await page.evaluate(() => {
      try {
        localStorage.clear();
      } catch (error) {
        /* yoksay */
      }
    });
    await page.reload({ waitUntil: "load" });
    await page.waitForTimeout(250);

    const total = await page.locator(".card").count();
    check(total > 0, "desktop: hiç .card yok");

    const overflow = await overflowPixels(page);
    check(overflow <= 1, `desktop: yatay taşma ${overflow}px`);

    const colorsOk = await page.evaluate(() =>
      Array.from(document.querySelectorAll(".card")).every((card) =>
        /--card\s*:/.test(card.getAttribute("style") || "")
      )
    );
    check(colorsOk, "desktop: her .card üzerinde satır içi --card rengi yok");

    /* Sıra: 1. Cümle başlıkta 2. Kart Başlığı'ndan önce gelmeli. */
    const orderState = await page.evaluate(() => {
      const card = document.querySelector(".card");
      if (!card) return null;
      const labels = Array.from(card.querySelectorAll(".label"));
      const sentence = labels.find((el) => el.textContent.trim().indexOf("1.") === 0);
      const title = labels.find((el) => el.textContent.trim().indexOf("2.") === 0);
      if (!sentence || !title) return null;
      return {
        sentenceTop: sentence.getBoundingClientRect().top,
        titleTop: title.getBoundingClientRect().top,
        bothInHead: !!sentence.closest(".card-head") && !!title.closest(".card-head"),
      };
    });
    check(!!orderState, "desktop: 1. Cümle / 2. Kart Başlığı etiketleri bulunamadı");
    if (orderState) {
      check(
        orderState.sentenceTop < orderState.titleTop,
        "desktop: 1. Cümle, 2. Kart Başlığı'ndan önce görünmüyor"
      );
      check(orderState.bothInHead, "desktop: 1. Cümle ve 2. Kart Başlığı .card-head içinde değil");
    }

    /* Başlık sağ kenara yaslanmalı: .word sağ kenarı başlık iç boşluğuna yakın. */
    const titleEdge = await page.evaluate(() => {
      const card = document.querySelector(".card");
      if (!card) return null;
      const head = card.querySelector(".card-head");
      const word = card.querySelector(".word");
      if (!head || !word) return null;
      const headRect = head.getBoundingClientRect();
      const wordRect = word.getBoundingClientRect();
      const paddingRight = parseFloat(getComputedStyle(head).paddingRight) || 0;
      return { delta: headRect.right - paddingRight - wordRect.right };
    });
    check(!!titleEdge, "desktop: .word veya .card-head bulunamadı");
    if (titleEdge) {
      check(
        titleEdge.delta >= -1 && titleEdge.delta <= 24,
        `desktop: .word sağ kenara yaslanmıyor (fark ${Math.round(titleEdge.delta)}px)`
      );
    }

    await screenshot(page, "desktop.png", { fullPage: true });

    /* TTS: [data-tts] var mı, stub'lanan speechSynthesis hata vermeden çağrılıyor mu? */
    const ttsCount = await page.locator("[data-tts]").count();
    check(ttsCount > 0, "desktop: [data-tts] düğmesi yok");
    await page.evaluate(() => {
      window.__spoken = 0;
      if (window.speechSynthesis) {
        window.speechSynthesis.cancel = () => {};
        window.speechSynthesis.speak = () => {
          window.__spoken += 1;
        };
      }
    });
    if (ttsCount > 0) {
      await page.locator("[data-tts]").first().click();
      const spoken = await page.evaluate(() => window.__spoken || 0);
      check(spoken === 1, `desktop: TTS speak çağrılmadı (${spoken})`);
    }

    /* Yazdırma */
    check((await page.locator("#printBtn").count()) === 1, "desktop: #printBtn yok");
    await page.evaluate(() => {
      window.__printed = 0;
      window.print = () => {
        window.__printed += 1;
      };
    });
    if ((await page.locator("#printBtn").count()) === 1) {
      await page.click("#printBtn");
      const printed = await page.evaluate(() => window.__printed || 0);
      check(printed === 1, `desktop: window.print çağrılmadı (${printed})`);
    }

    /* Öğrendim: aria-pressed, ilerleme, localStorage */
    check((await page.locator(".learn-btn").count()) > 0, "desktop: .learn-btn yok");
    if ((await page.locator(".learn-btn").count()) > 0) {
      await page.locator(".learn-btn").first().click();
      const learnState = await page.evaluate(() => {
        const button = document.querySelector(".learn-btn");
        const card = button ? button.closest(".card") : null;
        const lessonId = document.body.getAttribute("data-lesson-id") || "";
        const key = "alp:" + lessonId + ":learned";
        return {
          pressed: button ? button.getAttribute("aria-pressed") : null,
          progress: (document.querySelector("#progressText") || {}).textContent || "",
          stored: localStorage.getItem(key),
        };
      });
      check(learnState.pressed === "true", "desktop: .learn-btn aria-pressed=true değil");
      check(
        learnState.progress.trim() === `1 / ${total}`,
        `desktop: ilerleme "1 / ${total}" değil ("${learnState.progress.trim()}")`
      );
      let storedLength = -1;
      try {
        storedLength = JSON.parse(learnState.stored || "[]").length;
      } catch (error) {
        storedLength = -1;
      }
      check(storedLength === 1, "desktop: localStorage öğrenme anahtarı yazılmadı");
    }

    /* Daraltma: yalnızca gövde gizlenir, başlık ve toggle görünür kalır */
    check((await page.locator(".card-toggle").count()) > 0, "desktop: .card-toggle yok");
    if ((await page.locator(".card-toggle").count()) > 0) {
      const toggle = page.locator(".card-toggle").first();
      await toggle.click();
      const collapsedState = await page.evaluate(() => {
        const card = document.querySelector(".card");
        const head = card ? card.querySelector(".card-head") : null;
        const body = card ? card.querySelector(".card-body") : null;
        const sentence = card ? card.querySelector(".card-sentence") : null;
        const button = card ? card.querySelector(".card-toggle") : null;
        const box = button ? button.getBoundingClientRect() : null;
        return {
          collapsed: !!card && card.classList.contains("collapsed"),
          headVisible:
            !!head &&
            getComputedStyle(head).display !== "none" &&
            head.getBoundingClientRect().height > 0,
          sentenceHidden: !!sentence && getComputedStyle(sentence).display === "none",
          bodyHidden: !!body && getComputedStyle(body).display === "none",
          toggleClickable: !!box && box.width > 0 && box.height > 0,
        };
      });
      check(collapsedState.collapsed, "desktop: .card.collapsed eklenmedi");
      check(collapsedState.headVisible, "desktop: daraltınca .card-head görünmüyor");
      check(collapsedState.sentenceHidden, "desktop: daraltınca .card-sentence gizlenmedi");
      check(collapsedState.bodyHidden, "desktop: daraltınca .card-body gizlenmedi");
      check(collapsedState.toggleClickable, "desktop: daraltınca toggle tıklanamıyor");
      await screenshot(page, "card-collapsed.png", { fullPage: false });
      await toggle.click();
      const reopened = await page.evaluate(() =>
        document.querySelector(".card").classList.contains("collapsed")
      );
      check(!reopened, "desktop: daraltılmış kart toggle ile açılmadı");
    }

    /* Arama: terim ilk kartın kelimesinden/data-search'inden türetilir. */
    const hasSearch = (await page.locator("#searchInput").count()) === 1;
    check(hasSearch, "desktop: #searchInput yok");
    if (hasSearch) {
      const searchPlan = await page.evaluate(() => {
        // panel.js'teki normalize ile aynı kurallar (diakritik/elif/ya/te marbuta).
        const normalize = (value) =>
          String(value == null ? "" : value)
            .toLowerCase()
            .replace(/\u0307/g, "")
            .replace(/[\u064B-\u0652\u0670\u0640]/g, "")
            .replace(/[\u0622\u0623\u0625\u0671]/g, "\u0627")
            .replace(/\u0649/g, "\u064A")
            .replace(/\u0629/g, "\u0647")
            .replace(/\s+/g, " ")
            .trim();
        const cards = Array.from(document.querySelectorAll(".card"));
        const total = cards.length;
        if (!total) return null;
        const first = cards[0];
        const word = first.querySelector(".word");
        const strip = (token) =>
          token.replace(
            /^[\s"'“”«»()\[\]{}<>\/\\،,.;:!?_\-–—]+|[\s"'“”«»()\[\]{}<>\/\\،,.;:!?_\-–—]+$/g,
            ""
          );
        const tokens = [];
        const addTokens = (text) => {
          String(text || "")
            .split(/\s+/)
            .map(strip)
            .filter((token) => token.length > 1 && tokens.indexOf(token) === -1)
            .forEach((token) => tokens.push(token));
        };
        addTokens(word ? word.textContent : "");
        addTokens(first.getAttribute("data-search"));
        const counts = (term) =>
          cards.filter((card) =>
            normalize(card.getAttribute("data-search")).includes(normalize(term))
          ).length;
        const scored = tokens
          .map((term) => ({ term, count: counts(term) }))
          .filter((entry) => entry.count >= 1);
        // Önce sırayla ayırt edici (1 ≤ eşleşme < N) terim; yoksa en nadir terim.
        let chosen = scored.find((entry) => total === 1 || entry.count < total);
        if (!chosen && scored.length) {
          chosen = scored.slice().sort((a, b) => a.count - b.count)[0];
        }
        return { term: chosen ? chosen.term : "", expected: chosen ? chosen.count : 0, total };
      });
      check(!!searchPlan, "desktop: arama planı için .card bulunamadı");
      if (searchPlan) {
        check(searchPlan.term.length > 0, "desktop: arama terimi türetilemedi");
        check(
          searchPlan.expected >= 1,
          `desktop: türetilen arama terimi hiçbir karta uymuyor ("${searchPlan.term}")`
        );
        check(
          searchPlan.total === 1 || searchPlan.expected < searchPlan.total,
          `desktop: arama terimi tüm kartlara uyuyor ("${searchPlan.term}", ${searchPlan.expected}/${searchPlan.total})`
        );
        if (searchPlan.term) {
          await page.fill("#searchInput", searchPlan.term);
          const matches = await page.locator(".card:not([hidden])").count();
          check(
            matches === searchPlan.expected,
            `desktop: "${searchPlan.term}" aramasında ${matches} kart görünüyor (${searchPlan.expected} bekleniyor)`
          );
        }
      }
      await page.fill("#searchInput", "");
      const cleared = await page.locator(".card:not([hidden])").count();
      check(cleared === total, `desktop: arama temizlenince ${cleared} kart görünüyor (${total} bekleniyor)`);
    }

    /* Seviye filtresi: sayfadaki ilk data-level değeri seçilir. */
    const hasLevel = (await page.locator("#levelFilter").count()) === 1;
    check(hasLevel, "desktop: #levelFilter yok");
    if (hasLevel) {
      const levelPlan = await page.evaluate(() => {
        const rows = Array.from(document.querySelectorAll(".ex[data-level]"));
        const levels = [];
        rows.forEach((row) => {
          const value = row.getAttribute("data-level");
          if (value && levels.indexOf(value) === -1) levels.push(value);
        });
        const options = Array.from(document.querySelectorAll("#levelFilter option")).map(
          (option) => option.value
        );
        return { levels, options, total: rows.length };
      });
      const levelToTest =
        levelPlan.levels.find((value) => levelPlan.options.indexOf(value) !== -1) || null;
      if (levelPlan.total > 0 && levelToTest) {
        await page.selectOption("#levelFilter", levelToTest);
        const levelState = await page.evaluate((chosenLevel) => {
          const rows = Array.from(document.querySelectorAll(".ex[data-level]"));
          const visible = rows.filter((row) => row.getClientRects().length > 0);
          return {
            visibleChosen: visible.filter(
              (row) => row.getAttribute("data-level") === chosenLevel
            ).length,
            visibleOther: visible.filter(
              (row) => row.getAttribute("data-level") !== chosenLevel
            ).length,
          };
        }, levelToTest);
        check(
          levelState.visibleChosen > 0,
          `desktop: ${levelToTest} filtresinde ${levelToTest} örneği görünmüyor`
        );
        check(
          levelState.visibleOther === 0,
          `desktop: ${levelToTest} filtresinde ${levelState.visibleOther} farklı seviye örneği görünüyor`
        );
        await page.selectOption("#levelFilter", "all");
      }
    }

    /* Test modu + Cevabı Göster */
    const hasTestMode = (await page.locator("#testModeBtn").count()) === 1;
    const hasReveal = (await page.locator(".reveal-btn").count()) > 0;
    check(hasTestMode, "desktop: #testModeBtn yok");
    check(hasReveal, "desktop: .reveal-btn yok");
    if (hasTestMode) {
      await page.click("#testModeBtn");
      check(
        await page.evaluate(() => document.body.classList.contains("test-mode")),
        "desktop: test modu gövdeye eklenmedi"
      );
      const hiddenBefore = await page.evaluate(() => {
        const card = document.querySelector(".card");
        const row = card ? card.querySelector(".ex-tr") : null;
        return row ? getComputedStyle(row).display === "none" : false;
      });
      check(hiddenBefore, "desktop: test modunda .ex-tr gizlenmiyor");
      if (hasReveal) {
        await page.locator(".reveal-btn").first().click();
        const revealedState = await page.evaluate(() => {
          const card = document.querySelector(".card");
          const row = card ? card.querySelector(".ex-tr") : null;
          return {
            revealed: !!card && card.classList.contains("revealed"),
            shown: !!row && getComputedStyle(row).display !== "none",
          };
        });
        check(revealedState.revealed, "desktop: Cevabı Göster kartı revealed yapmadı");
        check(revealedState.shown, "desktop: Cevabı Göster .ex-tr göstermedi");
      }
      await screenshot(page, "test-mode.png", { fullPage: false });
    }

    /* Metin bağlantısı: hash + hedef kart vurgusu */
    check((await page.locator(".text-mark").count()) > 0, "desktop: .text-mark yok");
    if ((await page.locator(".text-mark").count()) > 0) {
      await page.locator(".text-mark").first().click();
      await page.waitForTimeout(1400);
      const markState = await page.evaluate(() => {
        const hash = window.location.hash;
        const target = hash.indexOf("#") === 0 ? document.getElementById(hash.slice(1)) : null;
        return {
          hash,
          isCard: !!target && target.classList.contains("card"),
          flash: !!target && target.classList.contains("target-flash"),
        };
      });
      check(/^#kelime-\d+$/.test(markState.hash), `desktop: hash #kelime-N değil ("${markState.hash}")`);
      check(markState.isCard, "desktop: metin bağlantısı bir karta gitmiyor");
      check(markState.flash, "desktop: hedef kart .target-flash almadı");
      await screenshot(page, "text-link.png", { fullPage: false });
    }

    await page.close();

    /* ---------- Mobil: konsol + yatay taşma ---------- */
    const mobile = await browser.newPage({ viewport: { width: 390, height: 844 } });
    watchPage(mobile, "mobile");
    await stubFonts(mobile);
    await mobile.goto(fileUrl, { waitUntil: "load" });
    await mobile.waitForTimeout(250);
    const mobileOverflow = await overflowPixels(mobile);
    check(mobileOverflow <= 1, `mobile: yatay taşma ${mobileOverflow}px`);
    await screenshot(mobile, "mobile.png", { fullPage: true });
    await mobile.close();
  } catch (error) {
    problems.push("qa: " + (error && error.message ? error.message : String(error)));
  } finally {
    await browser.close();
  }

  if (problems.length) {
    console.log("PROBLEMS:");
    problems.forEach((problem) => console.log("- " + problem));
    process.exitCode = 1;
  } else {
    console.log("OK: no errors, no overflow. Screenshots in " + outDir);
    process.exitCode = 0;
  }
})();
