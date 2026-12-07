---
name: meeting-summary
description: Summarize meeting notes or a transcript into a summary, decisions, action items with owners and deadlines, and open questions, in Khmer, English or Korean. Delegates to meeting-summarizer. Use when the user provides notes or a transcript of a meeting that already happened.
argument-hint: "[output language] <meeting notes or transcript>"
---

# Meeting Summary

## Purpose

Convert raw meeting notes into a structured record that people can act on: what was discussed, what was decided, who does what by when, and what is still open. Nothing is invented; missing owners and deadlines are reported as `not stated`.

## When to use

- The user pastes notes or a transcript and asks for a summary, minutes or action items.
- A configured Meetings or notes source supplies the transcript and the user asks for a summary of it.

Do not use it to prepare for an upcoming meeting (use `meeting-prep-workflow`).

## Required inputs

| Input                            | If missing                                                                                                               |
|----------------------------------|--------------------------------------------------------------------------------------------------------------------------|
| Notes or transcript              | Ask for it                                                                                                               |
| Meeting date                     | Optional; needed only to resolve relative deadlines such as "next Friday". If absent, keep relative deadlines as written |
| Attendees                        | Optional; use names present in the notes                                                                                 |
| Output language                  | Default: the language of the notes (or the language the user wrote the request in if the notes are mixed)                |
| Detail level (brief or detailed) | Default: brief                                                                                                           |

Request: $ARGUMENTS

If the first word of the arguments names a language (`English`, `Khmer`, `Korean`), use it as the output language.

## Step-by-step

1. **Intake.** Locate the notes, output language, date and attendees. Do not edit the notes.
2. **Summarize.** Delegate to `meeting-summarizer` in **summary mode** with the full notes, date, attendees, output language and detail level.
3. **Verify (main agent).**
    - Every decision in the output is explicit in the notes; anything uncertain moved to open questions.
    - Every action item has an owner and a deadline or `not stated`; none were guessed.
    - Names, numbers and dates match the notes.
    - Output language is as requested.
4. **Optional translation.** If the user wants the summary in a language other than the notes' language and the summarizer did not already write in it, run `translation-workflow` on the final summary.
5. **Return** the summary.

For very long transcripts, split by topic or time segment, summarize segments in parallel, then ask one `meeting-summarizer` call to merge them into a single record. Steps 2 and 3 remain sequential.

## Agent delegation

| Step         | Agent                      | Brief must include                                                    |
|--------------|----------------------------|-----------------------------------------------------------------------|
| 2            | meeting-summarizer         | Mode `summary`, notes, date, attendees, output language, detail level |
| 4 (optional) | via `translation-workflow` | Final summary text, target language                                   |

## Expected output

```text
MEETING: <title / date / attendees or "not stated">
SUMMARY: <3-6 sentences>
DECISIONS:
1. <decision>
ACTION ITEMS:
| Owner | Task | Deadline |
|---|---|---|
OPEN QUESTIONS / RISKS:
- <item>
```

## Error handling

| Situation                                   | Action                                                                |
|---------------------------------------------|-----------------------------------------------------------------------|
| No notes                                    | Ask for them                                                          |
| Notes too fragmentary to identify decisions | Say so; list the discussed topics and mark decisions as none recorded |