approved: true

# Mini Örnek Ders — Araştırma Fişi

Bu dosya `examples/mini.json` için onaylanmış araştırma özetidir. Kart içerikleri
uydurulmadı; aşağıdaki kaynak dosyalardaki kartlardan çıkarıldı. Bu görevde
almaany'ye yeniden erişilmedi; sözlük maddeleri öğretmenin panelindeki
Arapça-Arapça sözlük bloğundan alındı.

## Kaynaklar

- `C:\Users\<user>\OneDrive\Desktop\küçük-prenses-sali\küçük-prenses-öğretim-paneli.html`
  - Kart 1 (statik panelde kart 2, `#card-2`): `رَاعَى / يُرَاعِي`
  - Kart 3 (`#card-3`): `عِنَايَة (عَنَى / يَعْنِي)`
- `C:\Users\<user>\OneDrive\Desktop\küçük-prenses-sali\docs\ornek-kart-kalip-ifade.html`
  - Kalıp kartı: `مِنَ الْأَفْضَلِ أَنْ / أَلَّا`

## 1. Fiil kartı — `رَاعَى / يُرَاعِي`

- Kök: `ر-ع-ي`; III. bab.
- Sarf: `رَاعَى` (mazi) — `يُرَاعِي` (muzari) — `مُرَاعَاة` (masdar).
- Metindeki anlam: “şartlarını gözetmek, dikkate almak”.
- Seçilen sözlük anlamları (paneldeki sözlük bloğu):
  1. İşin sonunu gözetmek, sonuçlarını hesaba katmak.
  2. Ailesinin geleneklerini dikkate almak.
  3. Birine kulak vermek, can kulağıyla dinlemek.
- Ek kullanımlar:
  - Basın: `دَعَتِ الْمُنَظَّمَةُ إِلَى مُرَاعَاةِ حُقُوقِ الْإِنْسَانِ فِي الْمَنَاطِقِ الْمُنْكُوبَةِ.`
    (panelde basın örneği; belirli bir yayın adı verilmemiş).
  - Ayet: `فَمَا رَعَوْهَا حَقَّ رِعَايَتِهَا` — Hadîd 57:27.
- Doğrulanamayan nokta: Basın örneğinin kaynak yayını panelde belirtilmemiş;
  bu yüzden `src` boş bırakıldı. Hadis örneği kitap + numara ile
  doğrulanamadığı için numara uydurulmadı; madde dışarıda bırakıldı.

## 2. Kalıp kartı — `مِنَ الْأَفْضَلِ أَنْ / أَلَّا`

- Kaynak: `docs/ornek-kart-kalip-ifade.html` (Sefiller 1. bölüm, 14. kart örneği).
- Yapı: olumlu `مِنَ الْأَفْضَلِ + أَنْ + fiil-i muzari mansub`;
  olumsuz `مِنَ الْأَفْضَلِ + أَلَّا + fiil-i muzari mansub`.
- `أَلَّا = أَنْ + لَا`.
- Anlam: bir şeyi yapmanın ya da yapmamanın daha iyi olacağını söyleme kalıbı.
- Eş anlamlı kalıplar: `مِنَ الْأَحْسَنِ أَنْ` / `مِنَ الْأَجْدَرِ أَنْ`.
- Zıt anlam: yerleşik bir zıt kalıp yok; `ant` boş bırakıldı.
- Edatlar: `مِنْ` (harf-i cer + mecrur isim), `أَنْ` (masdar/nasb edatı +
  muzari), `أَلَّا` (olumsuz fiil yuvası).
- Soru: Yalnızca A2 sorusu alındı; kaynak sayfadaki B1 sorusu kalıbın doğal
  kullanımına uymadığı için çıkarılmıştı, zorlama soru yazılmadı.
- Doğrulanamayan nokta: Kalıbın ayrı bir sözlük maddesi yok. İki “anlam”
  maddesi sözlükten değil, kalıbın olumlu ve olumsuz yapısından türetildi;
  bunların örnek cümleleri kalıbın iki kullanımını gösteren özgün cümlelerdir.

## 3. İsim kartı — `عِنَايَة`

- Kök: `ع-ن-ي` (يائي); masdar.
- Sarf: `عَنَى` (mazi) — `يَعْنِي` (muzari) — `عِنَايَة` (masdar).
- Metindeki anlam: “özen, ilgi, bakım”.
- Seçilen sözlük anlamları (paneldeki sözlük bloğu):
  1. Bir işin onu meşgul etmesi, derdine düşürmesi.
  2. Bir şeyi kastetmek, onu demek istemek.
- Ek kullanımlar:
  - Basın: `نُقِلَ الْمُصَابُ إِلَى غُرْفَةِ الْعِنَايَةِ الْمُرَكَّزَةِ بَعْدَ الْحَادِثِ.`
    (panelde basın örneği; belirli bir yayın adı verilmemiş).
- Sözlük kapsamı: Panelin sözlük bloğu hem `عِنَايَة` hem de kök fiili
  `عَنَى` için verilen maddeleri birlikte gösterir; maddeler bu hâliyle alındı,
  yeni anlam uydurulmadı. Basın örneğinin kaynak yayını belirtilmemiş; `src`
  boş bırakıldı. Hadis örneği kitap + numara ile doğrulanamadığı için madde
  dışarıda bırakıldı; numara uydurulmadı.
- Kök uyarısı: Aynı harflerle yazılan `عَنَا / يَعْنُو` (واوي) kökü ayrıdır ve
  “boyun eğmek, zelil olmak” alanına aittir; `عِنَايَة` ile karıştırılmamalıdır.

## Onay

- Kart sayısı: 3 (fiil, kalıp, isim).
- Kaynak satır sayısı: 3; her satırda bir `<mark>` hedefi.
- Tüm Arapça metinler tam harekeli tutuldu.
