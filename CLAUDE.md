# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Hacker-Hunter is a Turkish-language, terminal-based hacking adventure game ("Vigilante: Network"). Game text, identifiers and comments are in Turkish; keep new code consistent.

## Commands

Plain Python 3.8+, standard library only. There is no build step, linter or test suite.

```bash
python3 main.py
```

Syntax check:

```bash
python3 -m py_compile main.py motor.py assets/*.py
```

Run from the repo root: the save file `save_data.json` is resolved against the current directory.

The game blocks on `input()` and sleeps on every printed character. To exercise one chapter headlessly, patch `time.sleep`, pipe the commands in, and run from a temp directory so the real save is not overwritten. This plays all of chapter 2:

```bash
repo=$PWD; (cd "$(mktemp -d)" && printf '%s\n' '' 'airmon-ng start wlan0' 'airodump-ng wlan0mon' '' '' 'aireplay-ng --deauth 0 -a 00:11:22:33:44:55 wlan0mon' '' '' 'echo x > uyari.txt' 'scp uyari.txt' '' '' | PYTHONPATH="$repo" python3 -c 'import time; time.sleep=lambda s:None; from assets import bolum_2; print(bolum_2.baslat(1))')
```

It should end by printing `(3, 1)`. "TERM environment variable not set" lines are harmless noise from `clear`.

## Architecture

- `main.py`: boot animation, main menu and `oyun_dongusu`, an iterative state machine over a `(bolum, alt_bolum)` pair.
- `motor.py`: engine shared by all chapters (colors, typewriter output, progress bar, JSON save, inventory). Importing it calls `terminali_hazirla()` (Windows ANSI setup).
- `assets/bolum_N.py`: one chapter each.

**Chapter contract.** `baslat(alt_bolum)` starts at the given sub-chapter, falls through the following ones on success, and returns the next `(bolum, alt_bolum)`. A sub-chapter function returning `False` makes `baslat` return the same pair, so the loop replays it. `(99, 1)` means the game is finished; `oyun_dongusu` then deletes the save. Adding a chapter takes a new module, a new branch in `oyun_dongusu`, and changing the previous chapter's return value; nothing is auto-discovered.

**Checkpoints** are written by the sub-chapter itself: `kaydet(next_bolum, next_alt)` just before `return True`. `baslat` and the main loop never save. `envantere_ekle` also rewrites the save (at the current checkpoint).

**Save schema** is `{bolum, alt_bolum, envanter}`. `kayit_yukle` resets to a new game if a key is missing or the JSON is corrupt, so changing the schema discards existing saves.

**Puzzles** are `while True` loops that accept commands by loose substring matching, not parsing. Because matching is loose, branch order matters (e.g. 1.1 rejects `-a`/`-t4` before accepting anything else).

**Errors.** `oyun_dongusu` catches `Exception` and returns to the menu. `KeyboardInterrupt` is only handled at the menu prompt; Ctrl+C inside a chapter exits with a traceback.
