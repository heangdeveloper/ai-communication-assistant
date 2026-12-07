---
name: translation-workflow
description: Translate text among Khmer, English and Korean with independent review. Runs language-detector, translator and translation-reviewer in sequence and returns the corrected final translation. Use for any request to translate, convert or render text between km, en and ko.
argument-hint: "[target language] <text to translate>"
---

# Translation Workflow (Workflow A)

## Purpose

Produce a faithful, natural translation that preserves meaning, tone, names and numbers, and that an independent reviewer has checked. This skill runs in the main session and delegates each step to a subagent with the Agent tool. Do not use `context: fork`; subagents cannot spawn other subagents.

## When to use

- The user asks to translate, localize or "say this in" Khmer, English or Korean.
- A translation step is needed inside a larger task (for example a multilingual email).

Do not use it for proofreading in one language (use `grammar-review`) or for languages outside km/en/ko.

## Required inputs

| Input                              | Source                           | If missing                                                                                     |
|------------------------------------|----------------------------------|------------------------------------------------------------------------------------------------|
| Text to translate                  | `$ARGUMENTS` or the conversation | Ask once                                                                                       |
| Target language                    | `$ARGUMENTS` or context          | Ask one short question, unless obvious (Khmer text with no stated target -> ask; do not guess) |
| Source language                    | Detected                         | Detected by language-detector                                                                  |
| Register (formal/neutral/informal) | User, else mirror the source     | Use the detector's formality result                                                            |

Request: $ARGUMENTS

## Step-by-step

1. **Intake.** Identify the text and the target language. Keep the text exactly as provided; do not edit it.
2. **Detect.** Delegate to `language-detector` with the full text. Read its result: primary language, mixed segments, formality, tone, flags. If the user supplied a source language that contradicts the detection, tell the user and follow the evidence only if confidence is high.
3. **Check support.** Supported pairs: km<->en, km<->ko, en<->ko. If the source equals the target, stop and say so. If either language is outside km/en/ko, stop and say which.
4. **Translate.** Delegate to `translator` with: the full text, source language, target language, register, tone, anything to preserve exactly (names, numbers, terms), and any mixed-language notes from the detector. For km<->ko, request a direct translation, not via English.
5. **Review.** Delegate to `translation-reviewer` with the original text, the translator's output, both languages and the register. The reviewer must be a separate agent from the translator.
6. **Resolve.** If the verdict is `PASS`, use the translation as is. If `PASS WITH CORRECTIONS`, apply the reviewer's corrections. If `FAIL` or any critical issue, send the reviewer's issue list back to `translator` once, then re-review once. If it still fails, return the best version and list the unresolved issues.
7. **Final check (main agent).** Confirm every name, number, date, currency, URL and email address matches the source; the register is consistent; nothing was added or dropped.
8. **Return** the final translation.

Steps 2 -> 5 are dependent, so run them strictly in sequence. For several independent passages, you may run separate pipelines in parallel and merge the results.

## Agent delegation

| Step   | Agent                | Brief must include                                      |
|--------|----------------------|---------------------------------------------------------|
| 2      | language-detector    | Full text                                               |
| 4      | translator           | Text, src, tgt, register, preserve-list, detector notes |
| 5      | translation-reviewer | Original, translation, src, tgt, register               |
