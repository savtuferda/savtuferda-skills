# Tasarım sistemi

Panelin görünümü `assets/panel.css` ve davranışı `assets/panel.js` içindedir; build sırasında
tek HTML dosyasına gömülür. Bu belge, ajanın içerik üretirken uyacağı görsel ve etkileşim
kurallarını özetler. Yeni CSS/JS yazmak yerine mevcut sistemi kullan.

## 1. Genel görünüm

- Açık tema: sayfa zemini `#eef2f8`, kart zemini beyazdan karta doğru yumuşak gradyan.
- **Pastel kartlar:** her kartın üstünde 6px renkli şerit ve kartın rengine göre çok açık
  pastel zemin. Renk `style="--card: #..."` ile kart başına verilir; verilmezse indigo
  (`#1e40af`) kullanılır.
- Kart köşe yarıçapı 18px, yumuşak gölge, 1px açık mavi-gri kenarlık.
- Gövde yazısı `Inter`/sistem fontu; Arapça metinler `Amiri` (Google Fonts) ve
  `lang="ar" dir="rtl"`.
- Sayfa genişliği en fazla 1180px; tek sütun kart akışı (`.cards`).
- Google Fonts dışında dış kaynak yoktur; CSS/JS gömülüdür, sayfa çevrimdışı açılır.

Renk değişkenleri (`:root`): indigo `#1e40af`, yeşil `#15803d`, kırmızı `#b91c1c`,
amber `#b45309`, slate `#64748b`. Olumlu = yeşil, olumsuz = kırmızı, uyarı/ek bilgi = amber.

## 2. Kart başlığı — sağa yaslı

- **1. Cümle** kart başlığının en üstündedir (`.card-sentence`), ardından **2. Kart Başlığı**
  gelir. `qa.js` bu sırayı denetler.
- **Kart başlığı sağa yaslanır:** `.word` sağ kenara yakın durur; rozet solda kalır.
- Başlığın altında **kısa anlam tekrarı yapılmaz**. Anlam yalnızca 4 & 5. bölümde verilir;
  aynı anlam ikinci bir kutuda yeniden yazılmaz.
- Rozet türü söyler: `Fiil (III. Bab)`, `İsim / Masdar`, `Sıfat`, `Kalıp İfade · Tavsiye`.
- Kalıp kartında başlığın altında form rozetleri **veri odaklıdır**: iki formda solda
  `Olumsuz أَلَّا`, sağda `Olumlu أَنْ`. `structure.positive/negative` içindeki opsiyonel
  `label`/`tag` verilmişse onlar kullanılır; tek `أَنْ` almayan kalıpta
  (`عَلَى الرَّحْبِ وَالسَّعَةِ` gibi) rozet üretilmez.
- Kart eylemleri (daralt, "Öğrendim", "Cevabı Göster") başlık satırının altında sağa hizalanır.

## 3. Bölüm düzeni ve numaralar

Görünen sıra (opsiyonel blok yoksa numara kayar, boş bölüm açılmaz):

1. Cümle
2. Kart Başlığı
3. Sarf (fiil/isim/sıfat) veya Yapı (kalıp)
4 & 5. Anlam ve Eş/Zıt Anlamlılar
6. Harf-i Cer (veya kalıpta "Harf-i Cer ve Edatlar")
7. Kullanım Notu
8. Metindeki Anlamıyla Örnekler (A2–B2)
9. Arapça Sözlüklerde «X» Anlamları (varsa)
10. Ek Kullanımlar (varsa)
— Ek Bilgi (varsa, numarasız)
Son numara. Konuşma Soruları

Bloklar arasında kesikli çizgi (`.block + .block`) ve 20px üst boşluk vardır. Her blok
`.label` rozetiyle başlar; sesli okuma düğmesi varsa etiketle aynı satırdadır.

## 4. Sarf / Yapı

- **Sarf:** üç form yan yana (Mazi — Muzari — Masdar), beyaz kutuda, Arapça değer büyük
  (27px). Etiketler küçük ve büyük harfli.
- **Yapı (kalıp):** olumlu/olumsuz **iki sütun**. `structure.positive` ve
  `structure.negative` formülleri parçalara ayrılmış çipler hâlinde dikey yığılır.
  Renkler renderer'ın sırasını izler: **ilk parça mavi**, orta parçalar olumlu sütunda
  turuncu / olumsuz sütunda kırmızı, **son fiil yuvası her iki sütunda yeşil**.
- Sütun başlıkları **veri odaklıdır**: `label` (Türkçe başlık) ve `tag` (Arapça form)
  verilmişse onlar kullanılır. İki sütunda varsayılanlar `OLUMSUZ`/`أَلَّا` ve
  `OLUMLU`/`أَنْ`'dir. Yalnız olumlu sütun ve `tag` yoksa (non-`أَنْ` kalıp) başlık
  `YAPI` olur ve Arapça form etiketi **basılmaz**.
- **Olumlu sütun sağda, olumsuz sütun solda.** Üst şeritler yeşil/kırmızıdır.
- `negative` yoksa tek sütun tüm satırı kaplar; yarım/boş sütun bırakılmaz.
- `structure.note` varsa iki sütunun altında küçük not olarak gösterilir
  (`أَلَّا = أَنْ + لَا`).
- Kalıbın tamamı tek kelime gibi çekilmez; fiil yuvasının çekimi yalnızca Kullanım Notu'nda
  verilir.

## 5. Anlam, eş anlam ve zıt anlam

- 4 & 5 tek bloktur: önce Arapça tanım (`.meaning-ar`, sağdan renkli kenarlık), altında
  Türkçe karşılık (`.meaning-tr`).
- **Eş anlam satırı:** etiket solda, Arapça karşılık sağda; yeşil değer, beyaz kutu.
- **Zıt anlam satırı:** aynı düzen, kırmızı değer. `meaning.ant` boşsa bu satır **hiç
  üretilmez**; boş kutu veya "—" gösterilmez.
- Eş/zıt değerleri Arapça ve tam harekeli olmalıdır.

## 6. Harf-i cer — 6. bölüm tablosu

Kalıp kartında `harf.rows` varsa 6. bölüm **mini tablo** olarak basılır:

| Edat | Görevi | Örnek |
|---|---|---|
| `مِنْ` | Harf-i cer; + mecrur isim | `مِنَ الْأَفْضَلِ` |
| `أَنْ` | Masdar ve nasb edatı; + muzari | `أَنْ تَأْخُذِي` |
| `أَلَّا` | `أَنْ + لَا`; olumsuz fiil yuvası | `أَلَّا تَأْخُذِي` |

- Sınıf: `.edat-table`; RTL akışında sağa yaslanır, başlık satırı açık indigo.
- Kalıpta `harf.rows` zorunludur (en az bir satır). Tablo varsa `harf.chips`
  **gösterilmez**.
- Fiil kartında `harf` opsiyoneldir. `rows` varsa tablo basılır; `rows` yoksa
  `harf.chips` çipleri ve `harf.note` metni basılır (tablo yoktur).
- Gerçek bir harf-i cer yoksa bölüm atlanır; boş tablo açılmaz.
- `harf.note` tablo varsa tablonun altında, tablo yoksa çiplerin altında gösterilir.

## 7. Örnekler, sözlük ve ek kullanımlar

- **8. Örnekler:** her örnek beyaz kutuda; sol üstte seviye rozeti (A2 yeşil, B1 mavi,
  B2 mor), sağda sesli okuma. Arapça 1.2rem, Türkçe çeviri gri. Kalıpta olumlu/olumsuz
  örnekler iki sütun olarak (olumlu sağda) basılır; sütun başlıkları 3. bölümle aynı
  `label`/`tag` kurallarını izler (non-`أَنْ` tek sütunda `YAPI`, `OLUMLU`/`أَنْ` yok).
  Mobilde alt alta düşer.
- **9. Sözlük:** her anlam ayrı kart (`.sense`); Arapça tanım kalın, Türkçe karşılık gri,
  altta kesikli çizgiyle örnek cümle ve çevirisi. Metindeki anlam ilk sıradadır.
- **10. Ek Kullanımlar:** etiket çipleri (`MECAZ`, `BASIN`, `DEYİM`, `ATASÖZÜ`, `AYET`,
  `HADİS`), Arapça metin, Türkçe çeviri ve varsa `src` satırı. En çok 3 madde.
- **Ek Bilgi:** amber kutusu, numarasız, Konuşma Soruları'ndan önce.
- **Konuşma Soruları:** mavi kutu, `A2`/`B1` rozeti, Arapça soru; isteğe bağlı Türkçe
  (`q.tr`) varsa altta.

## 8. Test Modu ve etkileşim

`assets/panel.js` şunları sağlar; içerik üretirken bunları bozacak yapı kurma:

- **Test Modu** (`#testModeBtn`): gövdeye `test-mode` sınıfı ekler; kartlarda Türkçe
  çeviriler gizlenir. Her kartta **"Cevabı Göster"** (`reveal-btn`) görünür ve kartı
  `revealed` yapar; çeviriler açılır. Metin tablosunun Türkçesi de gizlenir.
- **"Türkçeyi Gizle"** düğmesi aynı modu kullanır.
- **"Öğrendim"** (`learn-btn`): `aria-pressed`, yeşil dolgu, ilerleme çubuğu ve
  `localStorage` anahtarı `alp:<slug>:learned`. İlerleme `1 / N` biçiminde gösterilir.
- **Arama** (`#searchInput`): Arapça ve Türkçe metinde normalize arama; eşleşmeyen kartlar
  `hidden` olur. Arama temizlenince tüm kartlar döner.
- **Seviye filtresi** (`#levelFilter`): A2/B1/B2 seçimi yalnızca örnekleri filtreler;
  eşleşen örnek yoksa not gösterilir, kart kaybolmaz.
- **Kart daraltma** (`card-toggle`): yalnızca cümle ve gövdeyi gizler; başlık ve düğme
  görünür kalır, kart yeniden açılabilir. "Tümünü daralt" düğmesi vardır.
- **Sesli okuma** (`data-tts`, `speechSynthesis`, `ar-SA`): Arapça metni okur.
- **Yazdırma** (`#printBtn`): `window.print()`.
- **Metin bağlantısı:** metin tablosundaki her vurgu `#kelime-N` bağlantısıdır; tıklanınca
  ilgili kart açılır, aranır ve `target-flash` ile vurgulanır.

Erişilebilirlik: düğmelerde `aria-pressed`, `aria-label` ve klavye odağı (`:focus-visible`)
korunur. Hareket azaltma tercihi (`prefers-reduced-motion`) animasyonları kapatır.

## 9. Mobil

- Kırılma noktası `max-width: 720px`.
- Kontrol çubuğu sabit (sticky) değildir; arama ve ilerleme tam satır olur.
- Kart iç boşluğu 15px'e, başlık 26px'e düşer.
- **Olumlu/olumsuz iki sütun alt alta düşer; olumlu sütun önce gelir** (`order: -1`).
- Edat tablosu, sarf ve örnek metinleri küçülür; yatay taşma olmamalıdır.
- `qa.js` 390×844 görünümde yatay taşma ve konsol hatası arar.

## 10. Yazdırma

- `@media print`: beyaz zemin, 14mm sayfa kenarı, 11.5pt gövde.
- Kontrol çubuğu, indeks, daraltma/"Öğrendim"/"Cevabı Göster"/sesli okuma düğmeleri ve
  ilerleme gizlenir.
- Daraltılmış kartlar yazdırmada **açılır**; seviye filtresiyle gizlenen örnekler de görünür.
- Kartlar ve bloklar `break-inside: avoid` ile bölünmez; iki sütunlu kalıp düzeni korunur.
- Renkli etiket/çipler `print-color-adjust: exact` ile basılır.

Yazdırma çıktısı sınıf kullanımı için kontrol listesidir: her kart tek sayfada okunabilir,
başlık sağda, anlam 4 & 5'te, test modu düğmeleri görünmez.

## 11. İçerik üretirken tasarım kontrol listesi

- [ ] Kart başlığı sağa yaslı mı; altında anlam tekrarı var mı? (olmamalı)
- [ ] 4 & 5 dışında anlam yazılmış mı? (olmamalı)
- [ ] Kalıpta olumlu sağda, olumsuz solda mı; olumsuz yoksa tek sütun mu?
- [ ] `ant` boşsa zıt anlam satırı gizli mi?
- [ ] Harf-i cer yoksa 6. bölüm atlanmış, numaralar kaymış mı?
- [ ] Ek Bilgi numarasız ve sorulardan önce mi?
- [ ] Test Modu'nda tüm Türkçe çeviriler gizleniyor, "Cevabı Göster" açıyor mu?
- [ ] Mobilde yatay taşma yok mu; iki sütun alt alta düşüyor mu?
- [ ] Yazdırmada düğmeler gizli, kartlar bölünmüyor mu?

`check.py` yapı/tekrar/hareke/çapa/işaret sayısını, `qa.js` ise taşma, konsol hatası ve
temel etkileşimleri otomatik denetler. Bu listedeki görsel ve pedagojik maddeler otomatik
değildir; `qa/` ekran görüntülerini ve sayfayı **manuel** incele.
