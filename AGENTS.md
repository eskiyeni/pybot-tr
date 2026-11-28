# PyBot Turkish Localization Project

## Overview
This project aims to fully localize and culturally adapt PyBot for Turkish-speaking users. Rather than a literal translation, the goal is a native feel, adhering to Turkish linguistic norms and cultural contexts.

## Objectives
- Comprehensive cultural adaptation of dialogue and knowledge bases.
- Implementation of `tr-TR` locale standards (Date: `DD.MM.YYYY`, Time: `HH:mm`, Decimal: `,`, Thousands: `.`, Currency: `₺`).
- Full support for Turkish character sets (ç, ğ, ı, İ, ö, ş, ü).
- Correct handling of Turkish-specific case folding (I $\rightarrow$ ı, İ $\rightarrow$ i).
- Maintaining UI/UX stability despite potentially longer Turkish strings.
- Preserving all original technical identifiers, API contracts, and underlying business logic.

## Architecture & Component Responsibilities
PyBot is a rule-based system. Its intelligence depends heavily on:
- `bot/understanding/`: Parses and normalizes input.
    - `lexicon.py`: Maps common words and chat-speak to internal triggers.
    - `normalize.py`: Cleans input and handles morphological normalization.
- `bot/knowledge/`: Stores factual data and entity definitions.
- `bot/compose/`: Generates the actual response strings.
- `bot/modules/`: Orchestrates which components are triggered and how they interact.

## Turkish Language Adaptation Rules
- **Agglutination**: Turkish is highly agglutinative. Normalization must account for suffixes without breaking the base meaning.
- **Case Folding**: Must use Turkish-aware lowercase/uppercase conversions.
- **Tone**: Ensure the tone remains consistent with the persona—helpful, conversational, yet structured.

## Development Workflow
1. **Analysis**: Identify English strings in code or data files.
2. **Localization**: Translate and adapt strings.
3. **Validation**: Test triggers in `bot/understanding/` to ensure they still fire correctly after normalization changes.
4. **Integration**: Apply changes to `bot/compose/` for the final output.

## Git Workflow & Synchronization
The project utilizes a fork-based workflow. All changes are pushed to `origin` (personal fork) and never directly to `upstream` (original repository).

### commit Process
Commits are performed after every logically independent development task.
1. **Review**: Inspect all modified files and the complete diff.
2. **Validate**: Run applicable tests and consistency checks.
3. **Secret Scan**: Thoroughly scan staged and unstaged files for API keys, passwords, `.env` files, and other sensitive data.
4. **Stage**: Add only verified and relevant files.
5. **Commit**: Use Conventional Commits prefixes:
    - `feat:` New functionality/localization addition.
    - `fix:` Bug fixes in logic or translations.
    - `refactor:` Internal code restructuring.
    - `docs:` Updates to documentation (`README.md`, `AGENTS.md`).
    - `test:` Addition or modification of tests.
    - `chore:` Routine maintenance.
6. **Push**: Immediately push the commit to `origin` on the `main` branch.

### Security Policy (Highest Priority)
NEVER commit or push sensitive information. This includes API keys, tokens, passwords, SSH keys, database strings, and `.env` files. 
- If a secret is detected in staged changes, the commit MUST be aborted.
- Use `.gitignore` to prevent tracking of secret files.
- If a secret was previously committed, report it immediately for credential rotation.

### Conflict Resolution & Maintenance
- Maintain a clean history. Avoid force-pushing without explicit authorization.
- Resolve merge conflicts with `upstream` carefully to avoid reverting localization work.
- Regularly synchronize with `upstream/main` to incorporate core improvements.


## Current Status (Last Sync: 2026-11-28)
- [x] Initial Analysis.
- [x] Basic CLI localization (`pybot.py`).
- [x] README.md translated.
- [x] Lexicon foundation laid.
- [x] Normalize module adapted for Turkish vowels.
- [ ] `bot/knowledge/` localization (Restarting).
- [ ] `bot/compose/` localization (Pending).
- [ ] Agglutination refinement in `normalize.py` (Pending).
- [ ] Final Audit & Verification (Pending).

## Technical Notes
- **Normalization Strategy**: Simplified inflection system implemented in `normalize.py` to balance precision and recall.
- **Knowledge Base**: Mostly consists of Python dictionaries/lists. Translation should focus on keys that act as labels and values that are displayed to the user.
