# Çeviri protokolü

Çeviri, kartların temelidir: yanlış çözülen bir cümle, yanlış anlam seçimine ve yanlış
örneklere yol açar. Bu yüzden önce **yapısal çözümleme**, sonra **doğal Türkçe** gelir.

## 1. Temel ilke

- Çeviri, öğretmenin verdiği metnin **anlamını** aktarır; metni yeniden yazmaz.
- **Öğretmenin metni düzeltilmez.** Yazım hatası, eksik hareke veya şüpheli kelime
  görürsen metne dokunma; raporda "şüpheli nokta" olarak belirt ve gerekirse öğretmene sor.
- Kelime kelime çeviri yapma; Türkçede doğal olmayan devrik/tekdüze cümleler kurma.
- Anlamadığın yeri tahminle doldurma. `parse` notu düş ve belirsizliği raporda göster.
- Arapça metin `lines[].ar` içinde `<mark>` vurgusuyla **aynen** korunur; çeviri
  `lines[].tr` alanına yazılır.

## 2. Adım 1 — Cümleyi iskelete indir

Her satır için sırayla sor:

1. **Yüklem hangisi?** Fiil mi, isim cümlesi mi (haber + mübteda), sıfat mı?
2. **Özne (fâil / mübteda) kim?** Fiilde özne gizli olabilir; fiilin kişisi ve cinsiyeti
   özneyi verir.
3. **Nesne (mef'ûl) var mı?** Belirtili mi (`الـ`), belirtisiz mi?
4. **Harf-i cer ve mecrur** var mı? Hangi fiile/isme bağlı?
5. **İzafet** zinciri var mı? (`رَسَائِلُ شُكْرٍ` = teşekkür mektupları)
6. **Sıfat / bedel / atıf** var mı? Hangi ismi niteliyor?
7. **Olumsuzluk, şart, emir, temenni** var mı? (`لَا`, `لَمْ`, `لَنْ`, `مَا`, `إِنْ`, `لَوْ`,
   `لَعَلَّ`, `قَدْ`)
8. **Bağlaçlar** cümleyi nasıl bölüyor? (`وَ`, `فَ`, `ثُمَّ`, `لَكِنَّ`, `بَلْ`, `أَوْ`)

Bu iskeleti zihinde (veya raporda) kurmadan Türkçe yazmaya başlama.

## 3. Adım 2 — Bitişik zamirler

Arapçada zamirler çoğu zaman kelimeye **bitişik** yazılır. Türkçede bunlar bazen iyelik
("benim"), bazen nesne ("beni"), bazen "bana/ona" olarak çıkar. Yanlış rol vermek cümlenin
öznesini/nesnesini değiştirir.

| Zamir | Fiilde (nesne) | İsimde (iyelik) | Türkçe örnek |
|---|---|---|---|
| `ـنِي` | beni | benim (nadiren) | `أَحَبَّنِي` = beni sevdi |
| `ـكَ` | seni | senin | `كِتَابُكَ` = kitabın |
| `ـكِ` | seni (dişil) | senin (dişil) | `أَسْأَلُكِ` = senden rica ediyorum |
| `ـهُ` | onu | onun | `رَأَيْتُهُ` = onu gördüm |
| `ـهَا` | onu (dişil) | onun (dişil) | `ظُرُوفَهَا` = onun şartları |
| `ـنَا` | bizi | bizim | `وَوَصَلَتْنَا` = bize ulaştı |
| `ـكُمْ` | sizi | sizin | `بَيْتُكُمْ` = eviniz |
| `ـهُمْ` | onları | onların | `كِتَابُهُمْ` = kitapları |
| `ـهِنَّ` | onları (dişil) | onların (dişil) | `بِهِنَّ` = onlara (dişil) |

Tuzaklar:

- `ـهُ` / `ـهَا` hem nesne hem iyelik olabilir. Fiile mi isme mi bitişik olduğuna bak.
- `ـنَا` failin "-iz" ekiyle karışabilir: `كَتَبْنَا` = yazdık (özne), `كَتَبَنَا` =
  bizi yazdı (nesne). Bağlam ve fiilin kalıbı belirler.
- Türkçede gereksiz iyelik ekleme: `رَاعَى ظُرُوفَهَا` = "onun şartlarını gözetti";
  "onun şartlarını onun gözetti" gibi zamir yığmak doğal değildir.
- Dişil/eril zamirleri karıştırma. `ـهَا` dişil tekil, `ـهِنَّ` dişil çoğuldur.
- Bitişik zamir, önündeki kelimenin son ünlüsünü/şeklini değiştirebilir
  (`أَنْ تُعْطِيَهَا`); çeviride kelimeyi parçalama, anlamı kur.

## 4. Adım 3 — İzafet, sıfat ve belirtililik

- **İzafet** (tamlayan–tamlanan): ikinci kelime belirtili olur, Türkçede "-ın/-in" veya
  tamlama ile çevrilir. `رَسَائِلُ شُكْرٍ` = teşekkür mektupları.
- İzafet zincirini düz okumak: `رَسَائِلُ شُكْرٍ مِنَ الْأَهَالِي` = velilerden gelen
  teşekkür mektupları. "Mektuplar, teşekkür, velilerden" diye bölme.
- **Sıfat** nitelediği isimden sonra gelir ve genellikle onunla uyumludur:
  `الْعِنَايَةُ الْفَائِقَةُ` = üstün özen. Sıfatı ayrı bir özne gibi çevirme.
- Belirtisiz isim Türkçede çoğu zaman "bir" almadan çevrilir; gereksiz "bir" ekleme.
- İsim cümlesinde haber (yüklem) sonda gelir; Türkçede doğal sırayı kur.

## 5. Adım 4 — Fiil kipleri, olumsuzluk ve şart

- **Mazi** = geçmiş/bitmiş; **muzari** = şimdiki/geniş/gelecek (bağlama göre).
- `لَا` + muzari = geniş zamanda olumsuzluk; `لَمْ` + muzari = geçmişte olumsuzluk;
  `لَنْ` + muzari mansub = gelecekte kesin olumsuzluk; `مَا` = olumsuzluk/soru;
  `لَيْسَ` = değil; `لَا` + isim = yok/değil.
- `أَنْ`, `لَنْ`, `كَيْ`, `حَتَّى` + muzari **mansub** olur. Çeviride bunu "-mesi/-mek"
  veya amaç anlamıyla kur.
- Emir ve nehiy (`لَا تَفْعَلْ`) Türkçede emir/uyarı olarak verilir.
- Şart: `إِذَا` (olursa), `إِنْ` (eğer), `لَوْ` (olsaydı), `مَنْ` (kim ki). Şartın cevabını
  ayrı cümle gibi koparma; nedensel/koşullu bağı koru.
- Edilgen (meçhul) fiilde özne belirtilmez: `رُبِّيَتِ` = yetiştirildi. Türkçede edilgen
  kur; "o yetiştirdi" diye özne uydurma.
- İsm-i fâil/ism-i mef'ûl/sıfat-ı müşebbehe fiil gibi çekilmez; "olan/edilmiş" anlamıyla
  çevrilir.

## 6. Adım 5 — Kalıplar ve edatlar

- `أَنْ` alan kalıplarda olumlu/olumsuz birlikte düşünülür: `مِنَ الْأَفْضَلِ أَنْ تَفْعَلَ` /
  `مِنَ الْأَفْضَلِ أَلَّا تَفْعَلَ` = "...-men daha iyi olur" / "...-memen daha iyi olur".
  `أَلَّا = أَنْ + لَا`; ikisinden sonra da fiil muzari mansubdur.
- Kalıp **tavsiye** ise çeviriye "yasak" veya "zorunlu" anlamı katma.
- `مِنَ الْأَفْضَلِ` kelime kelime "en iyiden/daha iyiden"dir; Türkçede doğal karşılığı
  "... daha iyi olur"dur.
- Harf-i cer fiilin anlamını değiştirebilir: `رَاعَى` doğrudan mef'ûl alır; `لَا يُرَاعِي
  إِلَيْهِ` = "ona hiç aldırmaz". Edatı görmeden kalıbı çevirme.
- `بِـ` bazen "ile", bazen "-e/-e doğru", bazen sebep bildirir: `بِهِنَّ` = "onlara
  (gösterdiğimiz)" bağlama göre.

## 7. Belirsizlik notu

Şüphe varsa:

1. Çeviriyi zorlama; iki olası okumayı not et.
2. `research.md` ve ders raporuna **belirsizlik notu** yaz: hangi kelime, hangi iki okuma,
   neden emin olunamadı.
3. Gerekirse öğretmene sor; cevap gelmeden kartı kesinleştirme.
4. Metni "düzeltme" veya hareke ekleyerek şüpheyi gizleme.

Örnek belirsizlik notu:

> `مِنَ الْأَفْضَلِ أَلَّا تَأْخُذِي طِفْلَتَكِ مَعَكِ` cümlesi "çocuğunu yanına almaman
> daha iyi olur" tavsiyesidir. Kesin yasak değildir; bağlam (kasabanın uzak olması) tavsiye
> anlamını destekler. Metinde bu okuma dışında bir kullanım yok.

## 8. Öğretmenin metnini düzeltmeme

- Metin **düzeltilmez**; ne hareke eklenir ne kelime değiştirilir.
- Şüpheli yazım, eksik hareke, tutarsız imla veya olası baskı hatası varsa:
  - metni olduğu gibi `lines[].ar` alanına koy,
  - raporda "şüpheli nokta" başlığı altında belirt,
  - gerekiyorsa öğretmene sor.
- Çeviri, şüpheli kelimeyi "düzgün" hâle getirerek yapılmaz; metindeki biçim esas alınır.
- Özel adlar harekelenmemiş olabilir; bu bir istisnadır, keyfî hareke ekleme.

## 9. İşlenmiş örnekler

### Örnek 1 — fiil + bitişik zamirler

```
أَسْأَلُكِ أَنْ تُعْطِيَهَا اهْتِمَامَكِ الْخَاصَّ، وَأَنْ تُرَاعِيَ ظُرُوفَهَا أَيْضًا.
```

Çözümleme:

- `أَسْأَلُ` muzari, "istiyorum/rica ediyorum"; `ـكِ` = senden (dişil).
- `أَنْ تُعْطِيَ` = vermen; `ـهَا` = ona (dişil).
- `اهْتِمَامَكِ` = senin ilgini; `الْخَاصَّ` = özel.
- `وَأَنْ تُرَاعِيَ` = ve gözetmen; `ظُرُوفَهَا` = onun şartlarını; `أَيْضًا` = ayrıca.

Çeviri: "Senden ona özel ilgi göstermeni ve aynı zamanda şartlarını gözetmeni rica
ediyorum."

### Örnek 2 — fiil + izafet + bitişik zamirler

```
وَوَصَلَتْنَا رَسَائِلُ شُكْرٍ مِنَ الْأَهَالِي عَلَى عِنَايَتِنَا الْفَائِقَةِ بِهِنَّ.
```

- `وَصَلَتْ` = ulaştı (dişil tekil); `ـنَا` = bize.
- `رَسَائِلُ شُكْرٍ` = teşekkür mektupları (izafet); özne sonradan gelir.
- `مِنَ الْأَهَالِي` = velilerden.
- `عَلَى عِنَايَتِنَا` = özenimiz dolayısıyla; `الْفَائِقَةِ` = üstün.
- `بِهِنَّ` = onlara (dişil çoğul; velilere/annelere).

Çeviri: "Velilerden, onlara gösterdiğimiz üstün özen dolayısıyla teşekkür mektupları aldık."

### Örnek 3 — tavsiye kalıbı

```
لَكِنَّ الْبَلْدَةَ بَعِيدَةٌ جِدًّا، لِذَا مِنَ الْأَفْضَلِ أَلَّا تَأْخُذِي طِفْلَتَكِ مَعَكِ.
```

- `لَكِنَّ` = ama; `الْبَلْدَةَ` = kasaba; `بَعِيدَةٌ` = uzak; `جِدًّا` = çok.
- `لِذَا` = bu yüzden.
- `مِنَ الْأَفْضَلِ أَلَّا تَأْخُذِي` = almaman daha iyi olur (tavsiye).
- `طِفْلَتَكِ` = çocuğunu (dişil); `مَعَكِ` = yanına (dişil).

Çeviri: "Ama kasaba çok uzak; bu yüzden çocuğunu yanına almaman daha iyi olur."

## 10. Çeviri kontrol listesi

- [ ] Özne, nesne ve bitişik zamirler doğru role bağlandı mı?
- [ ] Olumsuzluk/şart/emir anlamı korundu mu?
- [ ] İzafet ve sıfat zinciri doğru okundu mu?
- [ ] Türkçe doğal mı; kelime kelime çeviri kalıntısı var mı?
- [ ] Metne ekleme/çıkarma yapılmadı mı; `<mark>` korundu mu?
- [ ] Belirsizlik varsa not düşüldü mü (uydurulmadı mı)?
- [ ] Öğretmenin metni düzeltilmedi mi?
