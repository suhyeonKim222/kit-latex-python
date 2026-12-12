# AGENTS.md — Unattended Multi-AI Rules (`kit-latex-python`)

This repository follows the `AI_task` / `relay-hub` multi-agent orchestration rules.

## 1. Language Policy
- **English only**: Source code, LaTeX templates, inline comments, docstrings, identifiers, git commit messages, and terminal/log output MUST be written in English.
- **Korean only**: Final execution reports and user-facing summaries intended for the user MUST be written in Korean.

## 2. Strict Resume-Ready Workflow
Every agent invocation MUST follow this loop:
1. **Orient**: Read `STATE.md`, `REVIEW.md` (if present), `SPEC.md`, and `TASKS.md` before making any changes.
2. **Select ONE task**: Pick strictly **ONE** unchecked task (`- [ ] ...`) from `TASKS.md` per invocation.
3. **Implement & Verify**: Make minimal, clean changes and verify them with syntax checks, `pytest`, or CLI dry-run.
4. **Update State**:
   - Check off (`- [x]`) the completed item in `TASKS.md`.
   - Update `STATE.md` (`current_status`, `last_completed_task`, `next_task`, `known_blockers`, and `last_updated` in UTC ISO-8601 format).
5. **Commit & Exit Cleanly**: Commit verified changes on branch `auto/agent-work` and exit cleanly.

## 3. Unattended CLI Mode (Codex CLI & Agy CLI)
- **No interactive questions**: NEVER ask the user for clarification or confirmation. If blocked, document the exact blocker in `STATE.md` (`current_status: BLOCKED`) and exit cleanly.
- **Strictly 1 task per invocation**: Complete at most ONE unchecked task from `TASKS.md`, verify it, update `TASKS.md` and `STATE.md`, and stop immediately.
- **Branch isolation**: Unattended runs MUST operate exclusively on branch `auto/agent-work`. NEVER commit or push directly to `main` or `master`.
- **Cross-agent code review (`REVIEW.md`)**: If `REVIEW.md` contains `Verdict: CHANGES_REQUESTED`, address all `Critical` and `Warning` items before picking a new task from `TASKS.md`.

## 4. Zero-Cost & Quality Constraints
- **Zero-server-cost product**: Everything runs locally with standard Python (`matplotlib`, `pandas`/`csv`, `pytest`) and standard LaTeX (`pdflatex`/`xelatex` / Overleaf-compatible packages). Never introduce paid APIs or backend servers.
- **Secrets safety**: Never hardcode or commit API keys, tokens, or `.env` files.
