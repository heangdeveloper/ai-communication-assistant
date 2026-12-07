---
name: agent-team-review
description: Translate and quality-review a text using an agent team (translation, grammar and quality-review teammates) when Claude Code agent teams are enabled, or the same roles as ordinary subagents when they are not. Use for important multilingual content that needs parallel review, or to demonstrate agent teams.
argument-hint: "<target language> <text>"
disable-model-invocation: true
---

# Agent Team Review

## Purpose

Run a translation through three separate roles, each in its own context, and merge the results in the main session:

```text
Main session (lead)
   |-- Translation teammate     -> produces the translation
   |-- Grammar teammate         -> checks target-language grammar and tone
   '-- Quality-review teammate  -> checks accuracy against the source
          |
          v
   Main session -> final result
```

The skill has two modes. **Team mode** uses Claude Code's experimental agent teams, where teammates are separate sessions that message each other and the lead. **Fallback mode** uses ordinary subagents, which report only to the main session. Never describe fallback behavior as teammate or cross-session messaging.

This skill is manual-only (`disable-model-invocation: true`) because teams use many more tokens than a single session.

## When to use

- Important text where an independent second and third check is worth the extra cost.
- Demonstrating agent teams.

For routine translation use `translation-workflow`.

## Required inputs

| Input                        | If missing             |
|------------------------------|------------------------|
| Text                         | Ask for it             |
| Target language (km, en, ko) | Ask one short question |
| Register / audience          | Mirror the source      |

Request: $ARGUMENTS

## Step 0: choose the mode (do not skip)

Team mode requires **all** of these:

1. The environment variable `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` is `1` (in the shell environment, or in the `env` block of a settings file that applies to this session).
2. The session is **interactive**. In non-interactive `-p` mode Claude does not spawn teammates, and a named subagent runs as an ordinary subagent.
3. You are the lead (main session), not a teammate. Teammates cannot spawn teams.

Check (1) by reading the settings files (`.claude/settings.json`, `.claude/settings.local.json`) and the environment. If any condition is not met, use **fallback mode** and tell the user which condition failed. If the lead cannot confirm a team actually formed (teammate rows in the agent panel, messages delivered), report that team mode could not be confirmed.

Note: with agent teams enabled, a subagent that Claude names while delegating launches as a teammate. That is the intended behavior in team mode; in fallback mode, do not name the subagents.

## Team mode

1. **Spawn** three teammates using the project's agent definitions and predictable names, with a self-contained spawn prompt each (teammates do not see this conversation):
    - `translator-tm` using the `translator` definition: translate the text; write the result to its report message; do not edit files.
    - `grammar-tm` using the `grammar-reviewer` definition: wait for the translation from `translator-tm`, then check grammar, orthography and register of the target text; report corrections only.