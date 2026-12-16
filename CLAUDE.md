# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Hacker-Hunter is a Turkish-language, terminal-based hacking adventure game ("Vigilante: Network"). Game text, identifiers and comments are in Turkish; keep new code consistent.

## Commands

Plain Python 3.8+, standard library only. There is no build step or linter.

```bash
python3 main.py
```

```bash
python3 -m unittest discover -s tests
```

Run the game from the repo root: `save_data.json` and `ayarlar.json` (typing speed) are resolved against the current directory. Story files are resolved next to `senaryo.py`.

**Golden tests.** `tests/test_oyun.py` plays scripted games and checks two files per scenario in `tests/altin/`:

- `*.txt`: whole screen output, final save and total sleep time. Any change to text, color or timing fails it.
- `*.iz`: only the game path (checkpoints, collected inventory, final save). It must survive visual and wording changes.

When a change is intended, regenerate and review the diff. Regenerate `.iz` (`IZ_YAZ=1`) only when game logic is meant to change.

```bash
ALTIN_YAZ=1 python3 -m unittest discover -s tests
```

A new branch or prompt in the story needs its inputs added to `TAM_OYUN` (or a new entry in `SENARYOLAR`); otherwise the golden tests never reach it. `tests/test_ozellikler.py` covers the shared commands, boxes, speed setting, and story rules (every sub-chapter has `panel` and `harita`; every prompt has two `ipucu`; the answer is not printed outside them).

## Architecture

- `senaryo.py`: the story engine. It never prints, reads input or sleeps. `oyna(bolum, alt_bolum)` is a generator that yields actions as `(name, *args)`; answers to `girdi` and `envanter_listesi` are passed back with `send()`. It returns `True` when the end of the game is reached. This is what lets a browser front end drive the same engine later.
- `gorsel.py`: pure functions that draw the status panel and cards as strings. The engine emits them as ordinary `bas` actions, so every front end shows the same boxes. Keep ANSI codes out of the box lines (widths use `len`).
- `main.py`: the terminal front end. `sur()` maps each action name to a function; a new action type needs an entry there. Also holds the boot screen, main menu and ending banner.
- `motor.py`: terminal output (colors, typewriter, progress bar), typing speed, JSON save and inventory. Wait with `motor.bekle`, not `time.sleep`, so the speed setting applies. Importing it calls `terminali_hazirla()` (Windows ANSI setup).
- `hikaye/bolum_N.json`: one chapter each, as a list of sub-chapters, each a list of steps.

**Story format.** Each step has one verb key: `yaz` (typewriter, optional `renk` such as `"YESIL+KALIN"`), `bas` (plain print, supports `{KIRMIZI}` placeholders), `kart` (boxed `satirlar`), `panel` (`baslik`, `hedef`, `baglanti`), `harita` (sets the map shown by the `harita` command; prints nothing), `sor` (command prompt), `enter`, `temizle`, `cubuk` (+`sn`), `bekle`, `envanter`, `kaydet`, `tekrar`, `basarisiz`. Text is `{"tr": ...}`; language-neutral text is a bare string.

**Prompts (`sor`).** The first matching entry of `secenekler` runs its `adimlar`, then the story continues with the step after the prompt. `tekrar` inside those steps asks again; `basarisiz` replays the sub-chapter. No match runs `yanlis` and asks again, unless `tek_sefer` is set, which returns to the enclosing prompt (used for the SSH password). Input is stripped and lowercased unless `buyuk_kucuk` (keep case) or `ham` (keep as typed) is set. Conditions are substrings, combined with `hepsi`, `biri`, `tam` (exact) and `kelime` (minimum word count). Matching is loose, so option order matters (1.1 checks `-a`/`-t4` first).

**Shared commands.** `ipucu`, `envanter` and `harita` work at every prompt except `ham` ones, matched exactly before `secenekler`, and never save. `ipucu` walks the prompt's two-entry `ipucu` list: a pointer first, then the full command.

**Progression.** Sub-chapters and chapters follow file order: a new `bolum_4.json` is picked up with no code change. After the last chapter file `oyna` returns `True`, and `oyun_dongusu` then deletes the save.

**Checkpoints** are explicit `kaydet: [next_bolum, next_alt]` steps at the end of a sub-chapter. `envanter` also rewrites the save.

**Save schema** is `{bolum, alt_bolum, envanter}`. `kayit_yukle` resets to a new game if a key is missing or the JSON is corrupt, so changing the schema discards existing saves. The engine keeps no state across sub-chapters; inventory lives only in the front end's save.

**Errors.** `oyun_dongusu` catches `Exception` and returns to the menu. `KeyboardInterrupt` is only handled at the menu prompt; Ctrl+C inside a chapter exits with a traceback.
