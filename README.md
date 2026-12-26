# KIZUNA: Astral Bloom
<p align="center">
  <img src="medien/grafiken/kizuna_cover.png" alt="Kizuna: Astral Bloom – Connect. Awaken. Shine." width="680">
</p>

<p align="center">
  <strong>Connect. Awaken. Shine.</strong><br>
  An original anime-inspired desktop puzzle adventure.
</p>

![Version](https://img.shields.io/badge/version-10.0-8b5cf6)
![Python](https://img.shields.io/badge/Python-3.12-3776AB)
![Pygame](https://img.shields.io/badge/Pygame-2.6.1-20b8b5)
![Platform](https://img.shields.io/badge/platform-Windows%20desktop-2474b5)
![Languages](https://img.shields.io/badge/languages-English%20%7C%20Deutsch-f0b45b)

**Version 10.0 — Living Haven, Atlas & Heroes**

> Release validation: 108 automated tests passed under Linux/Pygame. Native Windows execution remains untested.

KIZUNA is a standalone, offline match-3 RPG-inspired puzzle game featuring seven original adult anime fantasy companions, five interconnected worlds, character progression, cinematic magical abilities and a city that grows with your victories. It is an independent Python learning and game-development project, not affiliated with any commercial puzzle game or anime franchise.

![Original ensemble artwork](medien/grafiken/hauptmenue.jpg)

## Contents

- [Quick start](#quick-start)
- [Version 10.0 — Living Haven, Atlas & Heroes](#version-100--living-haven-atlas--heroes)
- [Version 9.1 — Academy and combat polish](#version-91--academy-and-combat-polish)
- [Story and the Astral Academy](#story-and-the-astral-academy)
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

1. Download the complete **Kizuna-Astral-Bloom-v10.0-Windows-Portable.zip** archive.
2. Extract **all** files to a new folder.
3. Double-click `Kizuna-Start.exe`.

Python 3.12 and Pygame are bundled in the portable distribution. No VS Code, separate Python installation or internet connection is necessary to play. Keep the executable, `runtime/`, `spiel/`, `daten/` and `medien/` together. The executable is a small, unsigned launcher, not a single-file installer. `Kizuna-Start.cmd` is a console alternative if troubleshooting is necessary.

The portable edition uses the existing Windows x64 launcher and Python 3.12 / Pygame 2.6.1 runtime from version 9.1 with the current game files. Archive CRC, file contents and binary formats are validated statically by the release packaging script. Native Windows execution is not available in the Linux development environment.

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

## Version 10.0 — Living Haven, Atlas & Heroes

Version 10.0 combines the three approved UI concepts into a playable
interface: a living home sanctuary, an illustrated world atlas and a hero
dashboard. These were visual references rather than static screen images;
the new screens use the existing game state and rules.

- **Living Haven:** the main hub incorporates all six actual construction
  plots. Select one to open its building details, construction and upgrades.
  Unbuilt structures are shown as translucent projections; a built structure
  reflects its current level. The profile, rank/XP, coins, timber, crystal,
  essence and stars reflect the saved game. Click any of the seven chibi
  companions to open their individual hero dashboard.
- **World Atlas:** explore five connected regions and all 20 real campaign
  levels. Click a level to inspect its status, best score, available moves
  (including existing campaign bonuses), mandatory objectives, three star
  thresholds and boss preview where appropriate. Select Play or press Enter
  to begin an unlocked level; viewing a locked node does not unlock it.
- **Heroes & Talents:** select one of seven portraits to view a larger individual
  illustration, character role, dialogue, XP/rank and available talent points.
  Existing avatar selection, talent tree, character story and costume
  unlocks are accessible from the dashboard.
- **Artwork and motion:** a new original AI-generated chibi sprite atlas joins
  the existing city, map, building and companion illustrations. Chibi
  movement, sparkles and map effects are procedural 2D effects. Reduced
  motion disables decorative movement; this is not a skeletal-animation
  system. The supplied concepts were not replicated pixel for pixel.

There are no new campaign levels or game rules. The redesign uses the
existing buildings, hero XP, talents, resources, achievements, academy
lessons, story progress, voices and power-ups. English/German localization
and the Windows desktop launcher continue to be supported.

See [the surface and navigation guide](docs/ui/oberflaechen.md) for details.

### In-game screenshots

Captured directly from the running game with a temporary demonstration profile
and progress values. New players start with an unbuilt city and zero coins.

**Living Haven**

![Living Haven – actual interactive city hub](docs/screenshots/living-haven.png)

**World Atlas**

![World Atlas – campaign nodes and level preview](docs/screenshots/world-atlas.png)

**Heroes & Talents**

![Heroes & Talents – character dashboard](docs/screenshots/heroes-and-talents.png)

## Version 9.1 — Academy and combat polish

The previous release focused on story, training, animation and artwork,
retaining the earlier overall interface until the version 10 redesign.

- Each of the seven individual power lessons now teaches creation and
  activation in sequence on the same board. The combined curriculum contains
  55 lessons rather than 62 separate lesson cards.
- Dual-power combinations and team attacks introduce the actual two
  participating companions together in the cut-in, including a follow-up
  effect using their corresponding portraits.
- The 22 existing story scenes retain their stable IDs and now contain 216
  bilingual dialogue lines. Already completed scenes remain marked as viewed; replay the expanded conversations in the story archive rather than being forced to re-read them.
- The original boss music **Eclipse of the Guardians** has a new energetic
  orchestral rock/metal arrangement (168 BPM, 85.714-second loop).
- The level-one introduction explicitly explains the academy and Heroes &
  Talents, and obsolete board hints and selection markings are cleared when
  power-ups change the board.
- Seven new festive companion poses and costume variants are provided by a
  consistent original-character portrait atlas. The existing character
  identities and progression are retained.

## Story and the Astral Academy

Introduced in version 9.0 and refined in version 9.1. The campaign still
contains 20 levels across five worlds.

### Story and companions

- **15 campaign scenes and seven optional companion conversations** tell the
  story of the fractured Moon Gate, the five anchors and the seven companions.
  All 216 dialogue lines have English and German versions.
- New campaign scenes appear before designated levels or after guardian
  victories, never in the middle of a move, cascade or cut-in. Continue with
  the on-screen arrows or Enter, go back one line with Left, and skip with Esc.
- Select **Story archive** in the main menu to replay unlocked story scenes.
  In Astral Haven, choose **Meet companions (C)** to read optional conversations
  as campaign progress unlocks them. The story archive is also available to
  earlier profiles with completed campaign levels.
- The visual-novel presentation uses the existing illustrated companions,
  backgrounds and guardians with animated transitions; the expanded story reuses existing scene art. Seven new festive portraits
  are a separate costume-art addition, not a full facial-animation set.

### Astral Academy

Choose **Astral Academy** from the main menu or the shortcut in the first
level's and first guardian's introductions. Return to the campaign after
practice without altering the suspended puzzle.

The academy contains **55 practical lessons across seven modules**, each
running on a separate, deterministically prepared board in the real puzzle
engine. These are reproducible exercises, not a second set of match-3 rules.

| Module | Lessons | Focus |
| --- | ---: | --- |
| Fundamentals | 3 | Match three, crystal seals and cascades |
| Create + activate | 7 | Create each individual astral power, then activate it on that same board |
| Chain reactions | 2 | Chain reactions and indirect aura |
| Power combinations | 28 | All unordered special-power pairings, six underlying rule classes |
| Team powers | 4 | Four companion pairings |
| Power-ups | 3 | Hammer, time crystal and stellar vortex |
| Guardian battles | 8 | Attack warnings, weakness and magic defense, failed defense, curses, shield, phase change and victory |

Watch a demonstration, then complete the task yourself on the reset board. In a combined power lesson, the second stage continues from the first stage's actual result, keeping the newly created power for activation. Progress is saved only after both parts succeed and their visual sequences finish. Demonstrations do not award mastery.
Practice does not consume your campaign coins or shop inventory or award
campaign XP, stars, resources, missions or leaderboard points.

| Academy key | Action |
| --- | --- |
| Tab / 1–7 (lesson selection) | Change training module |
| Arrow keys and Enter | Select lesson / select and swap adjacent portraits |
| D | Demonstrate the lesson |
| R | Restart the practice board |
| H | Toggle move hint |
| N | Next lesson after mastery |
| 1–3 (practice board) | Practice power-up |
| Esc | Back to lessons or exit academy |

The academy preserves the 8.1 animated effect sequence and non-overlapping
voice reactions, and respects reduced-motion settings. Individual lessons can
be repeated whenever desired. See [training documentation](docs/tutorial/anforderungen.md)
and [verification status](docs/qa/integration.md) for technical scope.

## Version 8.1 — Animation polish

Character cut-ins now appear before their magic animation, rather than covering
it. The brief portrait introduction lasts approximately 750 ms, followed by
the actual attack effects, sound and board movement. Consecutive special
powers and guardian transformations wait for the preceding magical effect to
finish. Voice reactions for cascades are played in a single non-overlapping
queue rather than discarded during a fixed cooldown. Reduced motion remains
available. No campaign, city or talent rules have been changed in this patch.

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
| T (Heroes & Talents) | Open the talent tree |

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

The main campaign contains **20 levels**, starting with a gentle tutorial and increasing in difficulty across five regions. The illustrated World Atlas shows routes, level states and earned stars. Choose a node to inspect its objectives, star thresholds and record, then start with the Play button or Enter if unlocked. The fourth level of each region is a guardian battle.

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

The three-page first guardian introduction includes a practice question and a shortcut to guardian lessons in Astral Academy. It can be skipped; completion or skipping is saved so the introduction does not interrupt later runs.

<p align="center">
  <img src="medien/grafiken/boss_0.jpg" width="270" alt="Sakura guardian base form">
  <img src="medien/grafiken/boss_wandel_0.jpg" width="270" alt="Sakura guardian ascended form">
</p>

## Astral Haven

![Astral Haven foundation island](medien/grafiken/stadt.jpg)

The **Living Haven** main menu shows the city and its six plots directly. Click a plot to open the corresponding building in **Astral Haven**, or choose the city-management button to see the full construction interface. Start with an unbuilt floating sanctuary and shape it through campaign victories. Earn timber, crystal and essence by completing levels. Better star ratings and boss victories increase rewards, while replays pay 45% of the normal amount (rounded down, before minimums and bonuses). There is no waiting timer or real-money purchase system.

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

Seven companions: **Aoi, Yuki, Hana, Luna, Ren, Kai and Akio**. Open **Heroes & Talents**, select a portrait (or use the arrow keys) and choose **Astral talents** to open the talent tree. Clicking a chibi companion from Living Haven opens that companion directly. Earn one talent point per 80 character XP from campaign matches. Each character has three nodes, each with two ranks:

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

Only the active avatar contributes talent benefits. All seven companions can gain experience and learn talents. The active avatar is selected in Heroes & Talents. City and avatar bonuses are restricted to the campaign so the other modes keep their own rules.

## Game modes and progression

- **Campaign:** 20 levels, five regions, 60 possible stars and five guardian encounters.
- **Story archive:** replay unlocked campaign scenes and find new companion conversations in Astral Haven.
- **Astral Academy:** 55 isolated, repeatable real-engine lessons with persistent mastery.
- **Endless:** pursue a high score with your preferred region.
- **Festivals:** seasonal artwork and themed puzzle challenges.
- **Puzzle atelier:** design and test a custom puzzle configuration.
- **Team powers:** special companion pairings and combination effects.
- **Heroes & Talents:** individual hero illustrations, dialogue, lore, experience, talents, avatar frames and unlockable costumes.
- **Missions and achievements:** local daily goals and persistent achievements.
- **Local leaderboard:** player names, campaign results and endless records.
- **Magic shop:** spend earned coins on illustrated power-ups.

Living Haven provides all previous main-menu destinations; the World Atlas and hero dashboard also provide shortcuts to existing systems such as the academy. No account, server or online multiplayer is required.

## Audio and accessibility

Nine original looping instrumental tracks are bundled:

| Track | Environment |
| --- | --- |
| Azure Reverie | Sakura / opening theme |
| Verdant Whispers | Enchanted forest |
| Beneath the Tides | Sunken realm |
| Wings of Daybreak | Sky kingdom |
| Echoes of Eternity | Cosmic realm |
| Eclipse of the Guardians (v9.1 arrangement) | Boss encounters, 168 BPM orchestral rock/metal |
| Starlit Promises | Romance and quiet companion encounters |
| Beneath the Veil | Mystery and dramatic story scenes |
| A Place to Belong | Astral Academy |

The soundtrack player previews all nine tracks. The re-composed boss theme is documented in [its music provenance and reproduction guide](medien/musik/QUELLE-BOSS.txt). Three newly composed pieces accompany story scenes and academy training; see [music provenance and reproduction](medien/musik/QUELLE-STORY.txt). Dedicated effects accompany moves, cascades, powers, guardian attacks and victories. Short synthetic Japanese reactions include Sugoi, Kawaii, Perfect, Kirameke and Yatta. The portable release includes default voice files; use the existing import utility for properly licensed custom voices.

The game supports English and German, keyboard navigation, mouse input, resizable windows, fullscreen, configurable music/effect volume and reduced motion. Reduced motion suppresses cinematic overlays and most decorative movement while retaining textual combat feedback.

## Save data and troubleshooting

Save data and logs are stored in the user's local application-data directory. On Windows, back up:

```text
%LOCALAPPDATA%\KizunaAstralBloom
```

Version 9.0 adds two independent progress lists for viewed story scenes and mastered academy lessons. Existing version 8.1 saves are migrated with empty lists while preserving campaign, city and character progress. Existing completed levels unlock their story archive entries without requiring a replay. Upgrading from version 9.0 preserves mastery of a combined create-and-activate lesson only if both former individual lessons were mastered. Uncombined lesson progress remains preserved; campaign resources and level progression are unaffected. Version 10.0 uses the existing save data for all redesigned views and does not introduce a new game-economy or campaign schema. Successful changes are written atomically, with backup recovery for invalid saves. Keep a backup before updating or replacing files. Player names identify local leaderboard entries; they are not online accounts.

If the portable edition does not start, verify that the archive was fully extracted and the runtime is present, then try the included command launcher for its error output. Check `logs/spiel.log` in the local application-data folder. Missing artwork or audio should degrade gracefully where supported, rather than silently losing saved progress. The launcher is unsigned; follow your system's security policy.

## Development and testing

The codebase uses German identifiers and explanatory comments, with separate model, presentation, persistence and audio modules. The original source includes the following development structure:

```text
Kizuna-Astral-Bloom/
├── main.py
├── Kizuna-Start.exe
├── README.md
├── CHANGELOG-DE.md
├── AGENTS.md             Development roles and integration rules
├── requirements.txt
├── requirements-dev.txt
├── docs/                 Design references and integration handoff
├── daten/
│   ├── level/             Campaign configuration
│   ├── sprachen/          EN and DE translations
│   └── story/             Bilingual campaign and encounter scenes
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
│   ├── narrativ.py        Story scenes and archive
│   ├── akademie.py        Deterministic training on real rules
│   ├── akademieoberflaeche.py  Training presentation
│   ├── havenoberflaeche.py  Living Haven main menu
│   ├── atlasoberflaeche.py  Interactive World Atlas
│   ├── heldenoberflaeche.py Heroes & Talents dashboard
│   ├── weltoberflaeche.py  Shared navigation and other views
│   ├── speicherung.py     Save validation and transactions
│   └── ...                Effects, audio, localization and other modules
├── tests/
└── werkzeuge/             Music, voice and launcher utilities
```

The development team is organized into gameplay/engine, UI/VFX, audio,
quality assurance and release/documentation responsibilities, coordinated by
the lead developer. See [AGENTS.md](AGENTS.md) for role boundaries and the
integration workflow.

Install development dependencies and execute the test suite:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

**Version 10.0 validation:** all 108 automated tests passed (90 existing plus
18 new tests) in 92.06 seconds under Python 3.12.16 / Pygame 2.6.1 on Linux
using SDL dummy video/audio drivers. One third-party pytest plugin
deprecation warning was reported. A follow-up targeted test verified the
talent-point label in both languages after a small wording adjustment.
The new tests exercise all 12 menu actions, six construction plots, seven
hero sprites, the 20 level previews and actual objectives, locks and stars,
avatar/costume persistence, keyboard and mouse routes, text bounds, reduced
motion and repeated Pygame initialization/termination. Native Windows
execution and physical audio output remain untested.

**Historical version 9.1 validation:** the lead integration run passed all 90 tests
in 37.61 seconds, with a third-party pytest plugin deprecation warning.
Independent QA passed the same 90 tests in 38.36 seconds. The tests cover the
expanded story, combined academy lessons, old mastery migration, actual
participant portraits in dual-power effects, invalid and incomplete
training actions, power-up hint reset, tutorial/talent access and costume
atlas fallback. The model check covers 55 lessons with 62 required actions,
repeated ten times (620 actions in total). The expanded story is checked
in both languages. These are Linux/Pygame tests; native Windows launch and
physical audio output remain untested.

**Historical version 9.0 validation:** all 73 automated tests passed (55 previous
regressions plus 18 new test cases) in 35.09 seconds, with one deprecation
warning from a third-party pytest plugin. The test suite ran in the
Linux/Pygame development environment using SDL dummy drivers.

- All 62 lessons were exercised ten times in the model, for 620 deterministic
  replays. The separate gameplay-engine validation checked 1,291 alternate or
  malformed action cases.
- All 62 lessons were also exercised through the graphical academy controls
  with demonstrations, independent player actions, reset, persistence and
  unchanged campaign economy; full-campaign returns from both introductory
  tutorials were checked.
- All 78 story dialogue lines were rendered in each language (156
  language/dialogue combinations), with text bounds checked; story triggers,
  archive unlocks, optional conversations, save migration and malformed
  narrative data were checked.
- Music was decoded and transitions verified with SDL dummy audio; physical
  Windows audio output was not tested.

These checks are not a guarantee of crash-free execution or of balance on
every possible random board. Native Windows execution remains outstanding.
See [the integration report](docs/qa/integration.md) for the release scope.

## Credits and licensing

Project concept and development: **Daniel Badura**, with AI-assisted programming, art direction, original illustrated assets and generated audio.

- The original fantasy artwork was generated for this project; see `medien/GRAFIKEN.md`.
- Instrumental tracks are original synthesized compositions. Generation scripts are included in `werkzeuge/`.
- The bundled synthetic reactions use HTS Voice Mei (MMDAgent Project Team), licensed under CC BY 3.0. See `medien/stimmen/standard/QUELLE.txt` for attribution and modifications.
- Python, Pygame and the portable runtime have their own third-party licenses; the Windows portable archive includes license notices.
- No project-wide software license has been assigned here. A public GitHub repository does not automatically grant unrestricted redistribution rights; confirm the intended license before publication.

Historical German release notes are preserved in [CHANGELOG-DE.md](CHANGELOG-DE.md).

**Connect. Awaken. Shine. Build your own Astral Haven.**
