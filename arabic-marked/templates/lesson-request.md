---
# Lesson request — fill this in and give it to the agent.
# Lines starting with # are comments.
title: <lesson title>
source_type: video           # video | poem | prose | dialogue | song | lecture
author: <author / speaker / series>
source: <book / album / episode / channel>
video_url:                   # optional if you already have a text
text_file:                   # optional normalized text
output_dir: lessons/<slug>
port: 8766
autosave: required           # required for real correction/marking sessions
tool_url:                    # filled by the agent: http://127.0.0.1:<port>/marking-tool.html?lesson=<slug>
---

## Video / audio

URL:
Language: ar

## Metin

<!--
One unit per line: a poem line, a sentence, or a dialogue turn.
The teacher corrects the transcript in stage 1 of the marking tool, then marks
the target items in stage 2.
Do not nest brackets.
-->

## Düzeltme

<!--
Optional. List lines you suspect the ASR got wrong; the teacher decides in the
tool's correction stage. The agent must not fix them silently.
Examples:
- 1. satır: "داخلَ" → "داخِلَ" (hareke)
- 7. satır: "أهجس" doğru; "أهجسُ" olarak harekelenmeli
- 14. satır: şair adı mı, kelime mi? kontrol edilsin
-->

## Çeviri

<!-- Optional. One Turkish line per text line, same order. The agent translates if empty. -->

## Notlar

<!--
Optional notes for the marking pass. The teacher still decides every boundary.
Examples:
- 10. satırda iki geçiş var; ilk geçiş esas alınsın.
- Şu kelime tek parça mı, iki parça mı? Öğretmen işaretlerken karar verecek.
-->

## Review gate

Autosave: pending                         # pending → server running → source/oturum-yedegi.json written
Corrections reviewed: pending             # pending → reviewed in the tool → duzeltmeler.json exported
Marks: teacher will mark with the tool    # never chosen by the agent
Manifest approval: pending                # pending → approved (fill approved_by/approved_at in manifest.json)
