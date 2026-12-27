# savtuferda-skills

[@savtuferda](https://github.com/savtuferda) için Arapça öğretim materyalleri üreten [OpenCode](https://opencode.ai) skill'leri.

## Skill'ler

| Skill | Ne yapar |
| --- | --- |
| [`arabic-marked`](arabic-marked/SKILL.md) | Arapça video/sesi Whisper ile yazıya döker, düzeltme ve işaretleme oturumunu (autosave marking tool) yürütür; onaylı işaretleme manifestosuna kadar gider. |
| [`arabic-poem-tahlil`](arabic-poem-tahlil/SKILL.md) | Bir Arapça şiiri kaynak destekli yakın okumaya ve ders için öğretilebilir HTML tahlil sayfasına dönüştürür. |
| [`arabic-lesson-page`](arabic-lesson-page/SKILL.md) | İşaretli Arapça metinden, tek dosyalık ve Türkçe arayüzlü interaktif ders sayfası üretir (ilk sürüm). |
| [`savtuferda-lesson-page`](savtuferda-lesson-page/SKILL.md) | Ders sayfası akışının güncel sürümü. |
| [`arapca-kelime-panosu`](arapca-kelime-panosu/SKILL.md) | İşaretli Arapça metinden statik, interaktif Türkçe kelime öğretim panosu (kelime kartları) üretir. |

## Kurulum

Skill'leri OpenCode'nun kişisel skill dizinine kopyalayın:

```powershell
# Windows (PowerShell)
Copy-Item -Recurse .\* "$env:USERPROFILE\.config\opencode\skills\"
```

```bash
# macOS / Linux
cp -r ./* ~/.config/opencode/skills/
```

## Gereksinimler

- **Python 3.12** — build/check script'leri.
- **Node.js** — `check.js` / `qa.js` script'leri.
- **Playwright** — `arapca-kelime-panosu` tarayıcı QA'sı ve ders sayfası kontrolleri için:

  ```bash
  cd arapca-kelime-panosu
  npm install
  npx playwright install chromium
  ```

- **Faster-Whisper** — `arabic-marked` transkripsiyon adımı için kurulu bir Python ortamı (ayrıntılar için `arabic-marked/SKILL.md`).
