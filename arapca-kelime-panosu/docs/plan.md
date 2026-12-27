# arabic-lesson-panel Skill Uygulama Planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** İşaretli bir Arapça metinden, Türkçe arayüzlü, tek dosyalık ve etkileşimli bir kelime öğretim paneli üreten `arabic-lesson-panel` skill'ini kurmak.

**Architecture:** Python standart kütüphanesiyle çalışan üç katman: `validate.py` JSON sözleşmesini denetler; `render.py` kartları ve sayfayı üretir; `build.py` `research.md` içindeki `approved: true` kapısını kontrol edip `panel.css`/`panel.js` ile tek HTML yazar. `check.py` içerik tekrarlarını ve çapaları, `qa.js` (Playwright) masaüstü/mobil taşma ve etkileşimleri denetler.

**Tech Stack:** Python 3.12 stdlib (`argparse`, `json`, `html`, `pathlib`, `unittest`), HTML/CSS/vanilla JS, Node + Playwright (yalnızca QA için).

**Spec:** `docs/2026-11-11-arabic-lesson-panel-design.md`

**Onaylanan görsel örnek:** `docs/ornek-kart-kalip-ifade.html`

---

## Global Constraints

- Tüm görev yolları `SKILL_ROOT = C:\Users\<user>\.config\opencode\skills\arabic-lesson-panel` altına görelidir.
- Python tarafında üçüncü parti paket kullanılmaz; testler `python -m unittest` ile çalışır.
- Çıktı tek HTML dosyasıdır; CSS ve JS bu dosyaya gömülür. Google Fonts dışında dış kaynak yoktur.
- Arayüz Türkçe, Arapça metinler `lang="ar" dir="rtl"` ile işaretlenir.
- `research.md` başında `approved: true` yoksa `build.py` HTML üretmez.
- `meta.slug` zorunludur; `<slug>` klasör adıyla aynı olmalıdır. Öğrenme kaydı `alp:<slug>:learned` anahtarını kullanır.
- Uydurma anlam, ayet, hadis, deyim, atasözü veya zıt anlam yazılmaz. Yerleşik zıt anlam yoksa `ant` boş bırakılır.
- Kart numaraları: 1 Cümle, 2 Başlık, 3 Sarf/Yapı, 4 & 5 Anlam, 6 Harf-i Cer, 7 Kullanım Notu, 8 Örnekler, 9 Sözlük, 10 Ek Kullanımlar, Ek Bilgi (numarasız), Konuşma Soruları (son numara).
- Opsiyonel blok yoksa numara kayar; boş bölüm açılmaz.
- Kalıp kartlarında `kind: "pattern"` ve `structure` kullanılır; `sarf` yazılmaz. Olumlu sütun sağda, olumsuz sütun solda; `أَلَّا = أَنْ + لَا`.
- `أَنْ` alan kalıplarda olumlu ve olumsuz biçim birlikte verilir; doğal değilse olumsuz zorlanmaz.
- Sorular 1–2 tanedir; kalıba uymayan veya mantık hatası olan ikinci soru yazılmaz.
- Kart başlığı sağa yaslanır; başlık altında kısa anlam tekrarı yapılmaz.
- Her görev sonunda çalışan test ve commit vardır. Skill kökü git deposu değilse ilk görevde `git init` çalıştırılır.

## Review Focus

1. **Çok işaretli satır:** Aynı satırdaki iki hedef iki kart üretir; iki kart aynı `line`/`sentence` değerini paylaşır. Tekrar denetimi kaynak cümleyi hata saymamalıdır (Task 7).
2. **`أَنْ` almayan kalıp:** `عَلَى الرَّحْبِ وَالسَّعَةِ` gibi kalıplarda olumsuz biçim zorlanmamalı; yapı tek sütun kalmalıdır (Task 3).
3. **Eksik opsiyonel blok:** Harf-i cer, sözlük veya ek kullanım yoksa numaralar kaymalı; boş etiket görünmemelidir (Task 2 ve Task 4).
4. **Boş zıt anlam:** `meaning.ant` boşsa “Zıt Anlam” satırı üretilmemeli; düzen bozulmamalıdır (Task 2).
5. **İşaret–kart uyuşmazlığı:** İşaretsiz hedef veya kartı olmayan `<mark>` build'i açık hata ile durdurmalıdır (Task 1 ve Task 5).
6. **HTML özel karakterleri:** Kart metninde `<`, `>`, `&` varsa çıktı kaçışlanmalı, sayfa bozulmamalıdır (Task 4).

---

## File Structure

```
C:\Users\<user>\.config\opencode\skills\arabic-lesson-panel\
  SKILL.md
  scripts\
    validate.py      # JSON sözleşmesi ve hata kodları
    render.py        # kart + sayfa HTML üretimi
    build.py         # onay kapısı + CSS/JS gömme + dosya yazma
    check.py         # tekrar, çapa, TODO ve harekeli yazım denetimi
    qa.js            # Playwright: taşma, konsol, etkileşim
  assets\
    panel.css        # açık tema, pastel kartlar, kalıp düzeni
    panel.js         # arama, filtre, test modu, öğrendim, TTS, daraltma
  examples\
    mini.json        # 3 kartlık çalışan örnek
    mini-research.md # approved: true + kaynaklar
    mini.md          # build/QA notu
    mini.html        # build çıktısı
  references\
    research-protocol.md
    card-schema.md
    design-system.md
    translation.md
  validation\
    2026-11-12-arabic-lesson-panel-green.md
  tests\
    factories.py
    test_validate.py
    test_render.py
    test_render_pattern.py
    test_render_page.py
    test_build.py
    test_check.py
    test_css.py
    test_skill_docs.py
```

---

### Task 1: Skill iskeleti ve doğrulama sözleşmesi

**Files:**
- Create: `scripts/validate.py`
- Create: `tests/factories.py`
- Create: `tests/test_validate.py`
- Create: `.gitignore`

**Interfaces:**
- `LessonError(Exception)` — `errors: list[str]` alanı taşır.
- `load_lesson(path: Path) -> dict`
- `validate_lesson(data: dict) -> list[str]` — hata yoksa boş liste; hatalar `kod: mesaj` biçiminde.
- `has_harakat(text: str) -> bool`
- Hata kodları: `meta`, `lines`, `mark_count`, `kind`, `card_num`, `card_line`, `word`, `harakat`, `sarf`, `structure`, `meaning`, `examples`, `senses`, `questions`, `extras`, `info`.

- [ ] **Step 1: Write the failing tests**

`tests/test_validate.py` içinde en az şu testler:

```python
class ValidateTests(unittest.TestCase):
    def test_valid_verb_has_no_errors(self):
        self.assertEqual(validate_lesson(lesson(cards=[verb_card()])), [])

    def test_mark_count_must_match_cards(self):
        data = lesson(cards=[verb_card()])
        data["lines"][0]["ar"] += " <mark>ثَانٍ</mark>"
        self.assertTrue(any(e.startswith("mark_count:") for e in validate_lesson(data)))

    def test_pattern_requires_structure(self):
        c = pattern_card()
        c.pop("structure")
        self.assertTrue(any(e.startswith("structure:") for e in validate_lesson(lesson(cards=[c]))))

    def test_unvocalized_word_errors(self):
        c = verb_card(word="ربى")
        self.assertTrue(any(e.startswith("harakat:") for e in validate_lesson(lesson(cards=[c]))))

    def test_one_question_is_allowed_three_is_not(self):
        c = verb_card(questions=[{"level": "A2", "ar": "مَنْ رَبَّاكَ؟"}])
        self.assertEqual(validate_lesson(lesson(cards=[c])), [])
        c["questions"] *= 3
        self.assertTrue(any(e.startswith("questions:") for e in validate_lesson(lesson(cards=[c]))))

    def test_ayat_requires_source(self):
        c = verb_card(extras=[{"tag": "ayet", "ar": "…", "tr": "…", "src": ""}])
        self.assertTrue(any(e.startswith("extras:") for e in validate_lesson(lesson(cards=[c]))))

    def test_multi_mark_line_can_share_sentence(self):
        data = lesson(cards=[verb_card(num=1), verb_card(num=2, word="ثَانٍ")])
        data["lines"][0]["ar"] = "<mark>رَبَّى</mark> … <mark>ثَانٍ</mark>"
        self.assertEqual(validate_lesson(data), [])
```

`tests/factories.py` iki fabrika üretir: `verb_card(**overrides)` ve `pattern_card(**overrides)`. Varsayılan içerik:

- `verb_card`: `kind="verb"`, `word="رَبَّى"`, üç `sarf` öğesi, `root="ر-ب-و"`, `sarfNote`, `meaning` (dolu), `harf`, `note`, 2 `examples`, 2 `senses`, 1 `extras`, 1 `info`, 1 `questions`.
- `pattern_card`: `kind="pattern"`, `word="مِنَ الْأَفْضَلِ أَنْ / أَلَّا"`, `structure` (positive + negative + note), `meaning`, `harf` (`chips` + `rows`), `note`, 2 `examples` (`form`: `positive`, `negative`), 1 `questions`; `sarf` yok.
- `lesson(cards)`: `meta` + tek satır `lines[0]` + kartlar. Satırdaki `<mark>` sayısı kart sayısına eşit olacak şekilde kurulur.

Arapça içerik için `docs/ornek-kart-kalip-ifade.html` ve `küçük-prenses-öğretim-paneli.html` kart 1 kullanılabilir. Fabrikadaki örnek, sözlük ve ek kullanım cümleleri birbirinden farklı olmalıdır; aksi halde `test_valid_*` testleri yanlış yere düşer.

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python -m unittest tests.test_validate -v`
Expected: FAIL — `ModuleNotFoundError: scripts.validate`

- [ ] **Step 3: Implement `scripts/validate.py`**

Kurallar:

- `meta` içinde `title`, `slug`, `brandAr`, `brandTr`, `lesson`, `updated` zorunlu; `slug` yalnızca `[a-z0-9-]` içerir.
- `lines` boş olamaz; her satırda `n`, `ar`, `tr` olmalı.
- Toplam `<mark>` sayısı kart sayısına eşit olmalı.
- `card.num` benzersiz ve 1..N sıralı olmalı; `card.line` var olan bir satıra işaret etmeli.
- `card.kind` ∈ `{verb, noun, adjective, pattern}`.
- `word` boş olamaz; `word` ve `sarf` değerleri en az bir hareke içermeli (`allowUnvocalized: true` istisnası).
- `kind != pattern`: `sarf` tam 3 öğe, her öğede `label` ve `value`.
- `kind == pattern`: `structure` zorunlu; `structure.positive.formula` boş olmayan liste, `example` ve `tr` zorunlu; `negative` varsa aynı kurallar.
- `meaning.ar` ve `meaning.tr` zorunlu; `ant` varsa boş olamaz, yoksa sorun değil.
- `harf.rows`: `kind == pattern` ve `harf` varsa zorunlu; her satırda `edat`, `role`, `example`. Fiil kartında opsiyonel.
- `examples` 2–4; `level` ∈ `{A2, B1, B2}`; `form` varsa ∈ `{positive, negative}`.
- `senses` opsiyonel; varsa 2–6; `kind == verb` ise en çok 7. Kalıp kartında boş olabilir.
- `questions` 1–2; `level` ∈ `{A2, B1}`.
- `extras` opsiyonel; en çok 3; `tag` ∈ `{mecaz, basın, deyim, atasözü, ayet, hadis}`; `ayet`/`hadis` için `src` zorunlu.

`.gitignore` içeriği: `__pycache__/`, `*.pyc`, `qa/`.

- [ ] **Step 4: Run the tests to verify they pass**

Run: `python -m unittest tests.test_validate -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add scripts/validate.py tests/factories.py tests/test_validate.py .gitignore
git commit -m "feat: add lesson schema validation"
```

---

### Task 2: Renderer çekirdeği ve dinamik numaralandırma

**Files:**
- Create: `scripts/render.py`
- Create: `tests/test_render.py`

**Interfaces:**
- `section_numbers(card: dict) -> dict[str, str | None]` — anahtarlar: `sentence`, `title`, `sarf`, `structure`, `meaning`, `harf`, `note`, `examples`, `senses`, `extras`, `questions`. Anlam her zaman `"4 & 5"`; sonraki numaralar 6'dan başlar.
- `render_card(card: dict) -> str`
- `render_sentence(card: dict) -> str`
- `render_title(card: dict) -> str`
- `render_sarf(card: dict) -> str`
- `render_meaning(card: dict) -> str`
- `render_questions(card: dict, number: str) -> str`

- [ ] **Step 1: Write the failing tests**

```python
class RenderCoreTests(unittest.TestCase):
    def test_full_verb_numbers(self):
        n = section_numbers(verb_card())
        self.assertEqual(n["sentence"], "1")
        self.assertEqual(n["title"], "2")
        self.assertEqual(n["sarf"], "3")
        self.assertEqual(n["meaning"], "4 & 5")
        self.assertEqual(n["harf"], "6")
        self.assertEqual(n["note"], "7")
        self.assertEqual(n["examples"], "8")
        self.assertEqual(n["senses"], "9")
        self.assertEqual(n["extras"], "10")
        self.assertEqual(n["questions"], "11")

    def test_numbers_shift_when_optional_blocks_are_missing(self):
        c = verb_card(harf=None, senses=[], extras=[])
        n = section_numbers(c)
        self.assertIsNone(n["harf"])
        self.assertEqual(n["note"], "6")
        self.assertEqual(n["examples"], "7")
        self.assertEqual(n["questions"], "8")

    def test_title_has_no_meaning_repeat(self):
        html = render_title(pattern_card())
        self.assertIn('class="title-head"', html)
        self.assertIn('class="word"', html)
        self.assertNotIn("meaning-ar", html)

    def test_meaning_rendered_once(self):
        html = render_card(verb_card())
        self.assertEqual(html.count('class="meaning-ar'), 1)
        self.assertEqual(html.count('class="meaning-tr"'), 1)

    def test_empty_ant_does_not_render_ant(self):
        c = verb_card(meaning={**verb_card()["meaning"], "ant": ""})
        html = render_meaning(c)
        self.assertNotIn('class="ant-item"', html)
        self.assertNotIn("Zıt Anlam:", html)

    def test_html_is_escaped(self):
        c = verb_card(note="<script>alert(1)</script>")
        html = render_card(c)
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn("<script>alert(1)</script>", html)
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python -m unittest tests.test_render -v`
Expected: FAIL — `ModuleNotFoundError: scripts.render`

- [ ] **Step 3: Implement the renderer core**

- `section_numbers`: anlamdan sonra `next=6`; sırayla `harf`, `note`, `examples`, `senses`, `extras`, `questions` bloklarından var olanlara numara ver. `info` numara almaz.
- `render_title`: `title-head` içinde solda rozet, sağda `label`; altında `word`; kalıpta `form-badges` (`Olumsuz أَلَّا` solda, `Olumlu أَنْ` sağda).
- `render_sarf`: üç `sarf-form`; `dir="rtl"`.
- `render_meaning`: `4 & 5. Anlam ve Eş/Zıt Anlamlılar` başlığı; `meaning-ar` + `meaning-tr`; `syn`/`ant` varsa sağa yaslı satır; ikisi de yoksa kutu açma. `ant` boşsa `ant-item` üretme.
- `render_questions`: `q` kutuları; numara dışarıdan gelir.
- `render_card` bu görevde yalnızca cümle, başlık, sarf, anlam ve soruları üretir; sözlük, ek kullanım ve Ek Bilgi Task 4'te eklenir.
- Tüm metinler `html.escape` ile kaçışlanır; Arapça bloklar `lang="ar" dir="rtl"`.

- [ ] **Step 4: Run the tests to verify they pass**

Run: `python -m unittest tests.test_render -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add scripts/render.py tests/test_render.py
git commit -m "feat: render vocabulary cards with dynamic numbering"
```

---

### Task 3: Kalıp kartı renderer'ı

**Files:**
- Modify: `scripts/render.py`
- Create: `tests/test_render_pattern.py`

**Interfaces:**
- `render_structure(card: dict) -> str`
- `render_pattern_examples(card: dict) -> str`
- `render_edat_table(card: dict) -> str`
- `render_syn_ant(card: dict) -> str`

- [ ] **Step 1: Write the failing tests**

```python
class PatternRenderTests(unittest.TestCase):
    def test_positive_column_is_after_negative(self):
        html = render_structure(pattern_card())
        self.assertLess(html.index("compare-col minus"), html.index("compare-col plus"))
        self.assertIn("OLUMSUZ", html)
        self.assertIn("OLUMLU", html)

    def test_pattern_without_negative_renders_one_column(self):
        c = pattern_card()
        c["structure"].pop("negative")
        html = render_structure(c)
        self.assertIn("compare-col plus", html)
        self.assertNotIn("compare-col minus", html)

    def test_pattern_examples_are_grouped_by_form(self):
        html = render_pattern_examples(pattern_card())
        self.assertLess(html.index("compare-col minus"), html.index("compare-col plus"))
        self.assertEqual(html.count("compare-col"), 2)

    def test_edat_table_is_rtl(self):
        html = render_edat_table(pattern_card())
        self.assertIn('class="edat-table"', html)
        self.assertIn('dir="rtl"', html)
        self.assertIn("مِنْ", html)
        self.assertIn("أَلَّا", html)

    def test_syn_ant_row_has_label_left_value_right(self):
        html = render_syn_ant(pattern_card())
        self.assertIn('class="syn-label"', html)
        self.assertIn('class="syn-value', html)
        self.assertLess(html.index("syn-label"), html.index("syn-value"))

    def test_pattern_meaning_rendered_once(self):
        html = render_card(pattern_card())
        self.assertEqual(html.count('class="meaning-ar'), 1)

    def test_non_an_pattern_has_no_positive_badge(self):
        c = pattern_card()
        c["structure"] = {"positive": {"formula": ["عَلَى", "الرَّحْبِ", "وَالسَّعَةِ"],
                                        "example": "عَلَى الرَّحْبِ وَالسَّعَةِ.",
                                        "tr": "Başüstüne, memnuniyetle."}}
        html = render_structure(c)
        self.assertNotIn("OLUMLU", html)
        self.assertNotIn(">أَنْ<", html)
        self.assertIn("YAPI", html)
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python -m unittest tests.test_render_pattern -v`
Expected: FAIL — `AttributeError` / eksik fonksiyonlar

- [ ] **Step 3: Implement pattern rendering**

- `render_structure`: iki sütun; DOM sırası **olumsuz önce, olumlu sonra** (böylece olumlu sağda görünür). Her sütunda `label`/`tag` (veri varsa) veya `أَنْ`/`أَلَّا` varsayılanı; `formula-stack`, örnek ve Türkçesi. `negative` yoksa ve `tag` yoksa başlık `YAPI`, Arapça form etiketi yok.
- `render_card`, `kind == "pattern"` ise `render_structure` ve `render_pattern_examples` kullanır; `sarf` dalı çalışmaz.
- `render_title`: form rozetlerini yalnızca `أَنْ`/`أَلَّا` veya açık `label`/`tag` varsa bas; `أَنْ` almayan tek sütunlu kalıpta rozet yok.
- `render_pattern_examples`: `form` alanına göre iki sütun; olumsuz önce, olumlu sonra. `form` yoksa örnekleri tek sütunda göster.
- `render_edat_table`: `harf.rows` üzerinden `Edat | Görevi | Örnek`, `class="edat-table"`, `dir="rtl"`; `أَلَّا` satırında `أَنْ + لَا`.
- `render_syn_ant`: `syn-ant-row`; etiket solda, Arapça değer sağda. `ant` boşsa yalnızca `syn` satırı.

- [ ] **Step 4: Run the tests to verify they pass**

Run: `python -m unittest tests.test_render_pattern -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add scripts/render.py tests/test_render_pattern.py
git commit -m "feat: render pattern cards with positive and negative forms"
```

---

### Task 4: Sayfa kabuğu, sözlük/ek kullanım ve metin tablosu

**Files:**
- Modify: `scripts/render.py`
- Create: `tests/test_render_page.py`

**Interfaces:**
- `render_senses(card: dict, number: str) -> str`
- `render_extras(card: dict, number: str) -> str`
- `render_info(card: dict) -> str`
- `render_examples(card: dict, number: str) -> str`
- `render_text_table(lesson: dict) -> str`
- `render_page(lesson: dict, css: str, js: str) -> str`

- [ ] **Step 1: Write the failing tests**

```python
class PageRenderTests(unittest.TestCase):
    def test_senses_and_extras_get_numbers_9_and_10(self):
        html = render_card(verb_card())
        self.assertIn("9. Arapça Sözlüklerde", html)
        self.assertIn("10. Ek Kullanımlar", html)

    def test_no_senses_extras_moves_questions_to_9(self):
        html = render_card(verb_card(senses=[], extras=[]))
        self.assertIn("9. Konuşma Soruları", html)

    def test_info_is_unnumbered_and_before_questions(self):
        html = render_card(verb_card())
        self.assertIn("Ek Bilgi", html)
        self.assertNotIn("11. Ek Bilgi", html)
        self.assertLess(html.index("Ek Bilgi"), html.index("Konuşma Soruları"))

    def test_pattern_card_includes_edat_table_and_sixth_block(self):
        html = render_card(pattern_card())
        self.assertIn("6. Harf-i Cer ve Edatlar", html)
        self.assertIn('class="edat-table"', html)

    def test_verb_card_includes_examples_block(self):
        html = render_card(verb_card())
        self.assertIn("8. Metindeki Anlamıyla Örnekler (A2–B2)", html)
        self.assertIn('data-level="A2"', html)
        self.assertLess(html.index("7. Kullanım Notu"), html.index("8. Metindeki Anlamıyla Örnekler"))

    def test_page_inlines_css_js_and_data(self):
        html = render_page(lesson(cards=[verb_card()]), "/*css*/", "/*js*/")
        self.assertIn("<style>", html)
        self.assertIn("/*css*/", html)
        self.assertIn('id="lesson-data"', html)
        self.assertIn("/*js*/", html)
        self.assertIn('lang="tr"', html)

    def test_text_table_links_to_card_ids(self):
        html = render_page(lesson(cards=[verb_card()]), "", "")
        self.assertIn('href="#kelime-1"', html)
        self.assertIn('id="kelime-1"', html)

    def test_json_script_cannot_break_out(self):
        c = verb_card(note="</script><script>alert(1)</script>")
        html = render_page(lesson(cards=[c]), "", "")
        self.assertNotIn("</script><script>alert(1)</script>", html)
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python -m unittest tests.test_render_page -v`
Expected: FAIL — eksik fonksiyonlar

- [ ] **Step 3: Implement the page shell and optional blocks**

- `render_senses`: başlık `N. Arapça Sözlüklerde «X» … Anlamları`; her maddede Arapça tanım, Türkçe karşılık, tam harekeli örnek ve çeviri.
- `render_extras`: başlık `N. Ek Kullanımlar (Mecaz · Basın · Deyim · Atasözü · Ayet · Hadis)`; etiket + Arapça + Türkçe + kaynak.
- `render_info`: numarasız `Ek Bilgi`.
- `render_examples`: pattern dışı kartlarda `N. Metindeki Anlamıyla Örnekler (A2–B2)` başlığıyla düz liste; her örnekte seviye rozeti, `data-level`, Arapça ve Türkçe.
- `render_card`: `kind == "pattern"` ise 6. blokta `render_edat_table`, anlam bloğunda `render_syn_ant`; fiil/isim/sıfat kartlarında 8. blokta `render_examples`. Sözlük/ek kullanım/Ek Bilgi blokları bu görevde bağlanır.
- `render_text_table`: satırlardaki `<mark>`ları `#kelime-N` bağlantısına çevir; her kartın `id="kelime-N"` olması.
- `render_page`: `<html lang="tr">`, hero, kontrol çubuğu, indeks, kartlar, metin tablosu, `#lesson-data` JSON ve gömülü JS. JSON yazarken `</` → `<\/`.
- `<head>`: Google Fonts `Amiri` + `Inter` bağlantısı; çevrimdışı için `serif` / `system-ui` yedeği.
- Kontrol çubuğu şu kimlikleri taşır: `#searchInput`, `#levelFilter`, `#searchCount`, `#testModeBtn`, `#trToggleBtn`, `#collapseAll`, `#printBtn`, `#progressText`, `#progressBar`.
- `<body data-lesson-id="{meta.slug}">`; JS öğrenme anahtarını buradan okur.
- Kart `article` üzerinde `id`, `data-search`, `data-num`; örnek satırlarında `data-level` ve `data-form`.

- [ ] **Step 4: Run the tests to verify they pass**

Run: `python -m unittest tests.test_render_page -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add scripts/render.py tests/test_render_page.py
git commit -m "feat: assemble single-file lesson page"
```

---

### Task 5: Build CLI ve zorunlu onay kapısı

**Files:**
- Create: `scripts/build.py`
- Create: `tests/test_build.py`
- Create: `assets/panel.css` (placeholder; Task 6 dolduracak)
- Create: `assets/panel.js` (placeholder; Task 9 dolduracak)

**Interfaces:**
- `check_approval(research_path: Path) -> None` — yoksa `LessonError("approval: ...")`.
- `build(lesson_path: Path, out_path: Path, *, require_approval: bool = True) -> Path`
- `main(argv: list[str] | None = None) -> int`

- [ ] **Step 1: Write the failing tests**

```python
class BuildTests(unittest.TestCase):
    def test_build_writes_html(self):
        with temp_lesson(approved=True) as tmp:
            out = Path(tmp) / "out.html"
            build(Path(tmp) / "lesson.json", out)
            self.assertTrue(out.exists())
            self.assertIn("<html", out.read_text(encoding="utf-8"))

    def test_build_refuses_without_approved(self):
        with temp_lesson(approved=False) as tmp:
            out = Path(tmp) / "out.html"
            with self.assertRaises(LessonError):
                build(Path(tmp) / "lesson.json", out)
            self.assertFalse(out.exists())

    def test_build_refuses_approved_false_text(self):
        with temp_lesson(research="approved: false") as tmp:
            with self.assertRaises(LessonError):
                build(Path(tmp) / "lesson.json", Path(tmp) / "out.html")

    def test_cli_prints_output_path(self):
        with temp_lesson(approved=True) as tmp:
            code = main([str(Path(tmp) / "lesson.json"), str(Path(tmp) / "out.html")])
            self.assertEqual(code, 0)
```

`temp_lesson` test yardımcısı `tests/factories.py` içinde olur; geçici klasöre `lesson.json` ve `research.md` yazar. `approved=True` ise `approved: true`, değilse hiç yazmaz. `todo=True` ise bir kartın `note` alanına `TODO` koyar.

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python -m unittest tests.test_build -v`
Expected: FAIL — `ModuleNotFoundError: scripts.build`

- [ ] **Step 3: Implement `build.py`**

- `check_approval`: önce kanonik `research.md` bak; yoksa `<stem>-research.md` fallback kullan. Kanonik dosya varsa ve `approved: true` değilse, named fallback `true` olsa bile reddet. Hata mesajı hangi dosyanın kapıyı açtığını söyler.
- `build`: JSON yükle → `validate_lesson` → hata varsa `LessonError` → onay kapısı → `assets/panel.css` ve `assets/panel.js` oku → `render_page` → `out_path.write_text(..., encoding="utf-8")`.
- Task 5'te iki varlık dosyası boş placeholder olarak oluşturulur; Task 6 CSS'i, Task 9 JS'i doldurur. Build testleri placeholder ile çalışır.
- Varlıklar `Path(__file__).resolve().parent.parent / "assets"` üzerinden bulunur.
- `main`: `argparse` ile iki konum argümanı; hata durumunda mesajı stderr'e yazıp 1 döndür; başarıda yolu yazdırıp 0 döndür.
- Hata durumunda yarım HTML bırakma.

- [ ] **Step 4: Run the tests to verify they pass**

Run: `python -m unittest tests.test_build -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add scripts/build.py tests/test_build.py assets/panel.css assets/panel.js
git commit -m "feat: add build CLI with mandatory research approval"
```

---

### Task 6: Tasarım sistemi CSS'i

**Files:**
- Modify: `assets/panel.css` (Task 5 placeholder'ını doldur)
- Create: `tests/test_css.py`

**Interfaces:**
- CSS sınıfları renderer ile birebir eşleşir: `.hero`, `.controls`, `.card`, `.label`, `.sarf-form`, `.compare`, `.compare-col.plus`, `.compare-col.minus`, `.form-badges`, `.form-chip`, `.edat-table`, `.syn-ant-row`, `.ant-item`, `.test-mode`, `.collapsed`, `.learned`.

- [ ] **Step 1: Write the failing tests**

```python
class CssTests(unittest.TestCase):
    def test_required_selectors_exist(self):
        css = (ROOT / "assets" / "panel.css").read_text(encoding="utf-8")
        for sel in [".card", ".label", ".sarf-form", ".compare-col.plus", ".compare-col.minus",
                    ".edat-table", ".syn-ant-row", ".ant-item", ".test-mode", ".collapsed"]:
            self.assertIn(sel, css)

    def test_mobile_and_print_rules_exist(self):
        css = (ROOT / "assets" / "panel.css").read_text(encoding="utf-8")
        self.assertIn("@media (max-width: 720px)", css)
        self.assertIn("@media print", css)
    def test_no_external_urls(self):
        css = (ROOT / "assets" / "panel.css").read_text(encoding="utf-8")
        self.assertNotIn("url(http", css)
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python -m unittest tests.test_css -v`
Expected: FAIL — dosya yok

- [ ] **Step 3: Implement `panel.css`**

- Baz tasarımı `küçük-prenses-öğretim-paneli.html` dosyasının CSS'inden uyarla: açık tema, pastel kartlar, renkli üst şerit, sarf, anlam, örnek, sözlük, ek kullanım, sorular, metin tablosu, yazdırma.
- Her kartın rengi `style="--card: #..."` ile gelir; yumuşak zemin `color-mix(in srgb, var(--card) 12%, white)` ile üretilir.
- Kalıp düzeni: `.compare` iki sütun; `@media (max-width:720px)` tek sütun ve `.compare-col.plus { order:-1; }`.
- `6. Harf-i Cer` tablosu: `direction:rtl`, sağa yaslı.
- `Eş Anlam`: `.syn-ant-row` iki uçlu; değer sağda.
- Test modu: `body.test-mode` altında Türkçe çevirileri gizle; `.revealed` sınıfı o kartın çevirilerini göster.
- `prefers-reduced-motion` ve yazdırma stilleri.

- [ ] **Step 4: Run the tests to verify they pass**

Run: `python -m unittest tests.test_css -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add assets/panel.css tests/test_css.py
git commit -m "feat: add pastel panel design system"
```

---

### Task 7: Statik içerik denetimi `check.py`

**Files:**
- Create: `scripts/check.py`
- Modify: `scripts/build.py` (render sonrası `check_lesson` çağrısı)
- Create: `tests/test_check.py`

**Interfaces:**
- `check_lesson(data: dict, html: str | None = None) -> list[str]` — hata kodları: `duplicate`, `anchor`, `todo`, `harakat`, `mark_count`.
- `normalize(text: str) -> str` — harekeleri, tatvili ve noktalama işaretlerini temizler; boşlukları sadeleştirir.
- `main(argv: list[str] | None = None) -> int`

- [ ] **Step 1: Write the failing tests**

```python
class CheckTests(unittest.TestCase):
    def test_duplicate_example_and_sense_is_flagged(self):
        c = verb_card()
        c["senses"][0]["exampleAr"] = c["examples"][0]["ar"]
        errs = check_lesson(lesson(cards=[c]))
        self.assertTrue(any(e.startswith("duplicate:") for e in errs))

    def test_shared_source_sentence_is_not_a_duplicate(self):
        c1, c2 = verb_card(num=1), verb_card(num=2, word="ثَانٍ")
        data = lesson(cards=[c1, c2])
        self.assertFalse(any(e.startswith("duplicate:") for e in check_lesson(data)))

    def test_example_cannot_copy_source_sentence(self):
        c = verb_card()
        c["examples"][0]["ar"] = c["sentence"]["ar"]
        errs = check_lesson(lesson(cards=[c]))
        self.assertTrue(any(e.startswith("duplicate:") for e in errs))

    def test_missing_anchor_is_flagged(self):
        html = '<a href="#kelime-2">x</a><article id="kelime-1"></article>'
        errs = check_lesson(lesson(cards=[verb_card()]), html)
        self.assertTrue(any(e.startswith("anchor:") for e in errs))

    def test_todo_is_flagged(self):
        c = verb_card(note="TODO: düzelt")
        errs = check_lesson(lesson(cards=[c]))
        self.assertTrue(any(e.startswith("todo:") for e in errs))

    def test_valid_lesson_is_clean(self):
        self.assertEqual(check_lesson(lesson(cards=[verb_card()])), [])

    def test_build_refuses_check_errors(self):
        with temp_lesson(approved=True, todo=True) as tmp:
            with self.assertRaises(LessonError):
                build(Path(tmp) / "lesson.json", Path(tmp) / "out.html")
            self.assertFalse((Path(tmp) / "out.html").exists())
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python -m unittest tests.test_check -v`
Expected: FAIL — `ModuleNotFoundError: scripts.check`

- [ ] **Step 3: Implement `check.py`**

- `normalize`: Unicode harakeleri (`\u064B-\u0652`), tatvil (`\u0640`), Arapça noktalama ve fazla boşlukları temizle; küçük harfe çevir.
- Tekrar taraması: `examples[].ar`, `senses[].exampleAr`, `extras[].ar` arasında normalize eşitlik. Kaynak cümleler kendi arasında tekrar sayılmaz (iki kart aynı kaynak cümleyi paylaşabilir); ancak bir örnek/sözlük/ek kullanım cümlesi kaynak `sentence.ar` ile aynıysa `duplicate` hatası ver.
- `todo`: tüm metin alanlarında `TODO`, `TBD`, `…` yer tutucusu.
- `harakat`: `word` ve `sarf` değerlerinde hareke yoksa uyarı/hata.
- `anchor`: HTML verilmişse `href="#kelime-N"` hedefleri ile `id="kelime-N"` eşleşmeli.
- `mark_count`: `<mark>` sayısı kart sayısına eşit olmalı.
- `main`: `lesson.json` ve isteğe bağlı `output.html`; hata varsa listele ve 1 döndür, yoksa `OK` yaz ve 0 döndür.
- `build.py` entegrasyonu: `render_page` çıktısından sonra `check_lesson(data, html)` çağır; hata varsa `LessonError` fırlat ve dosyayı yazma.

- [ ] **Step 4: Run the tests to verify they pass**

Run: `python -m unittest tests.test_check -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add scripts/check.py tests/test_check.py
git commit -m "feat: add duplicate, anchor and content checks"
```

---

### Task 8: Üç kartlık çalışan örnek ders

**Files:**
- Create: `examples/mini.json`
- Create: `examples/mini-research.md`
- Create: `examples/mini.md`
- Create: `examples/mini.html` (build çıktısı)

**İçerik:**
- Fiil kartı: `رَاعَى / يُرَاعِي` (kaynak: `küçük-prenses-öğretim-paneli.html` kart 2; sözlük bloğu vardır).
- Kalıp kartı: `مِنَ الْأَفْضَلِ أَنْ / أَلَّا` (kaynak: `docs/ornek-kart-kalip-ifade.html`).
- İsim kartı: `عِنَايَة` (kaynak: `küçük-prenses-öğretim-paneli.html` kart 3).
- Üç kart da `kind`, `line`, tam harekeli metin, en az 2 örnek, 2 sözlük anlamı ve 1–2 soru taşır. Kalıp kartında `structure` vardır; olumlu sağda, olumsuz solda.

- [ ] **Step 1: Write `examples/mini-research.md`**

İlk anlamlı satır `approved: true` olacak. Ardından her kelime için seçilen anlamlar, kaynaklar (almaany, ayet/hadis referansı) ve doğrulanamayan noktalar yazılır.

- [ ] **Step 2: Write `examples/mini.json` and `examples/mini.md`**

`mini.md` şunları içerir: build komutu, beklenen kart sayısı, hangi blokların hangi numarayı aldığı, QA komutu.

- [ ] **Step 3: Build the example**

Run: `python scripts/build.py examples/mini.json examples/mini.html`
Expected: `examples/mini.html` oluşur; komut çıktı yolunu yazar.

- [ ] **Step 4: Run the static check**

Run: `python scripts/check.py examples/mini.json examples/mini.html`
Expected: `OK`

- [ ] **Step 5: Commit**

```bash
git add examples/mini.json examples/mini-research.md examples/mini.md examples/mini.html
git commit -m "docs: add three-card example lesson"
```

---

### Task 9: Panel etkileşimleri ve tarayıcı QA'sı

**Files:**
- Modify: `assets/panel.js` (Task 5 placeholder'ını doldur)
- Modify: `assets/panel.css` (`.card-head` / `.card-body` collapse kuralı, başlık sağ kenarı)
- Create: `scripts/qa.js`
- Create: `package.json` (Playwright devDependency)
- Modify: `scripts/render.py` (gerekli `data-*`, butonlar, `--card` rengi, kart başlık/gövde sarmalı)

**Interfaces:**
- HTML seçicileri: `#searchInput`, `#levelFilter`, `#searchCount`, `#testModeBtn`, `#trToggleBtn`, `#collapseAll`, `#printBtn`, `#progressText`, `#progressBar`, `.card`, `.learn-btn`, `.reveal-btn`, `.card-toggle`, `[data-tts]`, `.text-mark`.
- `qa.js` CLI: `node scripts/qa.js <html> <outDir>`.
- Playwright çözümlemesi: önce skill kökündeki `node_modules`, sonra çalışma dizini; bulunamazsa `npm i -D playwright && npx playwright install chromium` komutunu yazdır.

- [ ] **Step 1: Write the failing browser checks in `scripts/qa.js`**

Kontroller (örnek derse özel değil; sayfadan okunur):

- Toplam kart sayısı `N` = `.card` sayısı.
- Masaüstü 1360×900 ve mobil 390×844: konsol hatası yok, yatay taşma yok.
- Arama: ilk kartın `data-search` ilk kelimesiyle ara; eşleşen kart sayısı `>=1`; temizleyince `N`.
- Seviye filtresi: sayfada bulunan ilk `data-level` değerini seç; o seviyede en az bir örnek görünür, diğer seviyeler görünmez. Hiç `data-level` yoksa atla.
- Test modu, reveal, öğrendim (`1 / N`), daraltma, TTS, yazdırma, metin bağlantısı aynı.
- Görsel sıra: `1. Cümle` bloku `2. Kart Başlığı`ndan önce gelir; başlık sağ kenara yakın durur (desktop, tolerans ~24px).
- Her `.card` üzerinde `style="--card: #..."` var.

Çıktı: hata yoksa `OK: no errors, no overflow. Screenshots in <outDir>`, varsa `PROBLEMS:` ve 1 çıkış kodu.

- [ ] **Step 2: Run it against the example to verify it fails**

Run: `node scripts/qa.js examples/mini.html qa`
Expected: FAIL — `panel.js` yok veya seçiciler eksik.

- [ ] **Step 3: Implement `panel.js`**

- Arama: normalize edilmiş `data-search` üzerinde filtre; `#searchCount` güncelle.
- Seviye filtresi: `data-level` taşıyan örnek satırlarını göster/gizle; eşleşme yoksa kart içinde `Bu seviyede örnek yok` notu.
- Test modu: `body.classList.toggle("test-mode")`; `#trToggleBtn` aynı işlevi görür.
- `Cevabı Göster`: kartın `.revealed` sınıfını açar; tekrar tıklanınca kapatır.
- Öğrendim: `localStorage` anahtarı `alp:<lessonId>:learned`; JSON dizi; buton `aria-pressed`; ilerleme çubuğu.
- `render_card`: `.card` üzerinde `style="--card: {color}"`; `.card-head` içinde önce `render_sentence(card)` (`.card-sentence`), sonra başlık/rozet/aksiyonlar; `.card-body` 3. blokla başlar. Başlık satırı tam genişlikte sağa yaslanır; aksiyonlar alt satıra sarar. `assets/panel.css` içinde `.card.collapsed .card-sentence, .card.collapsed .card-body { display:none; }`; başlık ve toggle görünür kalır.
- `package.json`: `devDependencies.playwright`; `qa.js` önce skill kökü, sonra cwd, en son `SAVTUFERDA_SKILL_ROOT` env ile sibling fallback dener ve seçilen yolu loglar.
- Daraltma: `.collapsed`; `#collapseAll` tüm kartları açar/kapatır.
- TTS: `data-tts-text` ile `SpeechSynthesisUtterance`, `lang="ar-SA"`; buton yoksa sessizce geç.
- Yazdırma: `window.print()`.
- Metin bağlantısı: hash'e git, kartı `.target-flash` ile vurgula.

- [ ] **Step 4: Rebuild the example and run the browser QA**

Run: `python scripts/build.py examples/mini.json examples/mini.html`
Run: `node scripts/qa.js examples/mini.html qa`
Expected: `OK: no errors, no overflow. Screenshots in qa`

- [ ] **Step 5: Commit**

```bash
git add assets/panel.js scripts/qa.js scripts/render.py examples/mini.html
git commit -m "feat: add search, test mode, progress and browser QA"
```

---

### Task 10: `SKILL.md` ve referans belgeleri

**Files:**
- Create: `SKILL.md`
- Create: `references/research-protocol.md`
- Create: `references/card-schema.md`
- Create: `references/design-system.md`
- Create: `references/translation.md`
- Create: `tests/test_skill_docs.py`

- [ ] **Step 1: Write the failing docs tests**

```python
class SkillDocsTests(unittest.TestCase):
    def test_frontmatter(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: arabic-lesson-panel\n"))
        self.assertIn("description:", text)

    def test_commands_and_gates_are_documented(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for required in ["scripts/build.py", "scripts/check.py", "scripts/qa.js",
                         "approved: true", "savtuferda-lesson-page"]:
            self.assertIn(required, text)

    def test_references_exist(self):
        for name in ["research-protocol.md", "card-schema.md", "design-system.md", "translation.md"]:
            self.assertTrue((ROOT / "references" / name).exists())
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python -m unittest tests.test_skill_docs -v`
Expected: FAIL — dosyalar yok

- [ ] **Step 3: Write `SKILL.md`**

Şu bölümleri içerir:

- **Ne zaman kullanılır:** işaretli Arapça metin + statik panel isteği; animasyon isteği bu skill'in dışında.
- **Açıklama:** “statik panel / kelime kartları” vurgusu; `arabic-lesson-page` ve `savtuferda-lesson-page` ile karışmaması.
- **Girdi kapısı:** `<mark>` yoksa dur; kelime seçme.
- **Araştırma kapısı:** `research.md` özeti → öğretmen onayı → `approved: true` → build.
- **İş akışı:** çeviri → araştırma → JSON → build → check → QA → rapor.
- **Komutlar:** `python scripts/build.py ...`, `python scripts/check.py ...`, `node scripts/qa.js ...`.
- **Durma noktaları:** işaretsiz metin, doğrulanamayan kaynak, şüpheli hadis, harekeli yazım eksikliği, uydurma zıt anlam.
- **Devir:** animasyon istenirse `savtuferda-lesson-page` skill'ine devret; o skill'i değiştirme.
- **Çıktılar:** `lessons/<slug>/<slug>.json`, `research.md`, `<Ders>-Ogretim-Paneli.html`, `qa/`.

- [ ] **Step 4: Write the four references**

- `research-protocol.md`: almaany Arapça-Arapça, 3–6 anlam, deyim/atasözü, basın, ayet/hadis, TDK, kaynak kaydı.
- `card-schema.md`: §9 şeması; `meta.slug`, `kind`, `sarf`/`structure` (`positive`/`negative` + `tr`), `harf.rows`, `examples.form`, `questions` 1–2, `extras` etiketleri.
- `design-system.md`: pastel kartlar, başlık sağda, iki sütun, 6. bölüm tablosu, eş anlam satırı, test modu, mobil.
- `translation.md`: yapısal çözümleme, bitişik zamirler, belirsizlik notu, metni düzeltmeme.

- [ ] **Step 5: Run the tests to verify they pass**

Run: `python -m unittest tests.test_skill_docs -v`
Expected: PASS

- [ ] **Step 6: Commit**

```bash
git add SKILL.md references/*.md tests/test_skill_docs.py
git commit -m "docs: add skill instructions and references"
```

---

### Task 11: Taze ajanla RED/GREEN doğrulaması

**Files:**
- Create: `validation/2026-11-12-arabic-lesson-panel-green.md` (skill kökünde)

- [ ] **Step 1: RED — skill olmadan taban çizgisi**

Taze bir general subagent'e yalnızca işaretli kısa bir Arapça metin ve “ders paneli hazırla” görevi ver. Skill'den söz etme. Skill'in görünmediği bir oturum/klasör kullan; aksi halde ajan skill'i kendiliğinden yükleyebilir. Şunları kaydet:

- Çeviriyi atladı mı?
- Anlam/hadis uydurdu mu?
- Harekeler eksik mi?
- Aynı örneği tekrarladı mı?
- Sorular tartışma sorusuna dönüştü mü?
- Kart düzeni tutarsız mı?

- [ ] **Step 2: GREEN — skill ile aynı görev**

Aynı metni bu kez `arabic-lesson-panel` skill'i ile taze bir subagent'e ver. Beklenen:

- Önce `research.md` özeti ve onay isteği.
- `approved: true` olmadan build yok.
- Build + `check.py` + `qa.js` çalışıyor.
- Kartlar, numaralar ve kalıp düzeni spec'e uyuyor.

- [ ] **Step 3: REFACTOR — kenar durumlar**

Şu senaryoları dene ve skill'de eksik kalan talimatı düzelt:

- `<mark>` yok → durmalı.
- Aynı satırda iki `<mark>` → iki kart, tek kaynak cümle.
- `أَنْ` almayan kalıp → olumsuz zorlanmamalı.
- Kaynak açılmıyor → dışarıda bırakmalı ve raporlamalı.
- Şüpheli hadis → koymamalı.
- Yerleşik zıt anlam yok → `ant` boş.
- Kalıba uymayan ikinci soru → soru çıkarılmalı.

- [ ] **Step 4: Raporu yaz ve commit et**

`validation/2026-11-12-arabic-lesson-panel-green.md` içinde RED bulguları, GREEN sonuçları, REFACTOR düzeltmeleri ve kalan riskler yazılır.

```bash
git add validation/2026-11-12-arabic-lesson-panel-green.md
git commit -m "test: validate skill with fresh agent scenarios"
```

---

## Self-Review Notları

- **Spec kapsamı:** Girdi kapısı Task 1/10; çeviri ve araştırma Task 10 referansları; şema Task 1; kart düzeni Task 2–4; tasarım Task 6; build/onay Task 5; QA Task 7/9; rapor ve devir Task 10/11.
- **Numaralandırma:** Task 2 ve Task 4 aynı `section_numbers` sözleşmesini kullanır; testler eksik bloklarda kaymayı doğrular.
- **Tip tutarlılığı:** `LessonError`, `build`, `check_lesson`, `render_page` imzaları tüm görevlerde aynıdır.
- **Review Focus:** Altı senaryonun her biri Task 1, 2, 3, 4 veya 7'de teste bağlanmıştır.
