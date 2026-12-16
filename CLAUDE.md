# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Hacker-Hunter is a Turkish-language, terminal-based hacking adventure game ("Vigilante: Network"). Game text, identifiers and comments are in Turkish; keep new code consistent.

## Commands

Python 3.9+ with one dependency, Textual (pinned in `requirements.txt`, installed in `.venv`). There is no build step or linter.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

```bash
.venv/bin/python main.py
```

```bash
.venv/bin/python -m unittest discover -s tests
```

A single file or test: add `-p test_ekran.py` or `-k <name>`. With system Python the screen tests (`test_ekran.py`) are skipped and the rest still run.

Run the game from the repo root: `save_data.json` and `ayarlar.json` (typing speed) are resolved against the current directory. Story files are resolved next to `senaryo.py`.

**Tests.** `test_oyun.py` plays scripted games without a screen and compares the game path (checkpoints, inventory, final save) with `tests/altin/*.iz`; it must survive visual and wording changes. Regenerate (`IZ_YAZ=1`) only when game logic is meant to change. A new branch or prompt needs its inputs added to `TAM_OYUN` (or a new entry in `SENARYOLAR`), otherwise nothing reaches it. `test_ozellikler.py` covers shared commands, the actions the engine emits, speed, and the story rules below. `test_ekran.py` drives the real app with Textual's `Pilot` (clicks, typing, panels, menu).

## Architecture

- `senaryo.py`: the story engine. It never prints, reads input, sleeps or draws. `oyna(bolum, alt_bolum)` is a generator that yields actions as `(name, *args)`; the answers to `girdi` and `envanter_listesi` are passed back with `send()`. It returns `True` when the end of the game is reached. This is what lets a browser front end drive the same engine later.
- `oturum.py`: UI-free layer between engine and screen. It performs the save-side actions (`kaydet`, `envanter`, `envanter_listesi`), turns `motor`'s messages into `yaz` actions, emits `("envanter", items)` at start and after each addition, and deletes the save when the game ends. Front ends and tests use `oturum.oyna`, never `senaryo.oyna` directly.
- `ekran.py`: the Textual front end. `surdur()` calls the method `is_<action name>` for every action, so a new action type needs a method there. Also the boot sequence (`acilis()`, written as actions), menu, enlarge window and input widgets. Each game runs as an asyncio task that the menu button cancels. Story text is rendered with `Text.from_ansi`, never as Textual markup.
- `motor.py`: colors, typing speed, JSON save and inventory. It never prints: messages go to `motor.bildirimler`. Scale every delay with `motor.sure`.
- `main.py`: entry point only.
- `hikaye/bolum_N.json`: one chapter each, as a list of sub-chapters, each a list of steps.

**Story format.** Each step has one verb key: `yaz` (typewriter, optional `renk` such as `"YESIL+KALIN"`), `bas` (printed at once, supports `{KIRMIZI}` placeholders), `kart` (boxed `satirlar`), `panel` (`baslik`, `hedef`, `baglanti`; the status line), `harita` (the side map, also shown by the `harita` command), `sor` (command prompt), `enter`, `temizle`, `cubuk` (+`sn`), `bekle`, `envanter`, `kaydet`, `tekrar`, `basarisiz`. Text is `{"tr": ...}`; language-neutral text is a bare string.

**Prompts (`sor`).** The first matching entry of `secenekler` runs its `adimlar`, then the story continues with the step after the prompt. `tekrar` inside those steps asks again; `basarisiz` replays the sub-chapter. No match runs `yanlis` and asks again, unless `tek_sefer` is set, which returns to the enclosing prompt (used for the SSH password). Empty input is ignored (except at `ham` prompts, where it counts as an attempt). Input is stripped and lowercased unless `buyuk_kucuk` (keep case) or `ham` (keep as typed) is set. Conditions are substrings, combined with `hepsi`, `biri`, `tam` (exact) and `kelime` (minimum word count). Matching is loose, so option order matters (1.1 checks `-a`/`-t4` first).

**Command parts.** Every non-`ham` prompt has `parcalar`, the clickable pieces of the command: the parts of the answer (`ipucu[1]`) plus wrong ones, in scrambled order.

**Layout limits** (80-column window, enforced by tests): `harita` lines at most 30 characters; aligned lines (art, tables) in `yaz`/`bas` at most 42. Write a sentence as one string and let the screen wrap it.

**Shared commands.** `ipucu`, `envanter` and `harita` work at every prompt except `ham` ones, matched exactly before `secenekler`, and never save. `ipucu` walks the prompt's two-entry `ipucu` list: a pointer first, then the full command.

**Progression.** Sub-chapters and chapters follow file order: a new `bolum_4.json` is picked up with no code change. After the last chapter file `oyna` returns `True`, and `oturum` then deletes the save.

**Checkpoints** are explicit `kaydet: [next_bolum, next_alt]` steps at the end of a sub-chapter. `envanter` also rewrites the save.

**Save schema** is `{bolum, alt_bolum, envanter}`. `kayit_yukle` resets to a new game if a key is missing or the JSON is corrupt, so changing the schema discards existing saves. The engine keeps no state across sub-chapters; inventory lives only in the front end's save.

**Errors.** `VigilanteApp.oyna` catches `Exception`, shows it and returns to the menu. Ctrl+C quits.
