# Kart şeması

`lessons/<slug>/<slug>.json`, panelin tek doğruluk kaynağıdır. `scripts/validate.py` bu
sözleşmeyi denetler; eksik/geçersiz alan varsa `build.py` HTML üretmez.

Kanonik çalışan örnek: `examples/mini.json` (fiil + kalıp + isim). Aşağıdaki kurallar
`docs/design.md` §9 ve §10.1 ile uyumludur.

## 1. Üst düzey yapı

```json
{
  "meta": { "...": "..." },
  "lines": [ { "n": 1, "ar": "…", "tr": "…" } ],
  "cards": [ { "...": "..." } ]
}
```

- `lines`: metnin satırları. `n` satır numarası, `ar` Arapça metin (`<mark>` korunur),
  `tr` Türkçe çeviri.
- `cards`: her `<mark>` için bir kart. `cards` sayısı, `lines` içindeki `<mark>` sayısına
  **eşit** olmalıdır.
- Her kartın `line` alanı var olan bir `lines[].n` değerini göstermelidir.

## 2. `meta`

| Alan | Zorunlu | Kural |
|---|---|---|
| `title` | evet | Dersin görünen başlığı |
| `slug` | evet | Klasör adıyla aynı; yalnızca `[a-z0-9-]` |
| `brandAr` | evet | Marka adı (Arapça), ör. `سالي` |
| `brandTr` | evet | Marka adı (Türkçe) |
| `lesson` | evet | Bölüm/alt başlık |
| `updated` | evet | `YYYY-MM-DD` |
| `sources` | hayır | Kaynak listesi |
| `notes` | hayır | Kısa notlar |

`meta.slug` öğrenme kaydında da kullanılır: `alp:<slug>:learned`. Slug'ı sonradan
değiştirmek öğrencilerin "Öğrendim" kaydını kaybettirir; ders başında netleştir.

## 3. `kind`

Her kartta zorunlu, dört değerden biri:

| `kind` | Anlam | 3. bölüm |
|---|---|---|
| `verb` | Fiil | `sarf` (Mazi — Muzari — Masdar) |
| `noun` | İsim / masdar | `sarf` |
| `adjective` | Sıfat | `sarf` |
| `pattern` | Kalıp ifade | `structure` |

`kind: "pattern"` ise **`sarf` yazılmaz**; `structure` kullanılır. Diğer üçünde `sarf`
tam 3 öğedir ve `structure` kullanılmaz.

## 4. Ortak kart alanları

| Alan | Zorunlu | Not |
|---|---|---|
| `num` | evet | 1..N sıralı ve benzersiz |
| `kind` | evet | Yukarıdaki dört değer |
| `word` | evet | Kart başlığı; tam harekeli |
| `short` | hayır | Kısa etiket |
| `badge` | hayır (önerilir) | Rozet metni, ör. `Fiil (III. Bab)` |
| `color` | hayır | Kart vurgu rengi, ör. `#7c3aed` |
| `line` | evet | Bağlı olduğu metin satırı |
| `sentence` | evet | `{ "ar": "...", "tr": "..." }`; kaynak cümle |
| `meaning` | evet | `{ "ar", "tr", "syn", "ant" }` |
| `note` | hayır (önerilir) | Kullanım notu |
| `examples` | evet | 2–4 örnek |
| `senses` | hayır | 2–6 (fiilde en fazla 7) |
| `extras` | hayır | En çok 3 |
| `info` | hayır | `{ "ar", "tr" }` nesnelerinden oluşan **dizi**; yalnızca gerçek TDK/etimoloji bilgisi |
| `questions` | evet | 1–2 soru |
| `allowUnvocalized` | hayır | Yalnızca özel ad istisnası; `true` ise hareke denetimi atlanır |

`word` ve `sarf` değerleri tam harekeli olmalıdır. Harekeler eksikse `validate.py` ve
`check.py` `harakat:` hatası verir. Özel adlar için `allowUnvocalized: true` kullanılabilir;
keyfî kullanma.

### `sentence`

Kaynak cümle, `lines` içindeki metnin aynısıdır ve `<mark>` vurgusunu korur. Aynı satırda
iki hedef varsa iki kart aynı `sentence` değerini paylaşabilir; bu tekrar sayılmaz.
`sentence.ar` ve `sentence.tr` boş olamaz.
Örnek/sözlük/ek kullanım cümleleri ise kaynak cümleyle **aynı olamaz**.

### `meaning`

```json
"meaning": {
  "ar": "A2–B1 sadeleştirilmiş Arapça tanım",
  "tr": "Türkçe karşılık",
  "syn": "eş anlam / eş anlam",
  "ant": ""
}
```

- `ar` ve `tr` zorunludur ve boş olamaz.
- `syn`: gerçek Arapça eş anlamlılar, `/` ile. Anahtar verilirse boş olamaz.
- `ant`: yalnızca yerleşik zıt anlam varsa. Yoksa **boş string** bırak; uydurma.
  Boşsa panelde "Zıt Anlam" satırı üretilmez.

### `examples`

Her örnek:

```json
{ "level": "A2", "ar": "...", "tr": "..." }
```

- `level`: `A2 | B1 | B2`.
- `ar` ve `tr` boş olamaz.
- 2–4 örnek; A2/B1/B2 dağılımı önerilir.
- Örnekler **metindeki anlamıyla** kurulur; yeni bir anlam iddiası taşımaz.
- Örnek cümle özgündür; metin cümlesi veya başka kartın cümlesi kullanılmaz.

### `senses`

```json
{
  "ar": "sadeleştirilmiş Arapça tanım",
  "tr": "Türkçe karşılık",
  "exampleAr": "tam harekeli özgün örnek",
  "exampleTr": "çeviri"
}
```

- 2–6 öğe (fiilde en fazla 7). Metindeki anlam ilk sırada.
- Tanım A2–B1 düzeyinde sadeleştirilir; sözlük cümlesi birebir kopyalanmaz.
- `ar`, `tr`, `exampleAr` ve `exampleTr` boş olamaz.
- `exampleAr` tam harekeli ve özgün olmalıdır.

### `extras`

```json
{ "tag": "ayet", "ar": "...", "tr": "...", "src": "Hadîd 57:27" }
```

- `tag`: `mecaz | basın | deyim | atasözü | ayet | hadis`.
- En çok 3 madde; `ar` ve `tr` boş olamaz.
- `ayet` ve `hadis` için `src` **zorunludur**.
- Deyim/atasözünde kaynak varsa `src` yazılır.
- Aynı anlam sözlük maddesinde ve mecaz maddesinde tekrarlanmaz; biri çıkarılır.

### `info`

`info` bir **dizi**dir; her öğe bir nesnedir ve `ar` ile `tr` alanlarını taşır:

```json
"info": [
  { "ar": "kelime", "tr": "Ek bilgi metni" },
  { "ar": "başka kelime", "tr": "İkinci ek bilgi" }
]
```

Yalnızca gerçek Türkçe karşılık/etimoloji varsa kullanılır; boş dizi bırakılabilir.
Görünen etiket **numarasız** "Ek Bilgi"dir ve Konuşma Soruları'ndan önce basılır.

### `questions`

```json
{ "level": "A2", "ar": "..." }
```

- 1–2 soru; `level`: `A2 | B1`; `ar` boş olamaz.
- Tercihen 2 (A2 + B1).
- Anında cevaplanabilir, kişisel ve hedef kelimeyi içeren sorular yaz.
- Kalıba uymayan veya mantık hatası olan ikinci soru **yazılmaz**; tek soru bırakılır.

## 5. Fiil / isim / sıfat kartı: `sarf`

```json
"sarf": [
  { "label": "Mazi", "value": "رَبَّى" },
  { "label": "Muzari", "value": "يُرَبِّي" },
  { "label": "Masdar", "value": "تَرْبِيَة" }
],
"root": "ر-ب-و",
"sarfNote": "II. bab; تَرْبِيَة masdarı."
```

- Tam **3 öğe**; her öğede `label` ve `value`.
- `value` tam harekeli olmalı.
- `root` fiilde zorunlu, isim/sıfatta varsa yazılır, kalıpta yoktur.
- `sarfNote` vezni/türü söyler (masdar, ism-i fâil, ism-i mef'ûl, sıfat).
  İsim ve sıfat kartlarında **zorunludur**; fiilde önerilir.

## 6. Kalıp kartı: `structure`

`kind: "pattern"` kartlarında 3. bölümün etiketi **Yapı**'dır ve içerik `structure`'dan gelir.

```json
"structure": {
  "positive": {
    "formula": ["مِنَ الْأَفْضَلِ", "أَنْ", "فِعْلٌ مُضَارِعٌ مَنْصُوبٌ"],
    "example": "مِنَ الْأَفْضَلِ أَنْ تَسْتَرِيحَ.",
    "tr": "Dinlenmen daha iyi olur."
  },
  "negative": {
    "formula": ["مِنَ الْأَفْضَلِ", "أَلَّا", "فِعْلٌ مُضَارِعٌ مَنْصُوبٌ"],
    "example": "مِنَ الْأَفْضَلِ أَلَّا تَتَأَخَّرَ.",
    "tr": "Gecikmemen daha iyi olur."
  },
  "note": "أَلَّا = أَنْ + لَا"
}
```

Kurallar:

- `structure.positive` **zorunlu**; `formula` boş olmayan liste, `example` ve `tr` dolu olmalı.
- `structure.negative` yalnızca olumsuz biçim doğalsa doldurulur. `أَنْ` alan kalıplarda
  olumlu ve olumsuz biçim **birlikte** verilir; `أَلَّا = أَنْ + لَا`.
- İki taraf da opsiyonel `label` (Türkçe başlık: `Olumlu`, `Olumsuz`, `YAPI`, …) ve
  `tag` (Arapça form: `أَنْ`, `أَلَّا`, veya boş) taşıyabilir. Verilmezse iki sütunda
  varsayılanlar `OLUMLU`/`أَنْ` ve `OLUMSUZ`/`أَلَّا`'dır. Başlık ve rozetler bu
  alanlardan **veri odaklı** üretilir; sabit kodlanmaz.
- `أَنْ` almayan veya olumsuzu doğal olmayan kalıpta (`عَلَى الرَّحْبِ وَالسَّعَةِ` gibi)
  `negative` zorlanmaz; yapı tek sütun kalır. Yalnız olumlu sütun ve `tag` yoksa başlık
  **`YAPI`** olur, Arapça form etiketi basılmaz ve kart başlığında form rozeti üretilmez.
- Her iki tarafta da `formula`, `example` ve **`tr`** bulunur. `tr` alanı boş bırakılamaz.
- `structure.note` opsiyoneldir; `أَلَّا = أَنْ + لَا` gibi kısa bir not taşır ve iki
  sütunun altında gösterilir.
- Kalıbın tamamı tek kelime gibi çekilmez. İçinde fiil yuvası varsa yalnızca o fiilin çekimi
  Kullanım Notu'nda gösterilir (`أَنْ أَنَامَ / تَنَامَ / نَنَامَ`).

### Kalıpta `harf.rows`

Kalıp kartında `harf` varsa `harf.rows` **zorunludur**:

```json
"harf": {
  "chips": ["مِنْ", "أَنْ", "أَلَّا"],
  "rows": [
    { "edat": "مِنْ", "role": "Harf-i cer; + mecrur isim", "example": "مِنَ الْأَفْضَلِ" },
    { "edat": "أَنْ", "role": "Masdar ve nasb edatı; + muzari", "example": "أَنْ تَأْخُذِي" },
    { "edat": "أَلَّا", "role": "أَنْ + لَا; olumsuz fiil yuvası", "example": "أَلَّا تَأْخُذِي" }
  ],
  "note": "أَلَّا = أَنْ + لَا"
}
```

- Her satırda `edat`, `role`, `example` bulunur.
- Kalıp kartında `rows` varsa 6. bölüm **yalnızca tablo** olarak basılır; `harf.chips`
  bu durumda gösterilmez.
- Fiil kartında `harf` opsiyoneldir. `rows` varsa tablo basılır; `rows` yoksa `chips` ve
  `note` basılır (tablo yoktur).
- `harf.note` varsa tablonun altında, tablo yoksa çiplerin altında gösterilir.
- Gerçek bir harf-i cer yoksa bölüm atlanır; boş `harf` nesnesi açılmaz.

### Kalıpta `examples.form`

Kalıp kartında örnekler olumlu/olumsuz ayrımını taşır:

```json
{ "level": "A2", "form": "negative", "ar": "...", "tr": "..." }
```

- `form`: `positive | negative`. Yalnızca kalıp kartlarında anlamlıdır; diğer kartlarda
  yazılmaz.
- 3. bölümdeki iki formülle 8. bölümdeki örnekler tutarlı olmalı: en az bir olumlu ve bir
  olumsuz örnek bulunmalı (olumsuz biçim doğal ise).
- 8. bölüm olumlu/olumsuz **iki sütun** olarak basılır: olumlu sağda, olumsuz solda.
  Sütun başlıkları 3. bölümle aynı `label`/`tag` kurallarını izler; non-`أَنْ` tek sütunda
  `OLUMLU`/`أَنْ` yerine `YAPI` kullanılır ve Arapça form etiketi basılmaz.

## 7. Numaralandırma sözleşmesi

Görünen numaralar içerikten bağımsız olarak şu sırayı izler:

1. Cümle
2. Kart Başlığı
3. Sarf / Yapı
4 & 5. Anlam ve Eş/Zıt Anlamlılar
6. Harf-i Cer
7. Kullanım Notu
8. Metindeki Anlamıyla Örnekler (A2–B2)
9. Arapça Sözlüklerde «X» Anlamları (varsa)
10. Ek Kullanımlar (varsa)
— Ek Bilgi (varsa, numarasız)
Son numara. Konuşma Soruları

Opsiyonel blok yoksa numara kayar; boş bölüm açılmaz. Örnek: `senses` ve `extras` yoksa
Konuşma Soruları 9. bölüm olur. Ek Bilgi her zaman numarasızdır ve sorulardan önce gelir.
Bu numaralar yalnızca **görünen bölüm etiketleridir** ve JSON'a yazılmaz; `render.py`
tarafından otomatik üretilir. JSON'da kartın kendi sırası için `card.num` zorunludur:
1..N sıralı ve benzersiz olmalıdır.

## 8. Sık hatalar ve hata kodları

Şema hatalarını `validate.py` üretir. `check.py` yalnızca `duplicate`, `anchor`, `todo`,
`harakat` ve `mark_count` kodlarını üretir. İkisi de hataları `kod: mesaj` biçiminde döner.

### Şema denetimi (`validate.py`)

| Hata | Mesaj kodu |
|---|---|
| `meta` zorunlu alanı veya slug geçersiz | `meta:` |
| `<mark>` sayısı ≠ kart sayısı | `mark_count:` |
| `lines` eksik/geçersiz | `lines:` |
| Kartın `line` değeri yok | `card_line:` |
| `num` 1..N değil | `card_num:` |
| `kind` geçersiz | `kind:` |
| `word` boş veya harekesiz | `word:` / `harakat:` |
| Fiilde `root` yok | `root:` |
| `sarf` 3 öğe değil | `sarf:` |
| Kalıpta `structure` eksik | `structure:` |
| Kalıpta `harf` var, `rows` yok | `structure:` |
| `meaning.ar` / `meaning.tr` boş | `meaning:` |
| `meaning.syn` verilmiş ama boş | `meaning:` |
| `examples` 2–4 dışında | `examples:` |
| Geçersiz `form` | `examples:` |
| Örnekte `ar` / `tr` boş | `examples:` |
| Sözlük maddesinde `ar` / `tr` / `exampleAr` / `exampleTr` boş | `senses:` |
| `questions` 0 veya 3+ | `questions:` |
| Soruda `ar` boş | `questions:` |
| `extras` 3'ten fazla | `extras:` |
| Ek kullanımda `ar` / `tr` boş | `extras:` |
| `ayet`/`hadis` için `src` yok | `extras:` |
| İsim/sıfatta `sarfNote` yok | `sarf:` |
| `sentence.ar` / `sentence.tr` boş | `sentence:` |
| Hiç `<mark>` veya hiç kart yok | `mark_count:` |
| `info` öğesinde `tr` boş | `info:` |

### İçerik denetimi (`check.py`)

| Hata | Mesaj kodu |
|---|---|
| Aynı normalize cümle iki yerde | `duplicate:` |
| Metin bağlantısının hedefi yok | `anchor:` |
| `TODO`, `TBD` veya `…` | `todo:` |
| Harekeli yazım yok | `harakat:` |
| `<mark>` sayısı ≠ kart sayısı | `mark_count:` |

## 9. Asgari iskelet

```json
{
  "meta": {
    "title": "Ders",
    "slug": "ders",
    "brandAr": "سالي",
    "brandTr": "Marka",
    "lesson": "1. Bölüm",
    "updated": "2026-11-12"
  },
  "lines": [{ "n": 1, "ar": "…<mark>كَلِمَة</mark>…", "tr": "…" }],
  "cards": [
    {
      "num": 1,
      "kind": "verb",
      "word": "كَلِمَة",
      "badge": "Fiil",
      "line": 1,
      "sentence": { "ar": "…<mark>كَلِمَة</mark>…", "tr": "…" },
      "sarf": [
        { "label": "Mazi", "value": "…" },
        { "label": "Muzari", "value": "…" },
        { "label": "Masdar", "value": "…" }
      ],
      "root": "…",
      "meaning": { "ar": "…", "tr": "…", "ant": "" },
      "note": "…",
      "examples": [
        { "level": "A2", "ar": "…", "tr": "…" },
        { "level": "B1", "ar": "…", "tr": "…" }
      ],
      "questions": [{ "level": "A2", "ar": "…" }]
    }
  ]
}
```

Bu iskelet **yer tutucudur**; gerçek derste `…` karakteri `check.py` tarafından `todo:`
hatası olarak yakalanır. Alanları gerçek, harekeli ve kaynaklı içerikle doldur.
