# Mini Örnek Ders

Üç kartlık çalışan örnek: fiil, kalıp ifade ve isim. Arapça metin üç satırdır ve
her satırda bir `<mark>` hedefi vardır.

- Kart sayısı: **3**
- Satır sayısı: **3** (her satırda 1 `<mark>`)
- Öğrenme kimliği: `alp:mini:learned`

## Kartlar

| # | Tür | Hedef | Kaynak |
|---|---|---|---|
| 1 | `verb` | `رَاعَى / يُرَاعِي` | `küçük-prenses-öğretim-paneli.html`, kart 2 |
| 2 | `pattern` | `مِنَ الْأَفْضَلِ أَنْ / أَلَّا` | `docs/ornek-kart-kalip-ifade.html` |
| 3 | `noun` | `عِنَايَة (عَنَى / يَعْنِي)` | `küçük-prenses-öğretim-paneli.html`, kart 3 |

## Build

```bash
python scripts/build.py examples/mini.json examples/mini.html
```

Beklenen: komut `examples/mini.html` yolunu yazar ve dosyayı üretir.
`build.py` onay dosyasını önce kanonik `examples/research.md` yolunda arar; bu
dosya varsa o kazanır. Kanonik dosya yoksa örnek düzendeki
`examples/mini-research.md` dosyasına düşer. Onay satırı yoksa HTML üretilmez.

## Statik kontrol

```bash
python scripts/check.py examples/mini.json examples/mini.html
```

Beklenen çıktı: `OK`

## Numaralandırma

### Kart 1 — Fiil

| Numara | Blok |
|---|---|
| 1 | Cümle |
| 2 | Kart Başlığı |
| 3 | Sarf (Mazi — Muzari — Masdar) |
| 4 & 5 | Anlam ve Eş/Zıt Anlamlılar |
| 6 | Harf-i Cer |
| 7 | Kullanım Notu |
| 8 | Metindeki Anlamıyla Örnekler (A2–B2) |
| 9 | Arapça Sözlüklerde «رَاعَى / يُرَاعِي» Fiilinin Anlamları |
| 10 | Ek Kullanımlar (Basın · Ayet) |
| — | Ek Bilgi (numarasız) |
| 11 | Konuşma Soruları |

### Kart 2 — Kalıp İfade

| Numara | Blok |
|---|---|
| 1 | Cümle |
| 2 | Kart Başlığı (Olumsuz `أَلَّا` solda, Olumlu `أَنْ` sağda) |
| 3 | Yapı (olumsuz ve olumlu iki sütun) |
| 4 & 5 | Anlam ve Eş Anlamlılar (`ant` boş) |
| 6 | Harf-i Cer ve Edatlar (`مِنْ`, `أَنْ`, `أَلَّا`) |
| 7 | Kullanım Notu |
| 8 | Metindeki Anlamıyla Örnekler (A2–B2; iki sütun) |
| 9 | Arapça Sözlüklerde «مِنَ الْأَفْضَلِ أَنْ / أَلَّا» Kelimesinin Anlamları |
| 10 | Konuşma Soruları (Ek Kullanımlar yok) |

### Kart 3 — İsim / Masdar (kök: عَنَى)

| Numara | Blok |
|---|---|
| 1 | Cümle |
| 2 | Kart Başlığı |
| 3 | Sarf (Mazi — Muzari — Masdar) |
| 4 & 5 | Anlam ve Eş/Zıt Anlamlılar |
| 6 | Harf-i Cer (`بِـ`) |
| 7 | Kullanım Notu |
| 8 | Metindeki Anlamıyla Örnekler (A2–B2) |
| 9 | Arapça Sözlüklerde «عِنَايَة (عَنَى / يَعْنِي)» Kelimesinin Anlamları |
| 10 | Ek Kullanımlar (Basın) |
| — | Ek Bilgi (numarasız) |
| 11 | Konuşma Soruları |

Not: Kart 3'ün 9. bloğu hem `عِنَايَة` hem de kök fiili `عَنَى` için verilen
sözlük maddelerini birlikte gösterir; maddeler paneldeki bloktan alınmıştır,
uydurma anlam eklenmemiştir.

Kural: olmayan opsiyonel blok numara almaz; numaralar boşluksuz kayar. Ek Bilgi
her zaman numarasızdır.

Örnek derste hadis maddesi yoktur: kitap + numara ile doğrulanamadığı için
numara uydurulmadı, madde dışarıda bırakıldı. Kullanılan ek kullanımlar basın
ve ayettir.

## QA

Task 9'da Playwright QA'sı ile:

```bash
node scripts/qa.js examples/mini.html qa
```

Bu komut masaüstü/mobil taşma, konsol hatası ve temel etkileşimleri denetler.
`qa/` çıktı klasörü `.gitignore` içindedir.

## Araştırma ve onay

- `examples/mini-research.md` ilk anlamlı satır olarak `approved: true` taşır.
- Seçilen anlamlar, kaynaklar, ayet referansları ve doğrulanamayan noktalar
  aynı dosyada listelenmiştir. Doğrulanamayan hadis maddesi dışarıda bırakılmıştır.
