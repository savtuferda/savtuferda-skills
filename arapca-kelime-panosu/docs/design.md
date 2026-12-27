# Tasarım: `arabic-lesson-panel` skill'i

Tarih: 2026-11-11 · Durum: onay bekliyor

## 1. Amaç

İşaretli bir Arapça metinden, Türkçe konuşan A2–B2 öğrenciler için **statik, interaktif kelime öğretim paneli** üreten bir skill.

Skill; çeviriyi, sözlük araştırmasını, kart içeriğini ve tek dosyalık HTML üretimini kapsar. **Animasyonlu ders sayfası bu skill'in dışındadır**; o aşamada mevcut `savtuferda-lesson-page` skill'ine devredilir ve o skill değiştirilmez.

## 2. Kullanıcı ve bağlam

- **Öğretmen:** hedef kelimeleri `<mark>` ile işaretlenmiş Arapça metni verir. Kelime seçmez, anlam araştırmaz, çeviri yazmaz.
- **Ajan:** çeviriyi yapar; her kelimeyi araştırır; kart verisini ve HTML'i üretir.
- **Öğrenci:** Türkçe konuşan, A2–B2 Arapça öğrencisi. Sayfa sınıfta sunum, bireysel tekrar ve yazdırma için kullanılır.

## 2.1 Mevcut skill'lerle ilişki

- `arabic-lesson-page` ve `savtuferda-lesson-page` **animasyonlu** ders sayfasını üretir. Bu skill onların yerine geçmez ve onları değiştirmez.
- Bu skill **statik interaktif panel** üretir; animasyon, sahne, hareketli grafik yoktur.
- İsim ve açıklama, arama sırasında karışmaması için "panel / kelime kartları / statik" vurgusuyla ayrılır.
- Animasyon istenirse ayrı bir adımda mevcut skill çağrılır; bu skill yalnızca kaynak veriyi ve paneli bırakır.

## 3. Hedefler

1. İşaretli metindeki her hedef için **eksiksiz, tutarlı ve kaynaklı** kart üretmek.
2. Aynı formatı korumak: 10 bölümlü kart + araya yerleşen sözlük anlamları bloğu.
3. Ajanın araştırmayı **uydurmadan** yapmasını sağlamak; kaynağı doğrulanamayan bilgiyi dışarıda bırakmak.
4. Tekrar eden anlam/cümleleri otomatik ve manuel kontrollerle temizlemek.
5. Tek dosyalık, çevrimdışı açılabilen (fontlar hariç) HTML üretmek.
6. Animasyon skill'ine temiz veri devretmek.

## 4. Hedef olmayanlar

- Hedef kelime seçmek (girdi kapısı).
- Animasyonlu sayfa üretmek (devir).
- Ses/video üretmek.
- Uzun telifli metin kopyalamak.
- Kaynaksız ayet/hadis/deyim uydurmak.
- Öğretmenin metnini "düzeltmek" (şüphe varsa raporlanır, metin değiştirilmez).

## 5. Başarısızlık tanımı (anti-goals)

Sayfa teknik olarak açılsa bile şunlar varsa iş başarısızdır:

- Anlamlar veya ayet/hadis yanlış/uydurma.
- Aynı anlam sözlükte, örnekte ve mecazda tekrarlanmış.
- Harekeler eksik veya tutarsız.
- Kartlar farklı düzenlerde; çapa/numaralandırma bozuk.
- Sorular sınıfta anında cevaplanamıyor; öğrenciyi konuşturmuyor.
- Metindeki bir işaret kart bulamıyor veya kart metinde bir karşılık bulamıyor.

## 6. Yaklaşım

Üç yol değerlendirildi:

| Yol | Ne yapar | Sorun |
|---|---|---|
| A | Ajan HTML'i her seferinde elle yazar | 27 kartta tutarsızlık, eksik çapa, tekrar riski yüksek |
| **B (seçildi)** | Ajan JSON veri üretir; Python üretici HTML'e çevirir | Veri şeması öğrenilir; karşılığında tutarlılık ve test edilebilirlik |
| C | HTML şablonundaki boşlukları doldurur | Yapı bozulmaları, tekrar blokları elle kontrol |

B seçildi: bugün çalışan üreticiyi yeniden kullanır, tasarımı tek yerde tutar, otomatik kontrole izin verir.

## 7. Ajan iş akışı

### Adım 1 — Girdi kapısı
- `<mark>` hedeflerini çıkar; satırları numaralandır.
- İşaret yoksa **dur** ve öğretmenden işaretleme iste.
- Her işaretin metinde tam olarak bir kez geçtiğini doğrula.

### Adım 2 — Çeviri
- Her satırı önce anlamsal olarak çöz: özne, nesne, bitişik zamirler (`ـهُ`, `ـهَا`, `ـنِي`), olumsuzluk, şart.
- Doğal Türkçe çeviriyi yaz.
- Belirsizlik varsa not düş; uydurma.

### Adım 3 — Kelime araştırması
Her hedef için:
1. Kök ve sarf: mazi, muzari, masdar; metindeki biçim.
2. `almaany.com` → **Arapça-Arapça** sekmesi. Yaygın **3–6** anlam (fiillerde en fazla 7). Metindeki anlam ilk sırada.
3. Her anlam: sadeleştirilmiş Arapça tanım (A2–B1) + Türkçe karşılık + tam harekeli özgün örnek + çeviri.
4. Deyim/atasözü: Arapça kaynaklardan; yalnızca yerleşmiş olanlar; tam cümle.
5. Basın: güvenilir haber siteleri (Al Jazeera, BBC Arabic, Al Arabiya, Reuters Arabic, DW Arabic, Sky News Arabia). Kısa alıntı + kaynak veya kaynağa dayalı özgün cümle; uzun kopya yok.
6. Ayet/hadis: seçilen anlamlardan biriyle örtüşüyorsa. Metindeki kelimenin aynısı şart değil; aynı kökten türev olabilir. **Sure:ayet** / **kitap:numara** yoksa veya emin değilsek koyma.
7. Türkçe kullanım: TDK'de yerleşmiş karşılık/etimoloji varsa "Ek Bilgi".
8. Eş/zıt anlam: gerçek Arapça karşılıklar.
9. Harf-i cer: aldığı edatlar + kısa örnek.
10. Kullanım notu: metne özgü tek kısa not.
11. Sorular: tam 2 (A2 + B1); anında cevaplanabilir; kişisel; hedef kelimeyi içerir.

**Araştırma kapısı (makinece zorunlu):** Ajan, kartları yazmadan önce `research.md` özetini öğretmene sunar (kelime → seçilen anlamlar → kaynaklar → ayet/hadis → basın/deyim). Öğretmen açıkça onayladığında ajan `research.md` başına `approved: true` satırını ekler. **Bu satır yoksa `build` komutu HTML üretmez.** Öğretmen "devam" derse de aynı satır eklenir; kapı atlanmaz.

### Adım 4 — Kart verisi
- 10 bölümlü düzeni kur.
- Tekrar temizliği: aynı cümle sözlük/örnek/mecaz arasında geçmez; aynı anlam iki kez yazılmaz.
- Her kartın metin satırına bağını (`line`) kaydet.

### Adım 5 — Üretim
- JSON → Python üretici → tek HTML.
- Üretici; eksik alan, harekeli olmayan kelime, hatalı kök, eksik çapa, `TODO`, kaynaksız ayet/hadis varsa **derlemez**.

### Adım 6 — Kalite kontrolü
- Kart sayısı = işaret sayısı; her kart bir satıra bağlı.
- Aynı cümle tekrarı yok (normalize karşılaştırma).
- Harekeler tam.
- Ayet/hadis kaynakları tam.
- Masaüstü + mobil: taşma, konsol hatası yok.
- Arama, seviye filtresi, test modu, "Öğrendim", sesli okuma, daraltma, yazdırma çalışıyor.
- Sorular "anında cevap" testini geçiyor.

### Adım 7 — Rapor
- Kart/satır sayısı, kullanılan kaynaklar, doğrulanamayanlar, dışarıda bırakılanlar, şüpheli noktalar.

### Adım 8 — Devir
- Animasyon istenirse aynı veri `savtuferda-lesson-page` skill'ine devredilir; o skill'e dokunulmaz.

## 8. Girdi / çıktı sözleşmesi

**Girdi**
- `metin.html` veya `metin.md`: hedefler `<mark>...</mark>` (veya `[[...]]`) ile.
- İsteğe bağlı: ders adı, bölüm, marka adı, öğretmen notları.

**Çıktı**
- `lessons/<slug>/<slug>.json` — kart verisi.
- `lessons/<slug>/research.md` — kaynaklı araştırma fişi; başında `approved: true` yoksa build çalışmaz.
- `lessons/<slug>/<Ders>-Ogretim-Paneli.html` — tek dosyalık sayfa.
- `lessons/<slug>/qa/` — ekran görüntüleri (varsa).

## 9. Veri şeması (özet)

```json
{
  "meta": {
    "title": "Küçük Prenses — 1. Bölüm",
    "slug": "kucuk-prenses",
    "brandAr": "سالي",
    "brandTr": "Küçük Prenses · Sali",
    "lesson": "1. Bölüm · Okula Varış",
    "updated": "2026-11-11",
    "sources": ["..."],
    "notes": ["..."]
  },
  "lines": [
    {"n": 1, "ar": "…<mark>رُبِّيَتِ</mark>…", "tr": "…"}
  ],
  "cards": [
    {
      "num": 1,
      "word": "رُبِّيَتِ",
      "short": "رُبِّيَتْ",
      "badge": "Fiil (II. bab)",
      "color": "#2563eb",
      "line": 1,
      "sentence": {"ar": "…", "tr": "…"},
      "sarf": [
        {"label": "Mazi", "value": "رَبَّى"},
        {"label": "Muzari", "value": "يُرَبِّي"},
        {"label": "Masdar", "value": "تَرْبِيَة"}
      ],
      "root": "ر-ب-و",
      "sarfNote": "II. bab; تَرْبِيَة masdarı.",
      "meaning": {
        "ar": "…", "tr": "…",
        "syn": "نَشَّأَ / نَمَّى",
        "ant": "أَهْمَلَ / أَضَاعَ"
      },
      "harf": {"chips": ["عَلَى", "فِي"], "note": "…"},
      "note": "…",
      "examples": [
        {"level": "A2", "ar": "…", "tr": "…"},
        {"level": "B1", "ar": "…", "tr": "…"},
        {"level": "B2", "ar": "…", "tr": "…"}
      ],
      "senses": [
        {"ar": "…", "tr": "…", "exampleAr": "…", "exampleTr": "…"}
      ],
      "extras": [
        {"tag": "mecaz", "ar": "…", "tr": "…", "src": ""},
        {"tag": "atasözü", "ar": "…", "tr": "…", "src": "…"},
        {"tag": "ayet", "ar": "…", "tr": "…", "src": "İsrâ 17:24"}
      ],
      "info": [{"tr": "…", "ar": "…"}],
      "questions": [
        {"level": "A2", "ar": "…"},
        {"level": "B1", "ar": "…"}
      ]
    }
  ]
}
```

Kurallar:
- Bu şema **panel skill'inin sözleşmesidir**; `savtuferda-lesson-page` şeması ayrıdır. `translit`, `levels`, `gist`, `mg` bu şemada yoktur; animasyon skill'i kendi alanlarını kendi akışında doldurur.
- `kind`: `verb | noun | adjective | pattern`; her kartta zorunlu.
- `meta.slug`: klasör adıyla aynı, `[a-z0-9-]`; öğrenme kaydı `alp:<slug>:learned`.
- `sarf`: `kind` fiil/isim/sıfat ise 3 öğe; `kind: "pattern"` ise `sarf` yerine `structure` kullanılır.
- `structure`: `kind: "pattern"` ise zorunlu. `positive` ve `negative` formülleri, örnekleri ve Türkçe çevirileri (`tr`) taşır; kalıp olumsuz kurulamıyorsa `negative` boş bırakılır. `note` opsiyonel. `positive`/`negative` içinde opsiyonel `label` (Türkçe başlık) ve `tag` (Arapça form) bulunur; verilmezse renderer yalnızca `أَنْ`/`أَلَّا` formlarında `Olumlu`/`Olumsuz` varsayılanını kullanır, diğer kalıplarda başlık `YAPI` olur ve form rozeti basılmaz.
- `root` fiillerde zorunlu; isim/sıfatta varsa; kalıp ifadelerde yok.
- `examples` en az 2, en çok 4; A2/B1/B2 dağılımı.
- `senses` 2–6 (fiillerde en çok 7).
- `questions` tercihen 2 (A2 + B1). İkinci soru kalıbın/kelimenin doğal kullanımına uymuyorsa tek soru bırakılır; zorlama veya mantık hatası olan soru yazılmaz.
- `extras` en çok 3; etiketler: `mecaz`, `basın`, `deyim`, `atasözü`, `ayet`, `hadis`. `ayet`/`hadis` için `src` zorunlu; deyim/atasözünde kaynak varsa yazılır.
- `info` yalnızca gerçek Türkçe karşılık/etimoloji varsa.
- `meaning.ant`: yerleşik zıt anlam/kalıp yoksa boş bırakılır; uydurulmaz.
- `harf.rows`: kalıp kartında `harf` varsa zorunlu; her satırda `edat`, `role`, `example`. Fiil kartında opsiyonel; varsa tablo olarak basılır.

**Kalıp kartı ek alanları**

```json
{
  "num": 14,
  "kind": "pattern",
  "word": "مِنَ الْأَفْضَلِ أَنْ / أَلَّا",
  "badge": "Kalıp İfade · Tavsiye",
  "sentence": {"ar": "…", "tr": "…"},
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
  },
  "meaning": {"ar": "…", "tr": "…", "syn": "…", "ant": ""},
  "harf": {
    "chips": ["مِنْ", "أَنْ", "أَلَّا"],
    "rows": [
      {"edat": "مِنْ", "role": "Harf-i cer; + mecrur isim", "example": "مِنَ الْأَفْضَلِ"},
      {"edat": "أَنْ", "role": "Masdar ve nasb edatı; + muzari", "example": "أَنْ تَأْخُذِي"},
      {"edat": "أَلَّا", "role": "أَنْ + لَا; olumsuz fiil yuvası", "example": "أَلَّا تَأْخُذِي"}
    ],
    "note": "…"
  },
  "note": "…",
  "examples": [
    {"level": "A2", "form": "positive", "ar": "…", "tr": "…"},
    {"level": "A2", "form": "negative", "ar": "…", "tr": "…"}
  ],
  "questions": [{"level": "A2", "ar": "…"}, {"level": "B1", "ar": "…"}]
}
```

## 10. Kart düzeni

Görünen etiketler, referans dosyadaki (`küçük-prenses-öğretim-paneli.html`) gibidir:

1. Cümle
2. Kart başlığı + rozet
3. Sarf / Yapı (fiilde Mazi — Muzari — Masdar; kalıpta olumlu/olumsuz yapı)
4 & 5. Anlam + eş/zıt
6. Harf-i cer
7. Kullanım notu
8. **Metindeki Anlamıyla Örnekler (A2–B2)**
9. Arapça Sözlüklerde «X» Fiilinin/Kelimesinin Anlamları (varsa)
10. Ek Kullanımlar (Mecaz · Basın · Deyim · Atasözü · Ayet · Hadis)
— **Ek Bilgi** (varsa, numarasız)
11. Konuşma soruları

Notlar:
- 8. bölüm **aynı anlamın** farklı örnekleridir; başlık bunu söyler.
- Sözlük bloğu olmayan kartlarda 9 numarası ek kullanımlara geçer; konuşma soruları bir sonraki numarayı alır.
- **Ek Kullanımlar:** mecaz, basın, deyim, atasözü, ayet, hadis. Her kartta 1–3 madde; zorunlu değil. Ayet/hadis yalnızca seçilen bir anlamla örtüşüyorsa ve kaynağı kesinse; atasözü yalnızca hedef fiil/kökle kurulmuş ve gerçekten kullanılan bir atasözüyse.

### 10.1 Fiil dışı kartlar: kalıp ifade, isim, sıfat

Karttaki hedef fiil değilse şu kurallar uygulanır. Somut örnek: `docs/ornek-kart-kalip-ifade.html` (`مِنَ الْأَفْضَلِ أَنْ / أَلَّا`, Sefiller 1. bölüm 14. kart).

**Ortak**
- Rozet türü söyler: `Kalıp ifade`, `İsim / Masdar`, `Sıfat`, `Bağlaç / Edat`.
- **Kart başlığı sağa yaslanır;** rozet solda kalır.
- **Anlam yalnızca 4&5'te verilir.** Başlığın altında kısa anlam tekrarı yapılmaz; aynı anlam ikinci bir kutuda yeniden yazılmaz.
- Anlam, kelimenin **metindeki tek kullanımı** üzerinden verilir; sözlükteki bütün anlamlar taranmaz.
- 8. bölümdeki örnekler yine metindeki anlamla kurulur.
- Başlık hedefin metindeki biçimidir; kök fiil parantezde verilebilir: `عِنَايَة (عَنَى / يَعْنِي)`.
- Yerleşik zıt anlam/kalıp yoksa `ant` boş bırakılır; uydurulmaz.

**3. Sarf / Yapı**
- **İsim / masdar / sıfat:** üç satırda kök fiilin `Mazi — Muzari — Masdar` biçimi verilir. `sarfNote`; kelimenin masdar, ism-i fâil, ism-i mef'ûl veya sıfat olduğunu ve veznini söyler.
- **Kalıp ifade:** bölümün etiketi `3. Yapı` olur; `structure` alanından üretilir. Çekim olmadığı için kalıbın çekirdeği ve fiil yuvası gösterilir.
  - **Parçalı kalıp:** kalıbı oluşturan parçalar görevleriyle: `عَلَى` (Harf-i Cer) — `الرَّحْب` (İsim) — `السَّعَة` (İsim).
  - **Fiil çekirdekli kalıp:** çekirdek fiilin ailesi: `فَضَلَ / يَفْضُلُ` (Fiil) — `أَفْضَل` (İsm-i Tafdîl) — `فَضْل / فَضِيلَة` (Masdar).
  - **أَنْ / أَلَّا alan kalıp:** `structure.positive` ve `structure.negative` iki formül olarak verilir; tabloda yan yana gösterilir.
- Kalıbın tamamı tek kelime gibi çekilmez. İçinde fiil yuvası varsa yalnızca o fiilin çekimi Kullanım Notu'nda gösterilir: `أَنْ أَنَامَ / تَنَامَ / نَنَامَ`.

**Olumlu / olumsuz (أَنْ / أَلَّا)**
- `أَنْ` alan kalıplarda olumlu ve olumsuz biçim **birlikte** gösterilir: `مِنَ الْأَفْضَلِ أَنْ تَفْعَلَ` / `مِنَ الْأَفْضَلِ أَلَّا تَفْعَلَ`.
- `أَلَّا = أَنْ + لَا`; ikisinden sonra da fiil muzari mansub olur.
- 3. bölümde iki formül, 8. bölümde en az birer olumlu ve olumsuz örnek bulunur.
- Kalıp `أَنْ` almıyorsa veya olumsuzu doğal değilse zorla ikinci biçim uydurulmaz.

**Görsel düzen**
- **3. Yapı** ve **8. Örnekler** olumlu/olumsuz **iki sütun** olarak verilir; olumlu sütun **sağda**, olumsuz sütun solda; yeşil/kırmızı üst şerit kullanılır. Mobilde alt alta düşer.
- **6. Harf-i Cer ve Edatlar** mini tablodur: `Edat | Görevi | Örnek`; tablo RTL akışında sağa yaslanır.
- **Eş anlam** etiket–değer satırıdır: etiket solda, Arapça karşılık sağda.
- Kart başlığının altında iki form rozeti bulunur: solda `Olumsuz أَلَّا`, sağda `Olumlu أَنْ`.

**6. Harf-i Cer**
- Kalıbın içindeki edat ve aldığı tamamlayıcı açıklanır.
- Harf-i cer yoksa veya söylenecek gerçek bir şey yoksa bölüm **atlanır**; boş bölüm açılmaz. Numaralar otomatik kayar.

**7. Kullanım Notu**
- Kalıbın hangi durumda kullanıldığı, varsa eşdeğer biçimi (`بِالْإِضَافَةِ إِلَى` / `بِالْإِضَافَةِ لِـ`) ve kelime kelime anlamı burada verilir.
- Kalıp ile deyim karıştırılmaz: kalıp günlük dilde kurulan yapıdır; deyim/atasözü anlamı kalıplaşmış ifadedir.

**9–10. Sözlük ve Ek Kullanımlar**
- Kalıp ifadede ayet/hadis yalnızca kalıbın kendisi veya aynı kök geçiyorsa ve anlam örtüşüyorsa eklenir.
- Basın örneği kalıbın gerçek haber dilindeki kullanımını gösterir.
- Atasözü, kalıbın değil hedef fiilin/kökün atasözüdür; uygun değilse eklenmez.

## 11. Araştırma protokolü

- **Anlam kaynağı:** almaany Arapça-Arapça; doğrulama için Lisânü'l-Arab / el-Mu'cemü'l-Vasît.
- **Seçim:** en yaygın 3–6; metindeki anlam ilk.
- **Tanım:** A2–B1 sadeleştirme; sözlük cümlesi birebir kopyalanmaz.
- **Örnek:** özgün; tam harekeli; doğal eşdizim.
- **Deyim:** kalıplaşmış kısa ifade; tam cümle içinde; yalnızca gerçekten kullanılan; kaynak notu.
- **Atasözü:** tam cümlelik, genel yargı bildiren Arap atasözü. Yalnızca güvenilir Arap atasözü derlemesinde kayıtlıysa ve hedef fiil/köküyle kurulmuşsa eklenir. Türkçe çevirisi verilir; kaynak varsa yazılır. Türkçe bir atasözünü Arapçaya çevirip “Arap atasözü” diye yazmak yasak.
- **Basın:** güvenilir kaynak; uzun kopya yok; kaynak notu.
- **Ayet/hadis:** anlam örtüşmesi + kesin metin + referans; yoksa yok.
- **Türkçe:** TDK; yalnızca yerleşmişse.
- **Kayıt:** her kelime için `research.md`'de link/kaynak ve seçim gerekçesi.

## 12. Çeviri protokolü

- Önce yapısal çözümleme (özne/nesne/zamir/olumsuzluk), sonra Türkçe.
- Şüpheli yerlerde `parse` notu; çeviri uydurulmaz.
- Metin öğretmenin verdiği hâliyle korunur; yazım şüphesi raporda belirtilir.

## 13. Tekrar ve kalite kuralları

- Aynı normalize cümle iki blokta/iki kartta geçmez.
- **Kaynak cümle bloğu bu kuralın dışındadır:** aynı metin satırında iki işaret varsa iki kart aynı `line` ve `sentence` değerini paylaşabilir. Tekrar kontrolü sözlük/örnek/mecaz/basın cümlelerinde yapılır.
- Aynı anlam iki kez yazılmaz; sözlük maddesi ile mecaz maddesi çakışıyorsa biri çıkarılır.
- Her örnek özgün; metin cümlesi örnek olarak kullanılmaz.
- Harekeler tam; özel adlar istisna.
- Çapa/numara otomatik üretilir; elle yazılmaz.

## 14. Tasarım sistemi ve etkileşim

Mevcut dosyadaki tasarım korunur:
- Açık tema, pastel kartlar, renkli üst şerit.
- Sağa yaslı eş/zıt ve harf-i cer.
- Test modu (Türkçeyi gizle + "Cevabı Göster").
- "Öğrendim" ve ilerleme çubuğu (localStorage).
- Arama (Arapça/Türkçe), seviye filtresi.
- Sesli okuma (tarayıcı speechSynthesis, `ar-SA`).
- Kart daraltma, yazdırma.
- Alt metin tablosunda tıklanabilir vurgular.
- Mobil uyum.

## 15. Skill dosya yapısı

```
arabic-lesson-panel/
  SKILL.md
  scripts/build.py          # JSON + assets -> tek HTML
  scripts/check.py          # yapı/tekrar/hareke/kaynak kontrolü
  assets/panel.css
  assets/panel.js
  examples/mini.json        # 2-3 kartlık çalışan örnek
  examples/mini.md          # beklenen çıktı/QA notu
  # Tam Küçük Prenses dersi taşınmaz; deneme için öğretmen ayrı dosya verecek.
  references/research-protocol.md
  references/card-schema.md
  references/design-system.md
  references/translation.md
```

## 16. Test planı

### RED — skillsiz taban
Taze ajana yalnızca işaretli metin + "ders sayfası hazırla" verilir. Beklenen başarısızlıklar:
- Çeviri atlama/yanlış özne.
- Anlam uydurma, kaynaksız ayet.
- Harekelerin eksik olması.
- Aynı örneğin tekrarı.
- Soruların tartışma sorusuna dönüşmesi.
- Düzensiz kart yapısı.

### GREEN — skill ile
Aynı senaryo; ajan `research.md` + JSON + HTML üretir; `check.py` geçer; örnek ekran görüntüleri incelenir.

### REFACTOR — kenar durumlar
- İşaretsiz metin (durmalı).
- Kalıp ifade işareti (`structure`; `أَنْ` varsa olumlu + olumsuz).
- `أَنْ` almayan kalıp (olumlu/olumsuz zorlanmamalı).
- Yerleşik zıt anlam yok (boş bırakmalı, uydurmamalı).
- Kalıba uymayan soru (çıkarmalı, zorlamamalı).
- Kalıp başlığı ve anlam tekrarı (başlık sağda; anlam yalnızca 4&5'te).
- 10+ anlamlı fiil (en yaygın 6'ya indirmeli).
- Kaynak açılmıyor (dışarıda bırakmalı, raporlamalı).
- Şüpheli hadis (koymamalı).
- Türkçede yerleşmiş karşılık (Ek Bilgi).
- Aynı kelimenin iki farklı anlamı (tekrar temizliği).

### Başarı ölçütleri
- Build hatasız; `TODO` yok; harekeler tam.
- Her işaretin kartı var; her kartın satırı var.
- Normalize tekrar taraması temiz.
- Kaynaksız ayet/hadis yok.
- Sorular "anında cevap" kontrol listesini geçiyor.
- Masaüstü/mobil taşma ve konsol hatası yok.

## 17. Kararlar ve kalan sorular

### Kesinleşenler

1. **Yeni skill:** `arabic-lesson-panel`. Animasyonlu `arabic-lesson-page` / `savtuferda-lesson-page` skill'lerine dokunulmaz; açıklama "statik panel" vurgusuyla ayrılır.
2. **Şema:** §9'daki panel şeması bu skill'in sözleşmesidir; animasyon şeması ayrıdır.
3. **Çok işaretli satır:** Aynı satırdaki iki hedef iki kart olabilir; `line`/`sentence` paylaşılabilir. Tekrar kontrolü kaynak cümleyi kapsamaz.
4. **Görünen numaralar:** 1–11; yalnızca Ek Bilgi numarasız.
5. **Örnek:** Mini (2–3 kart) çalışan örnek. **Mevcut Küçük Prenses dersi yeni şemaya taşınmayacak**; deneme için öğretmen ayrı bir dosya verecek.
6. **Animasyon devri:** Dönüştürücü yok. Panel biter; animasyon istenirse mevcut `savtuferda-lesson-page` ayrı çağrılır.
7. **Araştırma kapısı makinece zorunlu:** `research.md` başında `approved: true` yoksa `build` HTML üretmez. Öğretmen onaylayınca ajan bu satırı ekler.
8. **8. bölümün başlığı:** "Metindeki Anlamıyla Örnekler (A2–B2)". Bölüm aynı anlamın farklı örneklerini içerir; yeni bir anlam iddiası yoktur.
9. **Atasözü:** Ek Kullanımlar etiketlerine eklendi. Yalnızca hedef fiil/kök ile kurulmuş, kaynaklı Arap atasözü eklenir; yoksa eklenmez.
10. **Kalıp ifade kuralı:** §10.1'de tanımlandı. Kalıpta 3. bölüm “Yapı” olur; `sarf` yerine `structure` kullanılır; harf-i cer yoksa bölüm atlanır; anlam tek kullanım üzerinden verilir.
11. **Başlık ve anlam tekrarı:** kart başlığı sağa yaslanır; anlam yalnızca 4&5'te verilir, başlık altında veya ikinci kutuda tekrarlanmaz.
12. **Olumlu/olumsuz:** `أَنْ` alan kalıplarda olumlu ve olumsuz biçim birlikte gösterilir; `أَلَّا = أَنْ + لَا`. Olumsuzu doğal değilse zorlanmaz.
13. **Zıt anlam:** yerleşik zıt anlam/kalıp yoksa boş bırakılır; `مِنْ غَيْرِ الْمُسْتَحْسَنِ` gibi uydurma karşılık yazılmaz.
14. **Sorular:** tercihen 2 (A2 + B1). Soru kalıbın gerçek kullanımına uymuyorsa o soru çıkarılır; zorlama soru yazılmaz.

Kalan açık soru yok.

## 18. Sonraki adım

Onay sonrası `writing-plans` skill'i ile uygulama planı yazılır; ardından skill dosyaları ve testler.
