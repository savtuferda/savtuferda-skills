---
name: arabic-poem-tahlil
description: Use when turning an Arabic poem into a source-backed close reading and a teachable HTML page (şiir tahlili) — verify attribution, research the poet, map the poem, write line-by-line and thematic commentary, resolve ambiguities, add licensed visuals/audio, and QA the page. Triggers: "şiir tahlili hazırla", "bu şiiri ders için incele", "tahlil sayfası", "Arabic poem analysis page".
---

# Arabic poem tahlil

## Core principle

**Şiir metni esastır; yorum etiketlenir; kaynak doğrulanmadan cümle yazılmaz; sayfa öğretmenin kullanacağı kadar sade olur.**

**Çalışma biçimi:** Bu skill yalnızca talimat, referans ve statik HTML şablonu içerir; kendi başına ajan/model başlatmaz. Tüm iş mevcut oturumda yapılır.

Bu skill, bir Arapça şiiri sınıfta okunabilir bir tahlile ve isteğe bağlı bir HTML sayfasına dönüştürür. Amaç gösterişli bir “her şeyi anlatan” sayfa değil; öğretmenin tahtada rahat işleyebileceği, metne sadık bir malzeme.

---

## 0. Sözleşme ve boyutlandırma

Başlamadan netleştir:

| Girdi | Kural |
|---|---|
| Şiir metni | Öğretmenin verdiği metin esastır. Şüpheli kelimeyi **bildir**, kendi başına düzeltme. |
| Şair / başlık | Bilinmiyorsa doğrula; aynı adlı şiirleri kontrol et. |
| Hedef kitle | Yaş, seviye, ders süresi. |
| Çıktı | HTML, Markdown dosya veya ikisi. Varsayılan: HTML + kaynak notu. |
| Mobil | Tek dosya mı, `assets/` klasörlü mü? Varsayılan: masaüstü klasörlü; istenirse tek dosya mobil sürüm. |

**Sayfa boyutunu şiire göre seç:**

| Şiir | Varsayılan sayfa |
|---|---|
| 1–8 satır | 3–4 bölüm: giriş, metin + satır okuması, yorum, kaynaklar |
| 9–25 satır | 4–6 bölüm: yapı, tematik katman, zor yerler, kaynaklar |
| Uzun / çok katmanlı | 6–8 bölüm; etkinlik/quiz ancak öğretmen isterse |

**Kural:** 6 satırlık bir şiire 13 bölümlük sayfa yapma. Bölüm sayısı şiirin ve dersin ihtiyacından doğar.

---

## 1. Metin ve atıf doğrulama

- Başlık, şair, divan, yayım yılı, satır sayısı.
- **Aynı adlı şiir tuzağı:** örn. «في القدس» hem Mahmud Derviş hem Temim el-Berghusi’de var; metni satırlardan doğrula, başlığa güvenme.
- Matbu divan varsa sayfa ve satır sonlarını karşılaştır; yoksa bunu açıkça söyle.
- Harekede şüphe varsa not et; metni sessizce “düzeltme”.
- En az **2 bağımsız kaynak**; biri şair/divan, biri metin/bağlam.

**Çıktı:** kısa künye + doğrulama notu.

---

## 2. Şair dosyası

5–7 doğrulanmış madde yeter:

- doğum/ölüm, aile ve 1948 sürgünü;
- tutuklamalar: **nerede, hangi makam, hangi yıllar**;
- sürgün yılları ve kırılmalar;
- ana eserler / dönem;
- Filistin duruşu (varsa);
- ölüm ve miras.

**Kurallar:**
- “16 yaşında tutuklandı” gibi kesin yaş/yıl iddialarını kaynakla ver; yoksa “1960'larda birkaç kez” de.
- Biyografi ile poetikayı ayır: “şair şunu savundu” ile “şiir şunu söylüyor” aynı şey değil.
- En az **3 kaynak**; çelişki varsa dipnotta göster.

---

## 3. Yapı haritası

Satırları numarala ve şunları çıkar:

- hareketler / bölümler ve satır aralıkları;
- tekrar eden kelimeler, anafora, nakarat;
- zamirler: “ben / biz / sen / o”;
- zaman: geçmiş / şimdi / gelecek;
- sorular ve ani dönüşler;
- bir paragraflık **yapı tezi**.

**Çıktı:** 3–6 satırlık tablo + tek paragraf.

---

## 4. Satır satır okuma

Her satır için:

1. Arapça satır (öğretmenin metni);
2. Türkçe çeviri;
3. 1–3 cümlelik **sade** açıklama.

**Sor:** “Bu satır ne söylüyor?” — “Buna hangi sembolü yakıştırabilirim?” değil.

- Aynı kalıbı her satıra uygulama; açıklama uzunlukları değişsin.
- Metinde olmayan sembolü “metnin anlamı” gibi sunma.
- Şüpheli yerde “iki okuma” ver.
- Deyim, atasözü, dinî terim varsa kısaca açıkla; ansiklopedi maddesi yazma.

---

## 5. Bağlam ve metinlerarasılık

- Dinî, tarihî, edebî göndermeleri **tek tek doğrula**: kaynak, bağlam, tam alıntı.
- Kutsal metin: sure/ayet veya kitap/bölüm numarası; hadis: koleksiyon adı. Emin değilsen **koyma**.
- “Bu ayet şunu anlatıyor” derken ayetin bağlamını da ver; örn. Yeşaya 7:9 bir savaş krizinde söylenir.
- Tarihî olayı şiirin söylediğiyle karıştırma; “şiir şunu ima ediyor” de.

---

## 6. Yorum sentezi

- 3–5 ana iddia.
- Her iddia için: **metinden kanıt** + **yorum**.
- Şunları ayır:
  - metnin harfiyen söylediği;
  - metnin ima ettiği;
  - okurun/eleştirmenin çıkardığı.
- Zorunlu değilse “bütün dinler birdir”, “Kudüs'ün özü barıştır” gibi büyük tezler kurma.
- Belirsizlik varsa “iki okuma” bırak; tek doğru cevap uydurma.

---

## 7. Sayfa mimarisi

Varsayılan omurga:

1. **Künye / kapak:** başlık, şair, divan/yıl, kısa giriş; istenirse portre ve 4–5 maddelik biyografi.
2. **Metin ve yapı:** şiirin tamamı veya bölümü; hareket haritası.
3. **Satır satır / tematik okuma:** Arapça blok + çeviri + açıklama.
4. **Zor yerler:** 2–4 maddelik “iki okuma” bölümü.
5. **Yorum / sonuç:** 3–5 iddia.
6. **Kaynaklar:** künye, doğrulama, lisanslar.

**Tasarım kuralları:**
- Tek kolon. Alıntı bloğunda Arapça ve Türkçe **ortalanır** ve **aynı kutuda** durur.
- Kutu: krem degrade zemin, altın çerçeve, 14 px köşe, üstte ince altın vurgu. Arapça **Amiri 2 rem/700**, Türkçe **Georgia 1.05 rem**, italik değil.
- Açıklama kutunun dışında, ayrı paragraf.
- Renk kodu: **yeşil = metnin söylediği**, **turuncu = yorum** (tutarlı kullan).
- Blok başına bir kutu; her satırı ayrı kutuya tıkma, “AI kokan” aşırı simetri ve gereksiz başlıklardan kaçın.
- Yazdırma ve mobil için ayrı kontrol yap.
- Etkinlik/quiz yalnızca öğretmen isterse; istemeden ekleme.

Hazır CSS/HTML: `references/page-patterns.md` §3.

Şablon: `templates/tahlil-page.html`.

---

## 8. Görsel ve ses (isteğe bağlı)

- Belgesel fotoğraf kullan; stok “postkart” değil.
- Her görselin altında **fotoğrafçı + lisans + kaynak**; lisanssız görsel koyma.
- Görselleri `assets/` altında yerel tut; dış bağlantı derste kırılabilir.
- Fon müziği gerekiyorsa **yerel dosya** kullan. YouTube IFrame API `file://` altında ses çalmaz; bu tuzağa düşme.
- Ses paneli: ▶/❚❚, ses kaydırıcısı, mute; panel taşınabilir olsun, metni kapatmasın.
- Paneli gizle/göster: sağ üstte **–** düğmesi; gizlenince sağ altta **♪ Fon müziği** düğmesi kalır. Durum `localStorage`'da saklanır; gizlemek sesi durdurmaz.
- Mobil tek dosya istenirse görselleri/sesi base64 olarak göm; dosya boyutunu küçült (görsel ~800 px, ses ~96 kbps).

---

## 9. QA kapısı

Teslimden önce **hepsi**:

- [ ] Metin öğretmenin verdiğiyle aynı; sessiz düzeltme yok.
- [ ] Her satır sayfada geçiyor; satır numaraları tutarlı.
- [ ] Atıf/divan/yıl doğrulandı; aynı adlı şiir tuzağı kontrol edildi.
- [ ] Biyografide kaynaksız kesin iddia yok.
- [ ] Dinî/tarihî alıntıların kaynağı ve bağlamı doğru.
- [ ] Yorum ile metin ayrılmış; zorlama sembol yok.
- [ ] Kaynaklar listesi tam; lisanslar görünür.
- [ ] HTML/JS hatasız; mobil ve yazdırma kontrol edildi.
- [ ] Ses varsa `file://` altında çalışıyor; YouTube'a bağımlı değil.
- [ ] Ses paneli gizle/göster çalışıyor; gizlenince ses devam ediyor.
- [ ] Öğretmen sayfayı açıp doğrudan ders anlatabilir.

Ayrıntılı liste: `references/qa.md`.

---

## 10. Teslim

Şunları raporla:

```
HTML: <yol>
Kaynak notu: <yol>
Görseller/ses: <klasör>
Atıf: <doğrulandı / düzeltildi / doğrulanamadı>
Kaynaklar: <n>
Açık kalan sorular: <varsa>
```

---

## Guardrail'ler / red flags

| Düşünce | Gerçek |
|---|---|
| “Başlık doğru, atıfı kontrol etmeye gerek yok.” | Aynı adlı iki şiir olabilir; metni satırlardan doğrula. |
| “Metni biraz düzeltirsem daha iyi olur.” | Öğretmenin metni esastır; şüpheyi bildir, düzeltme. |
| “Bu sembol çok güzel, mutlaka kastedilmiştir.” | Metin söylemiyorsa “yorum” etiketiyle ver. |
| “Biyografi zaten biliniyor.” | Kaynaksız yıl/yaş/yer yazma; çelişkiyi göster. |
| “Kısa yol: kaynakları sonra eklerim.” | Kaynaksız cümle teslim etme. |
| “Her satıra aynı kartı koyayım.” | Şiir değil şablon üretirsin; ritmi değiştir. |
| “YouTube müziği yeter.” | `file://` altında çalmaz; yerel ses kullan. |
| “6 satıra 13 bölüm koyayım.” | Şişirilmiş sayfa öğretmene yük olur; boyutlandır. |

---

## Kaynaklar

- `references/source-check.md` — atıf, biyografi, metinlerarasılık ve lisans kontrolü.
- `references/page-patterns.md` — sayfa boyutlandırma, mobil/tek dosya, ses paneli.
- `references/qa.md` — teslim öncesi kontrol listesi.
- `templates/tahlil-page.html` — boş HTML iskeleti.
