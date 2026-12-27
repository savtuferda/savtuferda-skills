# Araştırma protokolü

Bu dosya, `arapca-kelime-panosu` skill'inde her hedef kelime için yapılacak araştırmanın
sırasını ve kayıt biçimini tanımlar. Amaç, kart içeriğini **uydurmadan** doldurmak ve
öğretmenin onaylayabileceği bir `research.md` fişi üretmektir.

## 1. Kaynak hiyerarşisi

| Bilgi türü | Birincil kaynak | Doğrulama |
|---|---|---|
| Sözlük anlamı | `almaany.com` → **Arapça-Arapça** sekmesi | Lisânü'l-Arab, el-Mu'cemü'l-Vasît |
| Sarf / kök | almaany madde başı + sarf tablosu | Güvenilir sarf kaynağı |
| Deyim / atasözü | Arapça deyim sözlükleri, güvenilir atasözü derlemeleri | Aynı ifadenin bağımsız kaynakta kullanımı |
| Basın | Al Jazeera, BBC Arabic, Al Arabiya, Reuters Arabic, DW Arabic, Sky News Arabia | Haberin tarihi ve bağlantısı |
| Ayet | Kur'an metni + sure:ayet | Meâl/câmi kaynağı |
| Hadis | Kitap + numara (Buhârî, Müslim, Tirmizî vb.) | Aynı lafzın kaynakta görülmesi |
| Türkçe karşılık | TDK Güncel Türkçe Sözlük | Yerleşmiş karşılık/etimoloji |

Kural: **tek kaynak yeterli değilse bilgi karta girmez.** Şüphe varsa kartı eksik bırakmak,
yanlış bilgi yazmaktan iyidir.

## 2. Kök ve sarf

Her hedef için önce biçimi çöz:

1. Kök harfleri (ör. `ر-ع-ي`).
2. Metindeki biçim: mazi, muzari, masdar, ism-i fâil, ism-i mef'ûl, sıfat, kalıp.
3. Fiil kartı için `sarf`: Mazi — Muzari — Masdar (tam 3 öğe).
4. İsim/sıfat kartı için de kök fiilin üç biçimi verilir; `sarfNote` vezni ve türü söyler
   (masdar, ism-i fâil, ism-i mef'ûl, sıfat).
5. Kalıp kartında `sarf` yoktur; `structure` kullanılır (bkz. `card-schema.md`).

Aynı harflerle yazılan farklı kökleri karıştırma. Örnek: `عِنَايَة` → `ع-ن-ي` (yâî);
`عَنَا / يَعْنُو` (vâvî) ayrı köktür. Böyle bir tuzak varsa kullanım notuna yaz.

## 3. Sözlük anlamları — almaany Arapça-Arapça

1. `almaany.com` üzerinde maddeyi aç; **Arapça-Arapça** sekmesini kullan. Türkçe/İngilizce
   sekme yalnızca yardımcıdır, kaynak olarak gösterilmez.
2. En yaygın **3–6** anlamı seç (fiillerde en fazla 7). 10+ anlam varsa hepsini taşama;
   metindeki anlamı ve günlük dilde en çok kullanılanları seç.
3. **Metindeki anlam her zaman ilk sırada** olur.
4. Her anlam için:
   - A2–B1 düzeyinde sadeleştirilmiş Arapça tanım (sözlük cümlesi birebir kopyalanmaz),
   - Türkçe karşılık,
   - **tam harekeli, özgün** Arapça örnek cümle,
   - örnek cümlenin Türkçe çevirisi.
5. Örnek cümle metindeki kaynak cümleyle veya başka bir kartın cümlesiyle aynı olmamalıdır.
   `check.py` normalize edilmiş tekrarı yakalar.

Kalıp ifadelerin ayrı bir sözlük maddesi olmayabilir. Bu durumda kalıbın olumlu/olumsuz
kullanımından türetilen maddeler `senses` alanına yazılır ve `research.md` içinde bunların
sözlükten değil yapıdan türetildiği açıkça belirtilir.

## 4. Deyim ve atasözü

- Yalnızca **gerçekten kullanılan**, kalıplaşmış Arapça ifadeler eklenir.
- Deyim kısa ve kalıplaşmıştır; tam cümle içinde verilir.
- Atasözü tam cümlelik, genel yargı bildiren bir Arap atasözü olmalıdır.
- Atasözü yalnızca hedef fiil/kök ile kurulmuşsa ve güvenilir bir Arap atasözü derlemesinde
  kayıtlıysa eklenir.
- **Türkçe bir atasözünü Arapçaya çevirip "Arap atasözü" diye yazmak yasaktır.**
- Türkçe çevirisi verilir; kaynak varsa `src` alanına yazılır.

## 5. Basın örneği

- Güvenilir haber kaynaklarından biri kullanılır: Al Jazeera, BBC Arabic, Al Arabiya,
  Reuters Arabic, DW Arabic, Sky News Arabia.
- Kısa alıntı + kaynak adı/bağlantısı ya da kaynağa dayalı **özgün** bir cümle yazılır.
- Uzun telifli metin kopyalanmaz.
- Kaynak yayını bilinmiyorsa `src` boş bırakılır ve `research.md` içinde "doğrulanamayan
  nokta" olarak işaretlenir. Basın örneği uydurulmaz.

## 6. Ayet ve hadis

Ayet/hadis **zorunlu değildir**; yalnızca seçilen anlamlardan biriyle gerçekten örtüşüyorsa
eklenir.

- Metindeki kelimenin birebir aynısı şart değildir; aynı kökten türev olabilir.
- Ayet için **sure:ayet** (ör. `Hadîd 57:27`), hadis için **kitap + numara** (ör.
  `Buhârî, no. 1`) yazılır. Referans yoksa veya emin değilsen **koyma**.
- Hadis lafzı şüpheliyse (farklı rivayetler, zayıf sened, numara belirsiz) hiç yazma.
- Ayet/hadis metni tam harekeli ve kaynaktaki lafza uygun olmalıdır.
- `extras` içinde `ayet` / `hadis` için `src` zorunludur; `validate.py` bunu denetler.

## 7. TDK ve Türkçe karşılık

- Türkçede yerleşmiş bir karşılık veya etimoloji varsa TDK'den doğrula ve `info` alanına
  "Ek Bilgi" olarak yaz.
- TDK'de karşılığı olmayan kelime için zorlama yapma; `info` boş kalabilir.
- Arapça kelimenin Türkçeye geçmiş biçimi ile sözlük anlamını karıştırma.

## 8. Eş ve zıt anlam

- `meaning.syn`: gerçek Arapça eş anlamlılar (en fazla 3, `/` ile).
- `meaning.ant`: yalnızca **yerleşik** zıt anlam/kalıp varsa.
- Yerleşik zıt anlam yoksa `ant` **boş bırakılır**; uydurma karşılık yazılmaz.
  Örneğin `مِنَ الْأَفْضَلِ أَنْ` kalıbının yerleşik zıt kalıbı yoktur; `ant` boştur.
- Zıt anlam, sözlükte gerçekten karşıt madde olarak verilmiş olmalıdır; "mantıken zıttı"
  yeterli değildir.

## 9. Harf-i cer / edat

- Fiil veya ismin aldığı harf-i cerleri ve kısa bir örnek yaz.
- Kalıp kartında `harf.rows` **zorunludur** (varsa): her satırda `edat`, `role`, `example`.
- Harf-i cer yoksa veya söylenecek gerçek bir şey yoksa bölüm atlanır; boş bölüm açılmaz.
  Numaralar otomatik kayar.

## 10. Kullanım notu

Metne özgü, tek ve kısa bir not yaz:

- Kelimenin metindeki anlamı,
- Varsa vezni/babı,
- Karıştırılabilecek kök veya kalıp,
- Kalıbın hangi durumda kullanıldığı.

Sözlük anlamını burada tekrar etme; anlam yalnızca 4 & 5. bölümde verilir.

## 11. Sorular

- Tercihen 2 soru: A2 + B1. En az 1, en çok 2.
- Sorular **anında cevaplanabilir** olmalı; tartışma sorusuna dönüşmemeli.
- Hedef kelimeyi/kalıbı içermeli ve öğrenciyi konuşturmalı.
- İkinci soru kalıbın doğal kullanımına uymuyorsa veya mantık hatası taşıyorsa **çıkar**;
  zorlama soru yazma.

## 12. `research.md` kayıt biçimi

Dosya, JSON'un yanında `lessons/<slug>/research.md` olarak durur. `build.py`, dosyanın
**ilk beş anlamlı satırından** birinde tam olarak `approved: true` satırı arar; satır ilk
beş anlamlı satır içinde herhangi bir yerde olabilir. Bu satır **öğretmen onayından sonra**
eklenir.

```markdown
approved: true

# <Ders> — Araştırma Fişi

## Kaynaklar
- almaany: <madde bağlantısı> (Arapça-Arapça)
- TDK: <madde bağlantısı>
- Basın: <yayın adı + bağlantı>
- Ayet: <sure:ayet>
- Hadis: <kitap + numara>

## 1. <hedef> — <kind>
- Kök: ...
- Sarf: mazi — muzari — masdar
- Metindeki anlam: ...
- Seçilen anlamlar (kaynak + gerekçe):
  1. ...
  2. ...
- Deyim/atasözü: ... (kaynak)
- Basın: ... (kaynak)
- Ayet/hadis: ... (referans)
- Eş/zıt: ...
- Harf-i cer: ...
- Kullanım notu: ...
- Sorular: A2 ... / B1 ...

## Doğrulanamayanlar
- ...

## Onay
- Kart sayısı: N; satır sayısı: N; işaret sayısı: N.
```

Son kontrol: her seçilen anlamın kaynağı, her ayet/hadisin referansı ve her basın örneğinin
yayını yazılı mı? Yazılı olmayan bilgi karta girmez.
