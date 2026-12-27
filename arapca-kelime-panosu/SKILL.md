---
name: arapca-kelime-panosu
description: Arapça Kelime Panosu — İşaretli Arapça metinden Türkçe konuşan A2–B2 öğrenciler için statik, interaktif kelime öğretim paneli (kelime kartları) üretir; animasyonlu ders sayfası üretmez ve arabic-lesson-page / savtuferda-lesson-page skill'lerinin yerine geçmez.
---

# Arapça Kelime Panosu

İşaretli bir Arapça metinden, tek dosyalık **statik interaktif kelime öğretim paneli** üretir.
Panel; kartlar, sözlük anlamları, örnekler, test modu ve metin bağlantılarından oluşur.
Animasyon, sahne, hareketli grafik veya video bu skill'in kapsamı dışındadır.

## Ne zaman kullanılır

Bu skill'i şu durumlarda kullan:

- Öğretmen, hedef kelimeleri `<mark>...</mark>` ile işaretlenmiş bir Arapça metin verdi.
- İstenen çıktı **statik panel / kelime kartları**: sınıfta sunum, bireysel tekrar ve yazdırma.
- Her hedef için sözlük anlamı, sarf/yapı, örnek, ek kullanım ve konuşma sorusu isteniyor.

Bu skill'i şu durumlarda kullanma:

- Animasyonlu, sahneli, zaman çizelgeli bir **ders sayfası** isteniyorsa.
- Ses/video üretimi isteniyorsa.
- Yalnızca çeviri isteniyorsa (kart/panel istenmiyorsa).

`arabic-lesson-page` ve `savtuferda-lesson-page` **animasyonlu ders sayfası** üretir. Bu skill
onların yerine geçmez, onları çağırmaz ve **onların dosyalarını değiştirmez**. İsim benzerliği
nedeniyle arama sırasında karışmaması için bu skill'in çıktısı her yerde "statik panel",
"kelime kartları" veya "öğretim paneli" olarak anılır.

## Girdi kapısı — `<mark>` zorunlu

1. Hedefler yalnızca `<mark>...</mark>` ile belirlenir. Her `<mark>` bir hedef kelime/ifadedir.
2. **`<mark>` yoksa dur.** Öğretmenden hedefleri işaretlemesini iste. Kendin kelime seçme,
   "muhtemelen şu kelimeler" diye tahmin etme.
3. Her hedef ifade metinde bir kez işaretlenmiş olmalıdır; aynı hedefi iki kez işaretleme.
4. Bir satırda birden fazla `<mark>` olabilir; bu durumda aynı satır iki karta bağlanır ve iki kart
   aynı `line` / `sentence` değerini paylaşır. Bu bir tekrar hatası değildir.
5. İşaret sayısı ile kart sayısı eşit olmalıdır. İşaretsiz hedef veya kartı olmayan `<mark>`
   varsa build açık hata verir; eksik işaret/kart varsa **dur ve düzelt**, build'i zorlama.
6. `[[...]]` gibi başka bir işaretleme biçimi gelirse otomatik dönüştürme yapma; öğretmenden
   `<mark>` biçiminde vermesini iste. Bu hattın sözleşmesi `<mark>`'tır.

## İş akışı

1. **Girdi kapısı:** işaretleri çıkar, satırları numaralandır (`lines[].n`).
2. **Çeviri:** her satırı önce yapısal olarak çöz, sonra doğal Türkçeye aktar
   (`references/translation.md`).
3. **Araştırma:** her hedef için kök/sarf, sözlük anlamları, deyim/atasözü, basın, ayet/hadis,
   TDK ve harf-i cer bilgisini topla (`references/research-protocol.md`).
4. **Araştırma kapısı:** `research.md` özetini öğretmene sun. Öğretmen açıkça onayladığında
   dosyanın başına `approved: true` satırını **sen ekle**. Onay yoksa build çalışmaz.
5. **Kart verisi:** `lessons/<slug>/<slug>.json` dosyasını şemaya göre yaz
   (`references/card-schema.md`). Metindeki anlam ilk sırada olsun.
6. **Build:** JSON + gömülü CSS/JS → tek HTML.
7. **Statik kontrol:** `check.py` ile yapı, tekrar, hareke, çapa ve işaret sayısını denetle.
8. **QA:** `qa.js` ile masaüstü/mobil taşma, konsol hatası ve etkileşimleri denetle.
9. **Rapor:** kart/satır sayısı, kaynaklar, doğrulanamayanlar, dışarıda bırakılanlar ve şüpheli
   noktaları yaz. Animasyon isteniyorsa devir notunu ekle.

## Araştırma kapısı — `approved: true`

`build.py`, JSON'un yanındaki onay dosyasını arar:

- Önce kanonik yol: `lessons/<slug>/research.md`
- Yoksa örnek düzen: `<stem>-research.md` (ör. `examples/mini.json` → `examples/mini-research.md`)

Dosyanın **ilk beş anlamlı satırından** birinde tam olarak `approved: true` satırı yoksa build HTML üretmez
ve `approval: ... başında 'approved: true' satırı yok` hatası verir. Kapı atlanmaz; "öğretmen
devam dedi" diye satır eklememek de hatadır. Öğretmen onayladığında satırı ekle, sonra build et.

## Kart verisi ve numaralandırma

Tam şema ve alan kuralları: `references/card-schema.md`. Özet sözleşme:

- `meta.slug` zorunludur; klasör adıyla aynı olmalı ve yalnızca `[a-z0-9-]` içermelidir.
  Öğrenme kaydı `alp:<slug>:learned` anahtarını kullanır.
- `kind`: `verb | noun | adjective | pattern`.
- `verb` / `noun` / `adjective` kartlarında `sarf` **tam 3 öğe** (Mazi — Muzari — Masdar) ve
  `root` (fiilde zorunlu).
- `pattern` kartlarında `sarf` yazılmaz; yerine `structure` kullanılır. `structure.positive`
  zorunlu, `structure.negative` olumsuz biçim doğalsa doldurulur; her iki tarafta `formula`,
  `example` ve `tr` bulunur. `أَلَّا = أَنْ + لَا`.
- `meaning.ant` yalnızca yerleşik zıt anlam varsa doldurulur; yoksa boş bırakılır, uydurulmaz.
  Boşsa "Zıt Anlam" satırı üretilmez.
- `examples`: 2–4 örnek, A2/B1/B2 dağılımı; kalıpta `form: positive | negative`.
- `questions`: 1–2 soru (A2 + B1). Kalıba uymayan veya mantık hatası olan ikinci soru yazılmaz.
- `extras`: en çok 3; etiketler `mecaz`, `basın`, `deyim`, `atasözü`, `ayet`, `hadis`.
  `ayet` / `hadis` için `src` zorunludur.
- Görünen numaralar: 1 Cümle, 2 Başlık, 3 Sarf/Yapı, 4 & 5 Anlam, 6 Harf-i Cer,
  7 Kullanım Notu, 8 Örnekler, 9 Sözlük, 10 Ek Kullanımlar, Ek Bilgi (numarasız), Konuşma
  Soruları (son numara). Opsiyonel blok yoksa numara kayar; boş bölüm açılmaz.

Kart başlığı sağa yaslanır; başlığın altında kısa anlam tekrarı yapılmaz. Anlam yalnızca 4 & 5'te
verilir. Ayrıntılar: `references/design-system.md`.

## Komutlar

Komutlar skill kökünden çalıştırılır. Çıktı yolları örnek olarak `<slug>` ve `<Ders>` ile
gösterilmiştir; gerçek ders adını kullan. `lessons/...` yolları skill köküne görelidir; ders
başka bir klasördeyse JSON ve çıktı HTML için **mutlak yol** ver.

```bash
# 1) Build: JSON + assets/panel.css + assets/panel.js -> tek HTML
python scripts/build.py lessons/<slug>/<slug>.json "lessons/<slug>/<Ders>-Ogretim-Paneli.html"

# Başarıda çıktı yolunu yazar; hata varsa "hata: ..." yazar, çıkış kodu 1'dir ve dosya yazılmaz.

# 2) Statik kontrol: yapı, tekrar, hareke, TODO, çapa, işaret sayısı
python scripts/check.py lessons/<slug>/<slug>.json "lessons/<slug>/<Ders>-Ogretim-Paneli.html"

# Başarıda "OK" yazar. Hata varsa her satır "kod: mesaj" biçiminde stderr'e gider.

# 3) Tarayıcı QA: masaüstü/mobil taşma, konsol, arama, filtre, test modu, TTS, yazdırma
node scripts/qa.js "lessons/<slug>/<Ders>-Ogretim-Paneli.html" lessons/<slug>/qa

# Başarıda "OK: no errors, no overflow. Screenshots in ..." yazar.
# Playwright yoksa kurulum yönergesini yazar ve çıkış kodu 2 olur.
```

Playwright kurulumu: `package.json`, `playwright` paketini **devDependency** olarak taşır.
`qa.js` paketi sırasıyla **skill kökü → çalışma dizini → `SAVTUFERDA_SKILL_ROOT`** altındaki
`node_modules` içinde arar. Kurulum gerekirse:

```bash
npm i -D playwright && npx playwright install chromium
```

Örnek ders üzerinde doğrulama:

```bash
python scripts/build.py examples/mini.json examples/mini.html
python scripts/check.py examples/mini.json examples/mini.html
node scripts/qa.js examples/mini.html qa
```

Test paketi (Python tarafı üçüncü parti paket kullanmaz):

```bash
python -m unittest discover -s tests -v
```

## Durma noktaları

Şu durumlarda **üretimi durdur** ve öğretmene sor; tahminle doldurma:

- Metinde `<mark>` yok veya işaret–kart uyuşmazlığı var.
- Kaynak doğrulanamıyor (sözlük maddesi açılmıyor, basın linki yok, kaynak belirsiz).
- Hadis şüpheli: sened/kitap/numara kesin değilse hadisi **koyma**.
- Ayet/hadis metni veya referansı (sure:ayet / kitap:numara) kesin değilse koyma.
- Harekeli yazım eksik veya tutarsız (özel adlar istisna).
- Yerleşik zıt anlam yok; `ant` uydurulacaksa dur, boş bırak.
- Deyim/atasözü gerçekten kullanılan ve kaynaklı değilse ekleme.
- Öğretmenin metninde yazım şüphesi var; metni "düzeltme", raporda belirt.
- `research.md` onaylanmadı; `approved: true` satırı yok.
- Animasyon isteniyor; bu skill'in kapsamı dışında, devret.

## Çıktılar

| Yol | İçerik |
|---|---|
| `lessons/<slug>/<slug>.json` | Kart verisi (tek doğruluk kaynağı) |
| `lessons/<slug>/research.md` | Kaynaklı araştırma fişi; başında `approved: true` |
| `lessons/<slug>/<Ders>-Ogretim-Paneli.html` | Tek dosyalık panel; CSS/JS gömülü |
| `lessons/<slug>/qa/` | QA ekran görüntüleri (varsa) |

HTML tek dosyadır; Google Fonts dışında dış kaynak içermez. Arayüz Türkçedir; Arapça metinler
`lang="ar" dir="rtl"` ile işaretlenir. `meta.slug` klasör adıyla aynı olmalıdır.

## Devir — animasyon istenirse

Bu skill **statik panelde biter**; animasyonlu sayfaya dönüştürücü yoktur.

- Animasyon, sahne veya hareketli anlatım isteniyorsa işi `savtuferda-lesson-page` skill'ine
  devret.
- Devrederken yalnızca kaynak veriyi bırak: `lessons/<slug>/<slug>.json` ve
  `lessons/<slug>/research.md`.
- `savtuferda-lesson-page` skill'ini **değiştirme**; kendi şemasını ve akışını kullanır.
  Bu skill'in şeması (`translit`, `levels`, `gist`, `mg` yok) animasyon şeması değildir.
- `arabic-lesson-page` de animasyonlu sayfa üretir; aynı şekilde ona dokunulmaz.

## Rapor

Her ders sonunda kısa rapor yaz:

- Kart sayısı ve satır sayısı; işaret–kart eşleşmesi.
- Kullanılan kaynaklar (almaany, TDK, basın, ayet/hadis referansları).
- Doğrulanamayan veya dışarıda bırakılan bilgiler ve nedeni.
- Şüpheli yazım/noktalama ve öğretmene sorulacak noktalar.
- Build / `check.py` / `qa.js` sonuçları.
