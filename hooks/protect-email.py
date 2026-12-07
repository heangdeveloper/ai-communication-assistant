#!/usr/bin/env python3
"""PreToolUse hook: block unauthorized external actions and access to secrets.

Registered for PreToolUse on Bash, Read, Edit, Write, MultiEdit, NotebookEdit, Grep,
Glob and every MCP tool (`mcp__.*`).

Rules (first match wins):

1. SECRET FILES: Read/Edit/Write/Grep/Glob/Bash/MCP access to `.env` (but not
   `.env.example`), credential, token, client-secret, key and certificate files,
   and `.ssh`, `.aws`, `.gnupg` or `secrets` directories -> deny.
2. SECRET DUMPS: `printenv`, bare `env`, `echo $SOME_SECRET` style commands -> deny.
3. EMAIL / CALENDAR MCP WRITES: send, reply, forward, delete, trash, modify,
   update, label, move, create-event, respond, accept, decline -> deny.
   Creating a *draft* -> ask (the user must confirm they asked for it).
   Read verbs (search, list, get, read, fetch, find, query) -> allowed.
   An unrecognized verb on a mail or calendar server -> ask.
4. FILESYSTEM MCP WRITES: write, edit, move, create, delete -> deny (read-only).
5. SHELL SENDS: mail command-line tools, smtplib, and curl/wget/Invoke-WebRequest
   style write requests to non-local hosts -> deny.

Everything else produces no output and exit 0, so normal operation is untouched.

Output: deny -> exit 2 with the reason on stderr (Claude Code feeds it back to
Claude). ask -> exit 0 with JSON `permissionDecision: "ask"`.
Audit: a metadata-only record (rule id and tool name) is written for each block or ask.
Nothing from tool input is logged.

Exit codes: 0 allow/ask, 2 deliberate block, 1 invalid input or internal error
(non-blocking, so a broken hook cannot stop normal work).
"""

from __future__ import annotations

import re
import sys
from typing import Any

from _common import EXIT_BLOCK, EXIT_OK, emit_json, fail, read_event, short_session, write_audit

SCRIPT = "protect-email.py"

# ---------------------------------------------------------------- secret files
SENSITIVE_BASENAME = re.compile(
    r"""^(?:
        \.env(?:\.(?!example$|sample$|template$|dist$)[\w.\-]+)?   # .env, .env.local; not .env.example
      | credentials?(?:[_.\-][\w.\-]*)?\.json
      | (?:[\w.\-]*[_\-])?tokens?(?:[_.\-][\w.\-]*)?\.json
      | client_secrets?[\w.\-]*\.json
      | service[_\-]?account[\w.\-]*\.json
      | id_(?:rsa|dsa|ecdsa|ed25519)(?:\.pub)?
      | [\w.\-]+\.(?:pem|key|p12|pfx|jks|keystore)
      | \.netrc | \.pgpass
    )$""",
    re.I | re.X,
)
SENSITIVE_DIRS = {".ssh", ".aws", ".gnupg", "secrets"}
PATH_KEYS = ("file_path", "path", "paths", "notebook_path", "glob", "pattern", "directory", "source", "destination")

SECRET_DUMP = [
    re.compile(r"\bprintenv\b", re.I),
    re.compile(r"(?:^|[;&|]\s*)env\s*(?:$|[;&|])"),
    re.compile(r"\b(?:Get-ChildItem|gci|dir|ls)\s+env:", re.I),
    re.compile(r"\b(?:echo|printf|Write-Output|Write-Host)\b[^\n]*\$\{?\w*(?:SECRET|TOKEN|PASSWORD|API_KEY|PRIVATE_KEY)", re.I),
    re.compile(r"\$env:\w*(?:SECRET|TOKEN|PASSWORD|API_KEY|PRIVATE_KEY)", re.I),
]

# --------------------------------------------------------------- shell sends
MAIL_CLI = re.compile(r"(?:^|[\s;&|(])(?:sendmail|mailx?|mutt|msmtp|swaks|ssmtp)\b|\bsmtplib\b", re.I)
HTTP_CLIENT = re.compile(r"\b(?:curl|wget|Invoke-WebRequest|Invoke-RestMethod|iwr|irm|http|https)\b", re.I)
HTTP_WRITE = re.compile(