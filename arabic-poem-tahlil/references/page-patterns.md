# Sayfa kalıpları

## 1. Boyutlandırma

| Şiir | Bölüm | Not |
|---|---|---|
| 1–8 satır | 3–4 | Giriş, metin + satır okuması, yorum, kaynaklar |
| 9–25 satır | 4–6 | Yapı, tematik katman, zor yerler, kaynaklar |
| Uzun / çok katmanlı | 6–8 | Etkinlik/quiz yalnızca istek varsa |

**Kural:** Bölüm sayısı şiirden gelir. 6 satırlık şiire 13 bölüm, malzemeyi değil şablonu büyütür.

## 2. Omurga

```
Kapak (başlık, şair, divan/yıl, kısa giriş)
  └─ istenirse portre + 4–5 maddelik biyografi
İçindekiler
1. Metin ve yapı
2. Satır satır / tematik okuma
3. Zor yerler (2–4 madde)
4. Yorum / sonuç
Kaynaklar
```

## 3. Alıntı kutusu (varsayılan)

Blok başına **tek kutu**; her satırı ayrı kutuya koyma.

- Arapça ve Türkçe **ortalanır**; sağa/sola yaslama yok.
- Arapça: **Amiri** (yerel `assets/fonts/amiri-*.woff2`), 2 rem/700, satır aralığı 1.9.
- Türkçe: **Georgia**, 1.05 rem, italik değil; üstünde ince altın çizgi.
- Kutu: krem degrade, altın çerçeve, 14 px köşe, yumuşak gölge, üstte altın vurgu.
- Mobil: Arapça 1.55 rem, Türkçe .98 rem.

```css
@font-face{font-family:"Amiri";src:url("assets/fonts/amiri-regular.woff2") format("woff2");font-weight:400;font-display:swap}
@font-face{font-family:"Amiri";src:url("assets/fonts/amiri-bold.woff2") format("woff2");font-weight:700;font-display:swap}

.quote{
  position:relative;background:linear-gradient(180deg,#fffdf7,#f7eeda);
  border:1px solid #d8c39a;border-radius:14px;
  padding:32px 36px 28px;margin:22px 0 20px;
  box-shadow:0 10px 30px rgba(90,70,35,.10),inset 0 0 0 3px rgba(255,255,255,.55);
}
.quote::before{
  content:"";position:absolute;left:26px;right:26px;top:0;height:3px;
  background:linear-gradient(90deg,transparent,#b08c46,transparent);
}
.quote .ar{
  direction:rtl;text-align:center;margin:0 auto 10px;
  font-family:"Amiri","Scheherazade New",Georgia,serif;
  font-size:2rem;line-height:1.9;font-weight:700;color:#233a2c;
}
.quote .tr{
  text-align:center;margin:18px auto 0;padding-top:16px;
  border-top:1px solid rgba(150,116,58,.35);
  font-family:Georgia,serif;font-style:normal;
  font-size:1.05rem;line-height:1.75;color:#5f5748;
}
@media(max-width:720px){
  .quote{padding:24px 20px 20px;border-radius:12px}
  .quote .ar{font-size:1.55rem;line-height:1.8}
  .quote .tr{font-size:.98rem;margin-top:14px;padding-top:12px}
}
```

```html
<div class="quote">
  <p class="ar">…</p>
  <p class="ar">…</p>
  <p class="tr">…</p>
</div>
```

Kutu sayısı şiirin bloğuna göre; çok alıntı varsa kutuyu değiştirme, **yorumu** çeşitlendir.

## 4. Renk kodu

- **Yeşil / düz metin:** metnin söylediği.
- **Turuncu / etiketli:** yorum, çağrışım, eleştirmen okuması.
- Bu ayrım sayfa boyunca tutarlı olmalı.

## 5. Mobil ve tek dosya

- Tek kolon; 16 px taban; 44 px dokunma hedefi.
- Sabit ses çubuğu varsa `body { padding-bottom: 100px }`.
- Tek dosya istenirse:
  - görselleri 800 px, JPEG q≈4;
  - sesi 96 kbps MP3;
  - base64 göm;
  - `assets/` referansı bırakma.
- Dosya 3–5 MB'ı geçmesin; geçerse görsel sayısını azalt.

## 6. Ses paneli

- Yerel `<audio loop>`; YouTube IFrame API kullanma (`file://` hatası).
- ▶/❚❚, ses kaydırıcısı, mute.
- Panel `position: fixed`; **⠿** tutamacıyla sürüklenebilir; konum `localStorage`'da saklanabilir.
- Gizle/göster: sağ üstte **–** (`#musicHide`); gizlenince sağ altta **♪ Fon müziği** (`#musicShow`). `body.audio-hidden` sınıfı ve `localStorage` anahtarı `kudusAudioHidden`; gizlemek sesi durdurmaz.
- Varsayılan ses %20–25; autoplay tarayıcıda engellenir; ilk tıklamada başlat.
- “Şiiri dinle” gibi bir video düğmesi varsa, ona basınca fon müziği başlatma (çakışma).

## 7. Görsel

- Belgesel kare; postkart değil.
- Her görselin altında fotoğrafçı + lisans + kaynak.
- Tam kanama (full-bleed) yerine çerçeveli, küçük görseller.
- Yazdırmada `break-inside: avoid`.

## 8. AI kokusunu azaltma

- Her satıra aynı “Ne diyor?” kalıbını koyma.
- Gereksiz üçlü simetri, “işte tam da burada”, “bilinçli olarak” gibi ifadeleri azalt.
- Öğretmenin sesine yakın, sade cümleler; süslü metafor yığını yok.
- Sayfa “sunum” değil, “ders notu” gibi dursun.
