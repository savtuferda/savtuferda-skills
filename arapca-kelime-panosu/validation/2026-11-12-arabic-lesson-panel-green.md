# arabic-lesson-panel — GREEN/REFACTOR validation

Tarih: 2026-11-12
Skill kökü: `C:\Users\<user>\.config\opencode\skills\arabic-lesson-panel`
Test metni: `lessons/_green-test/metin.md`
RED çıktısı: `lessons/_red-test/ders-panosu.html`

## 1. RED — skill olmadan taban çizgisi

Taze bir ajan, skill'den söz edilmeden ve skill klasörü geçici olarak devre dışı bırakılarak aynı işaretli metinle çalıştırıldı.

Ürettiği sayfa: `lessons/_red-test/ders-panosu.html` (tek dosya, inline CSS/JS).

Gözlenen eksikler:

- **Araştırma yok:** Anlamlar yalnızca ajanın kendi bilgisine dayanıyor; sözlük, almaany, ayet/hadis veya basın kaynağı yok.
- **Onay kapısı yok:** `research.md` yok; `approved: true` kavramı yok; üretim doğrudan başlıyor.
- **Kaynak izi yok:** Hangi anlamın hangi kaynaktan geldiği yazılmıyor; “sözlük alıntısı değil” deniyor.
- **Belirsizlik yönetimi zayıf:** `كَانَ`'nın gizli öznesi için varsayım yapılıyor; metin değiştirilmiyor ama karar gerekçesi standart değil.
- **Doğrulama yok:** Şema, harekeli yazım, tekrar, çapa, kaynak denetimi yok.
- **Tarayıcı QA'sı var ama sınırlı:** Görsel taşma ve birkaç etkileşim kontrol edilmiş; konsol/taşma/erişim matrisi standart değil.
- **Kart yapısı serbest:** Kendi tasarımını kurmuş; bizim 1–11 numaralı sözleşme yok.

Bu, skill'in çözdüğü gerçek sorunları doğruluyor: kaynaksız anlam, onaysız üretim, denetimsiz çıktı.

## 2. GREEN — skill ile aynı iş

Aynı metin, skill açıkken taze bir ajana verildi. Metin tek satırda iki `<mark>` hedefi taşıyor:

- `رَاعَى`
- `حَاجَةٍ مَاسَّةٍ`

Sonuç:

1. Ajan `SKILL.md` ve üç referansı okudu.
2. İki kartlı `lesson.json` ve `research.md` üretti; kartlar aynı `line`/`sentence` değerini paylaştı.
3. **Onay kapısı çalıştı:**
   ```
   hata: approval: research.md başında 'approved: true' satırı yok
   exit=1
   lesson.html yok
   ```
4. Öğretmen onayı simüle edilip `approved: true` yazıldı.
5. Build:
   ```
   python scripts/build.py ...\lesson.json ...\lesson.html
   → ...\lesson.html (exit=0)
   ```
6. Check:
   ```
   python scripts/check.py ...\lesson.json ...\lesson.html
   → OK (exit=0)
   ```
7. QA:
   ```
   node scripts/qa.js ...\lesson.html ...\qa
   → Playwright: ...\node_modules\playwright\index.js (skill)
   → OK: no errors, no overflow. Screenshots in ...\qa (exit=0)
   ```
8. HTML'de 2 metin işareti, 2 kart çapası ve 2 kart doğrulandı.

### GREEN'in bulduğu talimat sorunları

- `SKILL.md` komutların skill kökünden çalıştığını söylüyordu; ders klasörü dışarıdayken mutlak yol gerektiği açık değildi. **Düzeltildi:** dış dersler için mutlak yol notu eklendi.
- `examples/mini-research.md` `رَاعَى` için “Kart 2” diyordu; `mini.json`'da kart 1. **Düzeltildi.**
- `pattern` kartları `أَنْ` almayan kalıplarda da `Olumlu أَنْ` rozeti/başlığı basıyordu. **Düzeltildi:** `structure.label`/`tag` veri odaklı; tek sütunlu `أَنْ` dışı kalıpta `YAPI`, rozet yok. Test eklendi.
- `qa.js` örnek derse özeldi (`رَاعَى`, 3 kart, `1 / 3`, A2). **Düzeltildi:** kart sayısı, arama terimi, seviye ve ilerleme sayfadan okunuyor; 1 ve 2 kartlık derslerle doğrulandı.
- Kaynak olarak verilen statik panel “kart 9” yanlış eşleşmişti; bu test talimatının hatasıydı, skill'in değil.

## 3. REFACTOR — kenar durumlar

| Senaryo | Beklenen | Sonuç |
|---|---|---|
| `<mark>` yok | Durmalı | `SKILL.md` girdi kapısı; `validate.py` mark/card sayısı |
| Aynı satırda iki `<mark>` | İki kart, tek kaynak cümle | GREEN testinde çalıştı; `check.py` kaynak cümleyi tekrar saymıyor |
| `أَنْ` almayan kalıp | Olumsuz zorlanmamalı; `YAPI` | Düzeltildi ve test edildi |
| Kaynak açılmıyor | Dışarıda bırak, raporla | `SKILL.md` durma noktası + `research.md` kaydı |
| Şüpheli hadis | Koymamalı | `research-protocol.md` kuralı; `extras.src` zorunlu |
| Yerleşik zıt anlam yok | `ant` boş | `validate.py` boş `ant` kabul ediyor; renderer satır basmıyor |
| Kalıba uymayan ikinci soru | Çıkarılmalı | `SKILL.md` kuralı; sorular 1–2 |

## 4. Kalan bilinen küçükler

Final review'a taşınan, bloklamayan maddeler:

- `.note` CSS sınıfı yeni `structure.note`/`harf.note` paragrafları için stillenmedi.
- `collapseAll` etiketi bireysel açmalardan sonra senkron kalmayabilir.
- Test modu açıkken yazdırma Türkçe çevirileri gizli tutuyor.
- `scroll-margin-top` ara genişliklerde yetersiz kalabilir.
- Bazı renderer yüzeyleri için birim testi yok (`.card-head`, `--card`, `data-tts`).
- `qa.js` "rarest term" fallback'i pratikte ölü.
- `mini.json`'daki `Buhârî - Müslim` kaynağı numara içermiyor; araştırma protokolü doğru formu gösteriyor.

## 5. Sonuç

Skill uçtan uca çalışıyor: girdi kapısı, zorunlu onay, build, statik denetim ve tarayıcı QA'sı gerçek bir ders üzerinde geçti. RED taban çizgisi, skill'in neden gerekli olduğunu gösterdi. Kalan maddeler final whole-branch review'da triyaj edilmeli.
