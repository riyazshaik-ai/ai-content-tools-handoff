# AI content tools — local handoff candidate

**Status: partial, sanitized source for static reference.** This copy includes 19 of 21 Python modules, with private data and unclear examples removed. Two modules and the original endpoint README are not included. This is not a runnable or deployment-ready project.

## What is here

- `models/` and `strategy_kit/`: sanitized modules. Generic instruction blocks were retained where screened; selected prompt, fixture and integration branches were removed or disabled.
- [Tool inventory](TOOL-INVENTORY.md): what was included, what was held, and the role of each module in the original handoff.
- [Architecture and setup notes](ARCHITECTURE.md): observed historical code paths, dependencies and missing pieces.
- `.env.example`: the **empty** environment variable used in place of hard-coded keys. Other integration configuration is not provided.

## Before any repository import or execution

Use only for the approved private destination. Do not add the original archive, private evidence, live values, personal data or company integration code. Anything removed needs a separately approved, sanitized replacement. Restore only approved dependency wiring and validate with mocked adapters and synthetic fixtures before running anything. Use the organization's credential incident process for any original value that may have been real.

Every included module passed local Python AST parsing. No module was executed, imported, connected to a provider, or tested end to end. The local scanner checks for known and patterned disclosures; it is not a guarantee against undiscovered sensitive material. No license is added here.
