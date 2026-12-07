---
name: meeting-prep-workflow
description: Prepare a brief for an upcoming meeting. Optionally reads the event from Google Calendar (read-only MCP), researches the topic, and condenses everything into an agenda, background, questions and risks. Use when the user asks to prepare for, get ready for or brief them on an upcoming meeting.
argument-hint: "<meeting title/date or details> [output language]"
---

# Meeting Preparation Workflow (Workflow D)

## Purpose

Give the user a one-page brief before a meeting: objective, attendees, agenda, background with sources, questions to ask, decisions needed, risks and materials to bring. It must work with only the details the user types; calendar access is optional.

## When to use

- "Prepare me for tomorrow's meeting with X", "brief me on the budget review".
- The user supplies meeting details (title, time, attendees, agenda, documents).

Do not use it to summarize a meeting that already happened (use `meeting-summary`).

## Required inputs

| Input                                                      | If missing                                                                                          |
|------------------------------------------------------------|-----------------------------------------------------------------------------------------------------|
| Meeting identity: title, date/time or a calendar reference | Ask once                                                                                            |
| Attendees, agenda, goal                                    | Take from the calendar event if available; else use what the user typed; else ask only for the goal |
| Topic or documents to research                             | Use the meeting title/agenda; ask whether there are files to read                                   |
| Output language                                            | Language of the request                                                                             |

Request: $ARGUMENTS

## Step-by-step

1. **Intake.** Identify the meeting and goal. Record what is known and what is missing.
2. **Calendar (optional).** Only if a Google Calendar MCP server is configured and authenticated in this session (see `docs/mcp-setup.md` once available): search read-only for the event and retrieve title, time, attendees, description, location and linked documents. Never create, edit, accept or delete events. If the server is missing, not authenticated, or returns nothing, say "Calendar not available; using the details you provided" and continue.
3. **Research.** Delegate to `researcher` with the topic, the purpose (meeting preparation), the attendee and agenda details, approved files to read, scope limits and the output language. It returns findings with references and confidence labels. Skip this step when the user gave no topic that needs research and no documents; the brief can be built from the details alone.
4. **Brief.** Delegate to `meeting-summarizer` in **preparation mode** with the meeting details, calendar data (if any) and the researcher output. It returns the preparation brief.
5. **Verify (main agent).** Every background claim carries a source or is marked `suggestion`; times, names and dates match the calendar or user input; no invented attendees or agenda items; language as requested.
6. **Return** the brief and a one-line note on what was used (calendar yes/no, research yes/no).

Steps 3 and 4 are dependent. If there are several independent research questions, run several `researcher` calls in parallel and merge before step 4.

## Agent delegation

| Step   | Agent / tool                          | Brief must include                                       |
|--------|---------------------------------------|----------------------------------------------------------|
| 2      | Calendar MCP (read-only), optional    | Event search terms, date window                          |
| 3      | researcher                            | Topic, purpose, details, approved files, scope, language |
| 4      | meeting-summarizer (preparation mode) | Details, calendar data, research output, language        |

## Expected output

```text
MEETING: <title, date/time, location, attendees>
OBJECTIVE: <one sentence>
AGENDA: <numbered items, with times if known>