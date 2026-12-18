# KIZUNA: Astral Bloom
<p align="center">
  <img src="medien/grafiken/kizuna_cover.png" alt="Kizuna: Astral Bloom – Connect. Awaken. Shine." width="680">
</p>

<p align="center">
  <strong>Connect. Awaken. Shine.</strong><br>
  An original anime-inspired desktop puzzle adventure.
</p>

![Version](https://img.shields.io/badge/version-8.0-8b5cf6)
![Python](https://img.shields.io/badge/Python-3.12-3776AB)
![Pygame](https://img.shields.io/badge/Pygame-2.6.1-20b8b5)
![Platform](https://img.shields.io/badge/platform-Windows%20desktop-2474b5)
![Languages](https://img.shields.io/badge/languages-English%20%7C%20Deutsch-f0b45b)

**Version 8 — Rise of Astral Haven**

KIZUNA is a standalone, offline match-3 RPG-inspired puzzle game featuring seven original adult anime fantasy companions, five interconnected worlds, character progression, cinematic magical abilities and a city that grows with your victories. It is an independent Python learning and game-development project, not affiliated with any commercial puzzle game or anime franchise.

![Original ensemble artwork](medien/grafiken/hauptmenue.jpg)

## Contents

- [Quick start](#quick-start)
- [How to play](#how-to-play)
- [Campaign and guardians](#campaign-and-guardians)
- [Astral Haven](#astral-haven)
- [Character talents](#character-talents)
- [Game modes and progression](#game-modes-and-progression)
- [Audio and accessibility](#audio-and-accessibility)
- [Save data and troubleshooting](#save-data-and-troubleshooting)
- [Development and testing](#development-and-testing)
- [Credits and licensing](#credits-and-licensing)

## Quick start

### Windows portable edition

1. Download the complete **Kizuna-Astral-Bloom-v8-Windows-Portable.zip** archive.
2. Extract **all** files to a new folder.
3. Double-click `Kizuna-Start.exe`.

Python 3.12 and Pygame are bundled in the portable distribution. No VS Code, separate Python installation or internet connection is necessary to play. Keep the executable, `runtime/`, `spiel/`, `daten/` and `medien/` together. The executable is a small, unsigned launcher, not a single-file installer. `Kizuna-Start.cmd` is a console alternative if troubleshooting is necessary.

The portable launcher/runtime are carried forward from version 7 with the updated version 8 game files. Native execution on Windows was not available during this release's Linux-based validation.

### Run from source

Requirements: Python 3.12, Pygame 2.6.1. Open a terminal in the extracted source directory.

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

**Linux / macOS (source):**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

Other desktop operating systems are not release-tested. The Windows executable is not intended for them.

English is the default for new players. Enter a player name when starting, then choose English or German using the flag button or settings. Existing language preferences are preserved.

## How to play

Swap neighboring character portraits to create a line of three or more identical characters. Longer matches, intersecting formations, cascades and special-power combinations create more opportunities to score. Invalid swaps do not consume a move.

| Input | Action |
| --- | --- |
| Click two neighboring portraits | Swap |
| Drag a portrait toward a neighbor | Swap |
| Arrow keys, Enter / Space | Navigate and select |
| Esc | Back / pause |
| F11 | Toggle fullscreen |
| 1, 2, 3 | Select owned power-ups |
| F | Finish a level when all goals are met |
| T (character album) | Open the talent tree |

Each campaign level shows its score and collection targets, remaining moves, crystal seals and three star thresholds. Complete all required objectives to claim stars. Matching next to a crystal seal weakens it; seals are intentional obstacles, not missing portraits.

### Astral powers

| Power | Effect |
| --- | --- |
| Wave Beam | Clears a row |
| Sky Beam | Clears a column |
| Petal Burst | Clears a surrounding area |
| Soul Aura | Clears matching character types when swapped with a normal tile |
| Star Diagonal | Clears diagonal lines |
| Astral Cross | Clears a row and column |
| Supernova | Clears an expanded area |

Combine special tiles to trigger amplified effects. Specific partner combinations activate team powers. The inventory includes a hammer, time crystal and stellar vortex; earn coins and purchase power-ups from the magic shop. New profiles begin with **zero coins**.

Version 8 adds individual illustrated character cut-ins for magical powers, animated magical effects, and occasional portrait blink frames with a subtle moving upper image layer. These are 2D sprite effects rather than a fully rigged animation system.

## Campaign and guardians

The main campaign contains **20 levels**, starting with a gentle tutorial and increasing in difficulty across five regions. The animated world map reveals routes and completed stars. The fourth level of each region is a guardian battle.

| Levels | Region | Guardian battle |
| --- | --- | --- |
| 1–4 | Sakura realm | 4 |
| 5–8 | Enchanted forest | 8 |
| 9–12 | Sunken realm | 12 |
| 13–16 | Sky kingdom | 16 |
| 17–20 | Cosmic realm | 20 |

![Five interconnected fantasy worlds](medien/grafiken/weltenkarte.jpg)

### Guardian combat

The arena presents a large illustrated enemy, health bars, shield state, weakness, attack countdown and incoming damage. Your team begins with 100 Bond HP before bonuses.

- A valid swap advances the enemy attack countdown. Invalid swaps do not.
- When the countdown reaches one, matching the indicated weakness character or creating/activating a special power prevents the coming attack and awards bonus points.
- An unblocked attack reduces Bond HP, raises the enemy shield and curses a selection of tiles.
- Purple locks prevent swapping cursed tiles for one valid move. Their portraits remain visible; at least one valid swap stays available. A curse does not replace a crystal objective.
- The shield halves ordinary damage. A weakness match or activated power breaks it.
- At half guardian HP, the guardian transforms into an illustrated ascended form. The second phase increases attack damage and shortens attack intervals after the next attack (four moves to three).
- Defeating the guardian grants a one-time score bonus of 25% of that level's target. Complete the other required targets before finishing.
- Losing all Bond HP or running out of moves before meeting the goals ends the battle.

The new first-guardian training contains three short lessons and a practice question. It can be skipped; completion or skipping is saved so the lesson does not interrupt later runs.

<p align="center">
  <img src="medien/grafiken/boss_0.jpg" width="270" alt="Sakura guardian base form">
  <img src="medien/grafiken/boss_wandel_0.jpg" width="270" alt="Sakura guardian ascended form">
</p>

## Astral Haven

![Astral Haven foundation island](medien/grafiken/stadt.jpg)

Open **Astral Haven** directly from the main menu. Start with an unbuilt floating sanctuary and shape it through campaign victories. Earn timber, crystal and essence by completing levels. Better star ratings and boss victories increase rewards, while replays pay 45% of the normal amount (rounded down, before minimums and bonuses). There is no waiting timer or real-money purchase system.

Every building has three upgrade levels. Select a building lot to see its cost, current level and permanent effect. The Town Hall must reach the intended level before other buildings can be upgraded to that level.

| Building | Benefit per level |
| --- | --- |
| Town Hall | +10% campaign material rewards; unlocks building levels |
| Sanctuary | +8 starting Bond HP in guardian battles |
| Astral Forge | +1 guardian damage per match wave |
| Mystic Library | +1 starting move |
| Moon Market | +10% base campaign coin rewards |
| Academy | +15% character XP |

Costs scale at 1×, 2× and 4× the initial construction cost. Materials are deducted only when an affordable upgrade succeeds. Upgrades and rewards are stored locally. Campaign bonuses apply at the beginning of the next level. Previous campaign progress is migrated with an initial grant of materials based on cleared levels.

## Character talents

Seven companions: **Aoi, Yuki, Hana, Luna, Ren, Kai and Akio**. Open the character album and choose **Astral talents**. Earn one talent point per 80 character XP from campaign matches. Each character has three nodes, each with two ranks:

- **Bond:** +2 points per matched selected-avatar tile, per rank.
- **Signature gift:** an individual benefit; unlock Bond first.
- **Astral mastery:** +10 score and +1 guardian damage per special activation with an avatar match, per rank; unlock Bond first.

| Companion | Signature gift per rank |
| --- | --- |
| Aoi | Restores 2 Bond HP on a special match involving Aoi |
| Yuki | +5 starting Bond HP |
| Hana | +3 score per matched Hana tile |
| Luna | +1 guardian damage per match wave |
| Ren | +1 starting move |
| Kai | +5% material rewards |
| Akio | +2 guardian damage per match wave |

Only the active avatar contributes talent benefits. All seven companions can gain experience and learn talents. The active avatar is selected in the character album. City and avatar bonuses are restricted to the campaign so the other modes keep their own rules.

## Game modes and progression

- **Campaign:** 20 levels, five regions, 60 possible stars and five guardian encounters.
- **Endless:** pursue a high score with your preferred region.
- **Festivals:** seasonal artwork and themed puzzle challenges.
- **Puzzle atelier:** design and test a custom puzzle configuration.
- **Team powers:** special companion pairings and combination effects.
- **Character album:** portraits, dialogue, lore, experience, avatar frames and unlockable costumes.
- **Missions and achievements:** local daily goals and persistent achievements.
- **Local leaderboard:** player names, campaign results and endless records.
- **Magic shop:** spend earned coins on illustrated power-ups.

The main menu and world map retain their version 7 illustrated design, animated accents, responsive buttons and character dialogue. No account, server or online multiplayer is required.

## Audio and accessibility

Six original looping instrumental tracks are bundled:

| Track | Environment |
| --- | --- |
| Azure Reverie | Sakura / opening theme |
| Verdant Whispers | Enchanted forest |
| Beneath the Tides | Sunken realm |
| Wings of Daybreak | Sky kingdom |
| Echoes of Eternity | Cosmic realm |
| Eclipse of the Guardians | Boss encounters |

The soundtrack player previews the tracks. Dedicated effects accompany moves, cascades, powers, guardian attacks and victories. Short synthetic Japanese reactions include Sugoi, Kawaii, Perfect, Kirameke and Yatta. The portable release includes default voice files; use the existing import utility for properly licensed custom voices.

The game supports English and German, keyboard navigation, mouse input, resizable windows, fullscreen, configurable music/effect volume and reduced motion. Reduced motion suppresses cinematic overlays and most decorative movement while retaining textual combat feedback.

## Save data and troubleshooting

Save data and logs are stored in the user's local application-data directory. On Windows, back up:

```text
%LOCALAPPDATA%\KizunaAstralBloom
```

Existing saves are compatible with version 8; new city and talent data are validated on loading. Successful changes are written atomically, with backup recovery for invalid saves. Keep a backup before updating or replacing files. Player names identify local leaderboard entries; they are not online accounts.

If the portable edition does not start, verify that the archive was fully extracted and the runtime is present, then try the included command launcher for its error output. Check `logs/spiel.log` in the local application-data folder. Missing artwork or audio should degrade gracefully where supported, rather than silently losing saved progress. The launcher is unsigned; follow your system's security policy.

## Development and testing

The codebase uses German identifiers and explanatory comments, with separate model, presentation, persistence and audio modules. The original source includes the following development structure:

```text
Kizuna-Astral-Bloom/
├── main.py
├── Kizuna-Start.exe
├── README.md
├── CHANGELOG-DE.md
├── requirements.txt
├── requirements-dev.txt
├── daten/
│   ├── level/             Campaign configuration
│   └── sprachen/          EN and DE translations
├── medien/
│   ├── grafiken/          Original illustrations and sprites
│   ├── musik/             Instrumental soundtracks
│   └── stimmen/           Bundled / optional voice reactions
├── spiel/
│   ├── anwendung.py       Input, state transitions and main loop
│   ├── spielfeld.py       Board and gravity
│   ├── spielzustand.py    Match, scoring and guardian rules
│   ├── ausbau.py          City and talent rules
│   ├── ausbauoberflaeche.py  City, talents and cinematic UI
│   ├── bossarena.py       Guardian presentation
│   ├── weltoberflaeche.py  Menu, world map and collection
│   ├── speicherung.py     Save validation and transactions
│   └── ...                Effects, audio, localization and other modules
├── tests/
└── werkzeuge/             Music, voice and launcher utilities
```

Install development dependencies and execute the test suite:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Version 8 passed 35 automated tests, including earlier regressions and new building purchases, resource migration, talent prerequisites, guardian curses, tutorial interaction, localization and asset loading. A deterministic move-selection simulation also won each of the five guardian levels without upgrade bonuses. These tests are not a guarantee of crash-free execution or balance for every possible random board. Native Windows verification remains an outstanding task.

## Credits and licensing

Project concept and development: **Daniel Badura**, with AI-assisted programming, art direction, original illustrated assets and generated audio.

- The original fantasy artwork was generated for this project; see `medien/GRAFIKEN.md`.
- Instrumental tracks are original synthesized compositions. Generation scripts are included in `werkzeuge/`.
- The bundled synthetic reactions use HTS Voice Mei (MMDAgent Project Team), licensed under CC BY 3.0. See `medien/stimmen/standard/QUELLE.txt` for attribution and modifications.
- Python, Pygame and the portable runtime have their own third-party licenses; the Windows portable archive includes license notices.
- No project-wide software license has been assigned here. A public GitHub repository does not automatically grant unrestricted redistribution rights; confirm the intended license before publication.

Historical German release notes are preserved in [CHANGELOG-DE.md](CHANGELOG-DE.md).

**Connect. Awaken. Shine. Build your own Astral Haven.**
