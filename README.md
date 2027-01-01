# KIZUNA: Astral Bloom
<p align="center">
  <img src="medien/grafiken/kizuna_cover.png" alt="Kizuna: Astral Bloom – Connect. Awaken. Shine." width="680">
</p>

<p align="center">
  <strong>Connect. Awaken. Shine.</strong><br>
  An original anime-inspired desktop puzzle adventure.
</p>

![Version](https://img.shields.io/badge/version-11.3-8b5cf6)
![Python](https://img.shields.io/badge/Python-3.12-3776AB)
![Pygame](https://img.shields.io/badge/Pygame-2.6.1-20b8b5)
![Platform](https://img.shields.io/badge/platform-Windows%20desktop-2474b5)
![Languages](https://img.shields.io/badge/languages-English%20%7C%20Deutsch-f0b45b)

**Version 11.3 — Living Astral World: Living Companions**

> This is a source-only update for private evaluation. Automated Linux/Pygame validation is documented in [Integration and QA](docs/qa/integration.md); native Windows execution and physical audio remain untested. Before public distribution, review [the voice-model credits and rights](CREDITS.md).

KIZUNA is a standalone, offline match-3 RPG-inspired puzzle game featuring seven original adult anime fantasy companions, five interconnected worlds, character progression, cinematic magical abilities and a city that grows with your victories. It is an independent Python learning and game-development project, not affiliated with any commercial puzzle game or anime franchise.

![Original ensemble artwork](medien/grafiken/hauptmenue.jpg)

## Contents

- [Quick start](#quick-start)
- [Version 11.3 — Living Companions](#version-113--living-companions)
- [Version 11.2 — Haven Moments](#version-112--haven-moments)
- [Version 11.1 — Haven Streets](#version-111--haven-streets)
- [Version 11.0 — Astral Haven Alive](#version-110--astral-haven-alive)
- [Version 10.9 — Living Astral World](#version-109--living-astral-world)
- [Version 10.8 — Astral Harmony](#version-108--astral-harmony)
- [Version 10.7 — Astral Ascendants](#version-107--astral-ascendants)
- [Version 10.6.2 — Aoi Cinematic 4.0: Depth Trial](#version-1062--aoi-cinematic-40-depth-trial)
- [Version 10.6.1 — Aoi Cinematic 3.0](#version-1061--aoi-cinematic-30)
- [Version 10.6 — Starlight Beginnings](#version-106--starlight-beginnings)
- [Version 10.5 — Echoes of Adventure](#version-105--echoes-of-adventure)
- [Version 10.4 — Astral Ascension](#version-104--astral-ascension)
- [Version 10.3 — Astral Triumph](#version-103--astral-triumph)
- [Version 10.2 — Living Bonds](#version-102--living-bonds)
- [Version 10.1 — Astral Awakening](#version-101--astral-awakening)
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

**Source-only distribution:** from version 10.1 onward, the project is
provided as source code, without an EXE or bundled Windows runtime. Extract
**Kizuna-Astral-Bloom-v11.3.zip** into a new folder. Previous Portable
releases remain separate historical builds; no updated Portable version is
being distributed until it is explicitly requested again.

### Run from source

Requirements: Python 3.12, Pygame 2.6.1 and NumPy 2.x (for the new character deformation). Open a terminal in the extracted source directory.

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

Native Windows execution has not been tested; Linux/Pygame was used for automated validation. macOS has not been release-tested. The game runs offline after dependencies have been installed.

English is the default for new players. The original ensemble title artwork and KIZUNA logo are displayed for two seconds before the player-name screen appears. Enter a player name, then choose English or German using the flag button or settings. Existing language preferences are preserved.

## Version 11.3 — Living Companions

Astral Haven connects daily life to the player's journey. Each of the seven
companions has morning, daytime, evening and night activities. The original
daytime art, group activities and world effects remain available.

**Bonds change greetings.** All seven companions greet the player differently
after each of their three completed bond encounters. They gradually become
more familiar and trusting, in line with their individual personalities.
There are variations for different visits and times of day. A romantic
greeting is only available after an expressly chosen romance option; it
never replaces friendship automatically. Text changes are reflected in the
city, direct conversations and the hero overview; the approved Japanese
recordings are preserved.

Optional personal conversations appear from time to time in Haven, depending
on story introduction, existing bonds and time of day. The player can choose
how to respond (select the event or press U). They are additional character moments, not a way to farm
bond ranks or currency.

Buildings gain local activity as they are upgraded. Occasional visitors and
sky phenomena bring variety to the city (select the visit banner or press V); campaign accomplishments add
visible details to the world. The changes do not replace campaign rewards
or require an online connection. Existing player saves remain compatible.

| Dawn | Evening |
| --- | --- |
| ![Morning activities](docs/screenshots/living-companions-dawn.jpg) | ![Evening activities](docs/screenshots/living-companions-evening.jpg) |

| First greeting | Trusted companion |
| --- | --- |
| ![First meeting](docs/screenshots/living-companions-first-greeting.jpg) | ![A trusted greeting](docs/screenshots/living-companions-trusted-greeting.jpg) |

![Personal encounter](docs/screenshots/living-companions-encounter.jpg)

![City visitor](docs/screenshots/living-companions-visitor.jpg)

## Version 11.2 — Haven Moments

Astral Haven is home to more than solitary routines. After their campaign
introductions, companions can take part in four recurring city moments:
Aoi and Yuki practice magic, Hana and Kai tend flowers, Ren and Akio train
together, and Luna and Hana enjoy a small lantern celebration. Each scene
uses original animated poses and an optional bilingual conversation.
Select the visible event or press J to talk. Nothing is awarded
automatically; these moments do not alter campaign or relationship progress.

Skyships and flocks now occasionally cross in front of the island rather
than staying exclusively in the distant background. Reduced-motion mode
keeps the city calm and preserves access to conversations.

Settings now use a straightforward two-column layout. The single voice
toggle remains, while the individual audition buttons and preview shortcuts
have been removed. Japanese greetings, battle calls and Ultimates are
unchanged. Source-model credits remain available.

| Magic practice | Garden |
| --- | --- |
| ![Aoi and Yuki](docs/screenshots/haven-moments-magic.jpg) | ![Hana and Kai](docs/screenshots/haven-moments-garden.jpg) |

| Training | Lantern celebration |
| --- | --- |
| ![Ren and Akio](docs/screenshots/haven-moments-training.jpg) | ![Luna and Hana](docs/screenshots/haven-moments-lantern.jpg) |

![Haven moment conversation](docs/screenshots/haven-moments-dialog.jpg)

![City overflight](docs/screenshots/haven-moments-flight.jpg)

![Streamlined settings](docs/screenshots/haven-moments-settings.jpg)

## Version 11.1 — Haven Streets

This update focuses on the everyday life of Astral Haven rather than
changing combat, progression, or the economy. Yuki now looks directly
into her chronicle and turns a page using two original hand-held book
poses. Kai tends a stationary potted tree with two original gardening
poses. The pot rests on the same spot on the ground, independently of
his animated body. The approved Ren voice mix is unchanged.

Four new civilian inhabitants walk along the actual stone paths and
bridges, with footstep keyposes, pauses, turns and grounded shadows.
Two bird formations pass above Haven, and a separate cargo skyship
approaches the lower island, pauses at the dock and lowers a suspended
crate before departing. The existing flying ships and waterfalls remain.

![Living streets of Astral Haven](docs/screenshots/haven-streets-main.jpg)

The optional **City Tour** (or **G**) opens a closer, live view of the
actual city. It is an opportunity to slow down, look around and enjoy
its atmosphere. Its controls are independent of building management;
it does not grant resources or advance relationships or story progress.
The existing day/night lighting, weather, local building progress and
ambient sounds continue in the tour. Reduced motion keeps the views still.

| Fountain Court | Blossom Gardens | Crystal Terrace |
| --- | --- | --- |
| ![Fountain Court](docs/screenshots/haven-streets-fountain.jpg) | ![Blossom Gardens](docs/screenshots/haven-streets-gardens.jpg) | ![Crystal Terrace](docs/screenshots/haven-streets-terrace.jpg) |

![Crystal Terrace at night](docs/screenshots/haven-streets-night.jpg)

The three stops each offer a closer detail view and separate bilingual
day, night and detail descriptions. Select a stop using the tabs, arrow
keys or 1–3. Press Enter/Space to finish a camera move or toggle the
detail view; G or Escape returns to the city. This is a timed camera crop
of the live 2.5D renderer, not a fully navigable 3D world. At higher zoom
the image is therefore somewhat softer.

## Version 11.0 — Astral Haven Alive

The central city is no longer merely a still illustration with moving
clouds. Local real-time texture deformation animates its foliage, banners,
fountains, pools and waterfall streams; moving creatures, skyships and
building-specific actions inhabit different depths of the original island.
All six building plots retain their original location and progression, and
seven companions now practice their own activities with individual props:

| Companion | Daily activity |
| --- | --- |
| Aoi | Practicing tide magic |
| Yuki | Studying crystal chronicles |
| Hana | Watering flowers |
| Luna | Reading the constellations |
| Ren | Practicing with the twilight blade |
| Kai | Tending a young tree |
| Akio | Training a little phoenix |

![Animated Astral Haven in daylight](docs/screenshots/haven-alive-day.jpg)

Click a companion or the **Talk** button to have a conversation. Each
companion has a distinct daytime and evening/night exchange in English
and German. Continue the conversation, open their hero page, or visit
their existing encounter screen. These everyday conversations are
repeatable, do not advance the relationship system, and give no rewards.

| Personal conversation | Time and ambience |
| --- | --- |
| ![Hana's city conversation](docs/screenshots/haven-alive-talk.jpg) | ![Time and ambience selection](docs/screenshots/haven-alive-time.jpg) |

Click a building to fly toward it before entering city management. Return
from the management screen to zoom back out. Enter or Space skips the flight;
Escape cancels an outward flight. During a flight, unrelated map actions
are blocked, so the visual and interactive positions never disagree.

![Camera flight to the Astral Forge](docs/screenshots/haven-alive-flight.jpg)

The time/weather button (or **T**) opens a compact panel for Auto, Dawn,
Day, Dusk and Night. Your preference and the ambience toggle are saved
per local profile. Automatic lighting retains the familiar gentle day/night
cycle, while selected time keeps the chosen lighting; the weather and
local activity continue independently. Three original, overlap-looped
non-musical ambience tracks crossfade with day, night and rain on dedicated
channels. They respect the effects slider and global mute, and never play
during battles. **I** opens a conversation with your avatar. Reduced motion
freezes city animations and skips camera flights without changing the
selected lighting.

| Dusk | Night |
| --- | --- |
| ![Haven at dusk](docs/screenshots/haven-alive-dusk.jpg) | ![Haven at night](docs/screenshots/haven-alive-night.jpg) |

![A new player's unbuilt city](docs/screenshots/haven-alive-new-city.jpg)

Ren's approved Ultimate voice has been
brought forward another step relative to lightning and hit sounds; no
Japanese recording or existing music has been replaced.

## Version 10.9 — Living Astral World

This update begins the next visual milestone: a real-time 2.5D prototype
of Astral Haven, integrated into the existing interactive main menu. The
six building plots, seven companions, progression, navigation, weather and
local player profiles remain connected to the existing game state. The
layered scene gives a sense of depth without switching to a 3D engine.
Reduced motion keeps the environment still.

![Astral Haven in daylight](docs/screenshots/haven-depth-day.jpg)

| Dusk | Night |
| --- | --- |
| ![Haven at dusk](docs/screenshots/haven-depth-dusk.jpg) | ![Haven at night](docs/screenshots/haven-depth-night.jpg) |

Daily companion activities, animated building camera travels, selectable time
and ambient audio arrived in version 11.0. The game still uses a 2.5D
illustrated scene rather than a freely walkable 3D city.

### Ultimate and voice polish

The current Ultimate presentation uses the approved depth cinematics
only; Full, Quick and Instant remain available, and reduced motion avoids
the long films. The experimental Classic comparison selector and version
number in cinematic titles have been retired. Old saved style preferences
are safely migrated; actual attacks, charge limits and board effects are
unchanged. Luna's greeting and battle cry receive a gain correction,
and Ren's voice is brought forward during his lightning sequence. The
approved final voice recordings are not replaced or regenerated. The
[voice credits and conditions](CREDITS.md) continue to apply.

## Version 10.8 — Astral Harmony

### A final Japanese cast

All seven original companions now use the approved 21 recordings (greeting,
battle cry and Ultimate) from the supplied final voice archive. The original
WAV bytes and accompanying manifest, SHA-256 verification and voice bible
are preserved. Each Full cinematic schedules its own attack call according
to the actual recording duration; Quick begins the call early and allows
it to finish over the board hit. Full, Quick, Instant, pause, skip and
individual volume settings remain available. Existing music is unchanged.
Hero greetings and calls are heard through the city and character screens.
**Settings → Credits** shows source-model
attributions in Japanese and romanized text. See [CREDITS.md](CREDITS.md)
for reference IDs, licensing details and remaining verification before
public redistribution.

![Voice model credits](docs/screenshots/voice-credits.png)

### Safe local player switching

Existing names can be selected directly on the login screen. Name matching
ignores surrounding spaces and case. A genuinely new name still starts at
level 1 with zero coins. All profiles share the campaign and endless rankings.
A cross-process lock rejects stale writes and a separate atomic profile archive
preserves valid snapshots; missing identities can be restored from existing
valid archives or the backup. Recovery cannot recreate already lost data.
Close every older KIZUNA instance and back up the entire
`%LOCALAPPDATA%\KizunaAstralBloom` directory before updating. Do not mix
old and new builds against the same working save.

![Existing profile selection](docs/screenshots/profile-picker.jpg)

### Three new victory illustrations

Celebrate with Aoi and Kai under the aurora, Hana and Luna in a blossom
courtyard, or Ren, Yuki and Akio beneath a star-filled sky. Five normal
victory and four guardian-victory motifs (some shared) now rotate, with
no immediate repeats in the same game session when multiple images are
available. Rewards and scoring are unchanged.

| Aurora | Blossom courtyard | Starry terrace |
| --- | --- | --- |
| ![Aurora victory](docs/screenshots/victory-rotation-aurora.png) | ![Blossom victory](docs/screenshots/victory-rotation-jubel.png) | ![Starry terrace victory](docs/screenshots/victory-rotation-sternennacht.png) |

### Phoenix Flight


Akio's Phoenix Ascension now features a living, approaching firebird rather
than an already-present wingspan. Four newly illustrated transparent key
poses provide a raised wingbeat, spread wings, a lowered stroke and an
intermediate sweep. Time-based motion integrates them into the original
volcanic cinematic, with depth, banking, fiery feathers and a dramatic
arrival behind Akio. The existing camera, original character illustrations,
newly approved Japanese attack cry and actual board attack are integrated. The other six
companions' cinematics and all gameplay mechanics remain unchanged.

In the historical 10.8 build, Akio could be tried in **Astral Academy → Ultimate Lab**, with **2.5D** selected. Since 10.9, depth is the only cinematic renderer.
Full and Quick remain 3.60 and 0.92 seconds; 10.8 also offered Classic and Instant. Version 10.9 retains Instant but removes Classic.

| Approach | Wingbeat | Arrival |
| --- | --- | --- |
| ![Phoenix approaches](docs/screenshots/phoenix-flight-approach.jpg) | ![Firebird wingbeat](docs/screenshots/phoenix-flight-wingbeat.jpg) | ![Akio and the firebird](docs/screenshots/phoenix-flight-arrival.jpg) |

## Version 10.7 — Astral Ascendants

All seven companions now have an original illustrated **2.5D Cinematic
4.0** in battle, the Ultimate Lab and, for Ren, the introductory exercise.
Aoi's approved renderer, artwork and film sounds have been retained.
The other six share one deterministic perspective renderer while each
has distinct staging, key poses, lighting, camera paths and depth-sorted
spell geometry. Twelve new transparent illustrations and six background
paintings plus six individual transparent spell textures were created for
this update using the canonical designs. The title cards use an original
subset of the open-source Noto Serif CJK JP Bold font for the Japanese
Ultimate names (romanized fallback if the font is absent).

| Hero | Existing Ultimate | Individual choreography |
| --- | --- | --- |
| Aoi | Tidal Crown | Water palace, lotus awakening and tidal crown (unchanged) |
| Yuki | Crystal Waltz | Frozen palace, rotating crystal architecture, frost burst |
| Hana | Blossom Sanctuary | Flower sanctuary, unfolding petals and flourishing energy |
| Luna | Lunar Eclipse | Celestial observatory, eclipse and astral orbit |
| Ren | Duskblade | Thunder temple, branching lightning and a blade sweep |
| Kai | Emerald Grove | Ancient forest, roots growing into the canopy and leaves |
| Akio | Phoenix Ascension | Volcanic arena, ember rays and an unfolding fire phoenix |

**Historical 10.7 controls (Classic removed in 10.9):** open **Astral Academy → Ultimate Lab**, select a
companion and choose **2.5D – Cinematic 4.0**, then press **Trigger Ultimate**.
Press **V** or choose the classic 2D button to compare the same deterministic
practice board. The local Lab choice does not modify the profile. The global
**Ultimate cinematic style** setting controls battles and reuses the
existing saved Aoi style preference for compatibility. Depth is the default
for new profiles; existing choices are respected. In Classic, Aoi keeps
her complete original 2D film and the other six keep their historical
short cut-ins. No change to charging, targeting, move count, score,
rewards, or boss damage.

- Full = 3.60 seconds for every hero in Depth mode.
- Quick = 0.92 seconds with the eyes omitted; Instant and reduced motion
  bypass the cinematic. Space, Enter or Skip releases the pending hit;
  Escape pauses an active campaign battle. Real elapsed cinematic time
  keeps the soundtrack and film together on slower computers.
- New non-musical cinematic sound effects for six companions, with
  separately cut full and quick versions. Japanese voice files, existing
  voice selections and all music are unchanged; the actual hit sound
  remains independent.
- The six new scenes reuse projected geometry, bounded sprite caches and
  half-resolution layered effects. The character illustrations are
  deformed in real time; two illustrated key poses per companion use
  anime cuts rather than a full skeletal 3D model.

| Yuki | Hana | Luna |
| --- | --- | --- |
| ![Crystal Waltz](docs/screenshots/ascendants-yuki.jpg) | ![Blossom Sanctuary](docs/screenshots/ascendants-hana.jpg) | ![Lunar Eclipse](docs/screenshots/ascendants-luna.jpg) |
| **Ren** | **Kai** | **Akio** |
| ![Duskblade](docs/screenshots/ascendants-ren.jpg) | ![Emerald Grove](docs/screenshots/ascendants-kai.jpg) | ![Phoenix Ascension](docs/screenshots/ascendants-akio.jpg) |

![Ultimate Lab comparison in 10.7](docs/screenshots/ascendants-lab.jpg)

See the [cinematic design](docs/gameplay/cinematic-ultimates.md) and
[QA report](docs/qa/integration.md) for rendering and compatibility details.

## Version 10.6.2 — Aoi Cinematic 4.0: Depth Trial

Aoi's attack now includes an experimental **2.5D renderer** alongside
the preserved 2D cinematic. Both use the same eye close-up, duration,
Japanese voice, hit timing, exact target pattern and cost. The new
scene uses perspective projection, independently positioned stage
layers, a moving virtual camera, runtime character deformation,
depth-sorted magic, lighting and a cinematic water release. It is
real-time illustrated 2.5D, not a fully modeled 3D character or a
prerendered movie.

| 2D Cinematic 3.0 | 2.5D Cinematic 4.0 |
| --- | --- |
| ![Classic 2D stage and crown](docs/screenshots/aoi-v3-crown.jpg) | ![New perspective stage and crown](docs/screenshots/aoi-v4-crown.jpg) |
| ![Classic 2D release](docs/screenshots/aoi-v3-release.jpg) | ![New 2.5D release](docs/screenshots/aoi-v4-release.jpg) |

**Compare directly in the Ultimate Lab:** open Astral Academy → Ultimate Lab,
select Aoi, choose the 2D or 2.5D button at the bottom (or press **V**), then
use **Trigger Ultimate**. The comparison resets the same deterministic
practice board and does not change the saved profile. In Settings, the
separate **Ultimate cinematic style** (formerly Aoi cinematic style) controls actual battles. The new depth
style is the default; Classic 2D remains available. Full (3.60 s), Quick
(0.92 s), Instant and reduced motion continue to work independently.
The new scene projects its architecture, lotus and magic from different depths,
with a moving camera and occlusion by nearer objects. A 42 × 56 weighted
illustration mesh deforms individual hair, fabric and arm regions, using
the three original anime key poses. The original eye cut-in and camera-to-board
release remain. The film uses real elapsed time, so slower rendering does not
drag the cutscene out relative to the voice; normal grid timing is kept separate.
The 10.6.2 release changed only Aoi; since 10.7, the other six heroes have their own distinct films. Gameplay rules, economy and previously approved media remain unchanged. The more demanding CPU-rendered depth mode is an experiment;
choose 2D for a lighter presentation on slower PCs.

![In-game A/B comparison controls](docs/screenshots/aoi-v4-lab.jpg)

## Version 10.6.1 — Aoi Cinematic 3.0

A focused upgrade of Aoi's **Tidal Crown** cinematic, subtitled
*Celestial Blossom Awakening*. The approved eye close-up remains; the scene
then changes into a separately animated stage with three original character
poses, unfolding enchanted lotus petals, spiralling water, a summoned
water crown and a forceful forward release. A distinct non-musical cinematic
sound layer accompanies the movement; Aoi's approved Japanese voice and the
original board-hit sound remain separate.

| Lotus awakening | Water crown |
| --- | --- |
| ![Aoi rises on the unfolding lotus](docs/screenshots/aoi-v3-rise.jpg) | ![Aoi summons a luminous water crown](docs/screenshots/aoi-v3-crown.jpg) |
| **Forward release** | **Actual board hit** |
| ![Aoi releases the tide](docs/screenshots/aoi-v3-release.jpg) | ![The attack reaches the real puzzle board](docs/screenshots/aoi-v3-impact.jpg) |

**Try it:** Astral Academy → Ultimate Lab → Aoi → Activate Ultimate.
The Full, Quick and Instant modes, skip controls and reduced-motion behavior
remain. No campaign, progression, team or save-format changes, and no
changes to the other six ultimates. This is a real-time layered 2D
animation using original illustrated poses, not a fully rigged 3D character
or a prerecorded film. See the [cinematic design](docs/gameplay/cinematic-ultimates.md).

## Version 10.6 — Starlight Beginnings

### Local player profiles

Enter a name on the player screen. An existing name (case-insensitive,
ignoring surrounding spaces) restores that player's campaign, city, inventory,
festival progress, wardrobe, bonds, expeditions and preferences. A new name
starts from level one with zero coins and independent progress, with English
selected unless another language was explicitly chosen. The campaign and
endless leaderboards remain shared across local profiles. These are local
names, not password-protected accounts. Back up the entire save before upgrading;
do not roll back to an older version that does not understand multiple profiles.

| Player name screen | Updated Haven |
| --- | --- |
| ![Existing profile can be resumed](docs/screenshots/profile-v106.jpg) | ![Haven menu with Quit at the bottom](docs/screenshots/haven-v106.jpg) |

### First steps and expedition guidance

The first campaign level now begins with three interactive, deterministic
exercises drawn from the existing Astral Academy. Read each introduction and
perform its marked moves yourself:

1. Create a Petal burst with a five-portrait L/T match, then activate it
   on the same board by swapping it with a neighbour.
2. Combine the Petal burst and Soul aura to create a powerful chain.
3. Learn Ultimate charge and trigger Ren's Duskblade attack (F5).

After the three completed lessons, the course introduces the broader Astral
Academy and Ultimate Lab. Training consumes no currencies, gives no campaign
rewards, and is recorded separately for each profile. The Expeditions screen
also introduces missions, route unlocking, victory-based progress and
claiming rewards the first time a player opens it.

| First steps | Expedition introduction |
| --- | --- |
| ![First steps with Petal burst instructions](docs/screenshots/onboarding-v106.jpg) | ![Expedition tutorial](docs/screenshots/expedition-tutorial-v106.jpg) |

### Shop and memories

| Power-up | Price (coins) | Effect |
| --- | ---: | --- |
| Hammer | 50 | Target one tile |
| Time crystal | 150 | Extra moves |
| Star whirl | 100 | Shuffle the board |
| Astral blessing | 250 | Fill the gauge of one eligible companion |

Activate the Astral blessing with 4, then click a companion or use F1–F7.
An invalid selection, cancelled action, or failed save spends nothing.
It does not itself perform an attack or increase the two-Ultimate budget.
The Memory Album now includes 21 different encounter illustrations (one
for every companion moment), rather than three copies of the same portrait.

| Updated shop | Distinct encounter illustrations |
| --- | --- |
| ![Four power-ups](docs/screenshots/shop-v106.jpg) | ![Encounter album](docs/screenshots/encounter-album-v106.jpg) |

### Festival wardrobe additions

Three additional illustrations supplied by the project owner reward the
completion of the corresponding festival episode: Aoi (Summer), Yuki
(Halloween), and Ren (Christmas). Previous seasonal rewards, regular festival
outfits and signature outfits remain available. Previously completed episodes
also qualify for their additional costume; no second coin reward is granted.
The outfits can be equipped in the wardrobe, reflected in avatars, and
collected in the Memory Album. The main narrative continues to use the
canonical standard clothing.

| New festival rewards | Seasonal wardrobe |
| --- | --- |
| ![Summer completion rewards](docs/screenshots/festival-outfits-v106.jpg) | ![Aoi equipped in Pearl Tide](docs/screenshots/wardrobe-seasonal-v106.jpg) |

The additional costumes are **Pearl Tide** (Aoi), **Lantern Enchantress**
(Yuki) and **Aurora Sentinel** (Ren). The complete album now contains 90
entries, 28 of them outfits.

### Aoi's Cinematic Ultimate 2.0

Aoi's Tidal Crown is the first upgraded cinematic. **Celestial Blossom
Awakening** is the cinematic theme, not a change to the attack's actual
gameplay rules. A cinematic camera, layered motion, blossom and water
particles, eye cut-in, an animated magical lotus and rose/gold energy
lead into the real board attack. The cinematic is time-based, can be skipped
with Space/Enter or the on-screen control, and never hides the ensuing tile
and damage animations. Settings offer Full, Quick and Instant modes;
reduced motion takes precedence. This was the version 10.6 presentation;
the six individual upgrades arrived in version 10.7.

![Aoi eye cut-in](docs/screenshots/aoi-eyes-v106.jpg)

| Cinematic title shot | Actual board effect after the cinematic |
| --- | --- |
| ![Aoi full-screen cinematic](docs/screenshots/aoi-cinematic-v106.jpg) | ![Tidal Crown board attack](docs/screenshots/aoi-impact-v106.jpg) |

The full cinematic runs for 3.6 seconds and the quick version for 0.92
seconds in full motion mode. It is an animated 2D composition rather than
a rendered anime video. At version 10.6, the six other cut-ins remained short;
in version 10.7 they did so only in Classic; the Classic option was removed in 10.9. Instant bypasses all Ultimate cut-ins. The [Ultimate Lab](docs/gameplay/cinematic-ultimates.md)
is the ideal place to compare modes without affecting progression.

### Approved Japanese character voices (private evaluation)

Fourteen utterances were recovered from the project owner's three
previously approved HeyGen recordings (Aoi 4, Hana 4, Ren 6) and extracted
as individual game clips. The default voices now use these approved
performances in appropriate situations, including choices, results,
special abilities and their Ultimate action cries. Aoi and Hana retain
the alternative A/B name-call recordings in the historical voice archive.
As of 11.2, the Settings screen no longer auditions or selects variants. Existing custom files take priority.
Other characters retain their previous audio. These approved action cries
do **not** contain the literal Ultimate names; new synthesis was blocked
by the provider's credit limit. The originals and cuts are unmodified in
pitch or tempo, but individual cuts use the game's Ogg playback format.

**Distribution:** the HeyGen recordings are for the owner's private local
evaluation only unless public/commercial redistribution rights are confirmed.
The original generation plan is not verified. Do not publish the MP3 or OGG
files in `medien/stimmen/heygen/` on GitHub (excluded by the nested
`.gitignore`); the game automatically falls back to existing voices if
they are absent. Review the [HeyGen terms](https://www.heygen.com/terms)
before distributing these media. No new HeyGen generation was completed during this release. The other four voice profiles are deferred.

See [Starlight Beginnings](docs/gameplay/starlight-beginnings.md) for precise
mechanics and compatibility.

## Version 10.5 — Echoes of Adventure

Two new interconnected systems extend your adventures in Astral Haven.

### Companion expeditions

Open **Expeditions** from the Haven menu (E). Send up to two different
available companions along five routes that unlock with the campaign.
Companions remain available in combat. Each successful campaign or festival
puzzle (including replays) advances active expeditions once; defeats,
academy practice, the atelier, endless mode, and waiting do not count.
Collect city resources after the required 2–4 victories. A matching route
also offers a unique personal keepsake with a short discovery story; repeated
trips give resources rather than duplicate keepsakes. A green notification on
  the Haven button indicates ready-to-claim assignments. Cancelled expeditions
grant no reward.

![Expedition screen](docs/screenshots/expeditions.jpg)

### The Memory Album

Open **Memory Album** (M) in Haven. Six galleries collect story memories,
companion biographies, completed encounters, outfits, defeated guardians
and expedition keepsakes (87 entries in all, including seven individually illustrated keepsakes). Five brand-new illustrated chapter memories unlock
after the corresponding guardian victories. Every collected campaign scene
and completed bond encounter is replayable without changing earlier choices
or progression. Browse with keys 1–6, arrow keys and Page Up/Down, replay
with Enter, switch language with Tab and return with Escape. Collected
artwork can be opened in an aspect-ratio-preserving full-screen view.

| The First Bridge | The Lost Ray | What We Carry On |
| --- | --- | --- |
| ![Chapter I](medien/grafiken/album_0.jpg) | ![Chapter II](medien/grafiken/album_1.jpg) | ![Chapter III](medien/grafiken/album_2.jpg) |

| Chapter memories | Collected keepsake |
| --- | --- |
| ![Memory Album screen](docs/screenshots/memory-album.jpg) | ![Illustrated keepsake](docs/screenshots/album-keepsake.jpg) |

### Character and audio refinement

- All 21 encounters have expanded dialogue, character history, emotional
  development and contextual reactions (15 story/dialogue beats across nine
  pages per chosen branch; 294 newly authored bilingual lines), preserving the original choices
  and unlock progression. Main-story clothing remains canonical.
- Total character XP and progress towards the next character rank are clearly
  separated. German uses Charakter-EP consistently. Bond ranks and player
  ranks are separate systems, not a second kind of character XP.
- Six individually voiced original Japanese Ultimate attack names replace
  the former English clips. Ren's requested voice profile could not be
  generated; Ren instead uses the existing Japanese Kirameke! fallback,
  with his own Ultimate sound effect retained. Earlier combo voices and
  all seasonal music remain unchanged. The new clips have been technically
  decoded and checked with SDL dummy audio, not independently auditioned.
- The festival screen no longer displays the offline disclaimer. Future
  costumes will deliberately vary each character's colour palettes, silhouettes
  and style; all existing costumes remain.

![Expanded encounter example](docs/screenshots/expanded-encounter.jpg)

See [Echoes of Adventure](docs/gameplay/echoes-of-adventure.md) for precise
mechanics and compatibility. Existing profiles are migrated with an optional
expedition record. No portable executable is shipped.

## Version 10.4 — Astral Ascension

The fourth and fifth roadmap milestones introduce seven unique companion
Ultimates and four permanent seasonal festival episodes. These are additions
to the existing campaign, not replacements for the ordinary Astral Powers,
team attacks, story or character progression.

### Companion Ultimates

Each companion has their own charge meter and an ultimate attack, with a
distinct target pattern, original illustrated cut-in, VFX, voice call and
sound effect (voice calls updated in version 10.5).

| Companion | Ultimate | Target pattern | Key |
| --- | --- | --- | --- |
| Aoi | **Tidal Crown** | Two adjacent rows | F1 |
| Yuki | **Crystal Waltz** | Up to 16 portraits near crystals, otherwise in the corners | F2 |
| Hana | **Blossom Sanctuary** | Diamond-shaped burst of up to 13 portraits | F3 |
| Luna | **Lunar Eclipse** | Both main diagonals | F4 |
| Ren | **Duskblade** | An entire row and column | F5 |
| Kai | **Emerald Grove** | Kai and nearby portraits, up to 16 | F6 |
| Akio | **Phoenix Ascension** | A 4 × 4 square | F7 |

| Tidal Crown | Crystal Waltz | Blossom Sanctuary | Lunar Eclipse |
| --- | --- | --- | --- |
| ![Aoi](medien/grafiken/ultimate_0.jpg) | ![Yuki](medien/grafiken/ultimate_1.jpg) | ![Hana](medien/grafiken/ultimate_2.jpg) | ![Luna](medien/grafiken/ultimate_3.jpg) |

| Duskblade | Emerald Grove | Phoenix Ascension |
| --- | --- | --- |
| ![Ren](medien/grafiken/ultimate_4.jpg) | ![Kai](medien/grafiken/ultimate_5.jpg) | ![Akio](medien/grafiken/ultimate_6.jpg) |

- Charge a companion by removing 12 of their portraits through valid swaps
  and their cascades. Ultimate attacks and standalone power-ups do not
  charge the meters. Invalid swaps do not charge them either.
- A campaign or festival puzzle allows **two Ultimates in total**, with
  each companion's Ultimate usable at most once in that puzzle. Activating
  one consumes no move and resolves through the ordinary puzzle engine.
  Endless and the puzzle atelier retain their separate rules.
- Hover over a companion's Ultimate control to inspect the target preview;
  select a charged companion from the interface or press F1–F7 while the
  board is ready for input. A brief 0.68-second illustrated introduction
  clears before the corresponding board and full-screen VFX play.
  Reduced motion skips the cinematic overlay.
- Open the **Ultimate Lab** from the Astral Academy (`U` on its lesson menu).
  All seven attacks are available on isolated repeatable practice boards.
  Select a companion with the mouse, arrow keys or F1–F7, then press Enter
  or Space to activate the pre-charged ability. Practice uses real target
  rules and VFX and grants no campaign or festival rewards.

![Companion Ultimate charge meters and battle HUD](docs/screenshots/ultimate-hud.jpg)

| Illustrated Ultimate cut-in | Actual attack effect |
| --- | --- |
| ![Ultimate cinematic](docs/screenshots/ultimate-cutin.jpg) | ![Ultimate effect on the board](docs/screenshots/ultimate-attack.jpg) |

[Ultimate Lab screenshot](docs/screenshots/ultimate-lab.jpg)

### Permanent festivals

Open the **Festivals** destination in the game modes menu. Four seasonal
episodes are available all year offline, with a short bilingual story,
three sequential puzzle stages each, individual high scores, themed
backgrounds, particles, music and a cosmetic reward. No calendar, countdown
or internet connection restricts their availability.

| Festival | Guide | Final outfit | New soundtrack |
| --- | --- | --- | --- |
| Sakura | Hana | Blossom Poetry | Lanterns in Bloom |
| Summer | Kai | Sunlit Coast | Sunlit Shores |
| Halloween | Luna | Moonlit Masquerade | Moonlit Masquerade |
| Winter | Akio | Winter Ember | Snowlight Promise |

| Hana · Blossom Poetry | Kai · Sunlit Coast | Luna · Moonlit Masquerade | Akio · Winter Ember |
| --- | --- | --- | --- |
| ![Sakura outfit](medien/grafiken/festival_outfit_sakura.jpg) | ![Summer outfit](medien/grafiken/festival_outfit_sommer.jpg) | ![Halloween outfit](medien/grafiken/festival_outfit_herbst.jpg) | ![Winter outfit](medien/grafiken/festival_outfit_winter.jpg) |

The original seasonal puzzle is the first stage of each episode. Complete
it to open its second and then third stage. Later stages introduce
additional crystal seals, collection goals and higher score targets. Each
first victory awards 75, 100 or 125 coins respectively (300 coins total per
festival); repeat victories never duplicate the one-time stage reward.
Finishing a festival unlocks its new companion outfit. Preview or equip it
through the wardrobe, without replacing previously earned clothing or
changing the standard clothing used in the campaign's story illustrations.
Earlier festival progress still counts toward the first stage. Actual
Pygame screenshots below use isolated demonstration profiles.

Select a festival with the mouse or keys `1`–`4`, choose a stage with
`1`–`3` or the arrow keys, and press Enter to play an unlocked stage.
The festival's detail view also links to the associated companion's
wardrobe (`K`). Existing campaign progression and story scene IDs remain
separate from these twelve puzzle stages.

![Seasonal festival selection](docs/screenshots/festivals-hub.jpg)

| Festival stage and its objectives | Unlocked new festival outfit |
| --- | --- |
| ![Festival stage](docs/screenshots/festival-stage.jpg) | ![Seasonal wardrobe](docs/screenshots/festival-outfit.jpg) |

[Festival victory screenshot](docs/screenshots/festival-victory.jpg)

All four seasonal music cues are original 58.8-second loops generated with
Sound for these environments. The soundtrack player now offers 13 tracks.
The original seven synthetic English Ultimate calls from 10.4 (replaced or supplemented in 10.5 and 10.6) and distinct magical effects use the
existing non-overlapping voice queue and separate effects channel; the
earlier combo voices remain. The audio files were decoded, measured and
tested with SDL dummy audio. Their artistic sound and pronunciation have
not been independently checked by listening, and physical Windows audio
output remains untested.

See [Astral Ascension: mechanics and interface](docs/gameplay/astral-ascension.md)
for the rules, save compatibility and exact artwork/audio provenance.

## Version 10.3 — Astral Triumph

The three improvements are fully interactive rather than static concept art:

- **Companion wardrobe:** directly from Heroes & Talents, choose **Outfits** or
  press `K`. Preview the standard, festival and individual signature outfits side
  by side; locked outfits remain previews until earned. Click a card, press
  `1`–`3`, or use the arrow keys and Enter to equip it. Exact outfit selection
  uses the existing atomic save transaction. The equipped image is shared by
  the character dashboard, profile avatar and companion thumbnails.
  Escape returns to the character dashboard. The board retains standard
  matching symbols for reliable recognition.
- **Story expressions:** 35 original new standard-clothing illustrations,
  comprising four additional expressions and a personality-specific signature
  pose for each of the seven companions. All 42 artwork variants (including
  the seven original standard portraits) appear across the existing 216
  bilingual dialogue lines. The speaker and listener respond according to
  the written scene, including replay and previous-line navigation; equipped
  outfits never override the story art. Story text, IDs and unlock rules are
  unchanged. Missing art falls back to original portraits.
- **Animated victory results:** three original celebration illustrations
  featuring all seven companions across different poses, including a dedicated
  guardian victory. The actual number of earned stars reveals sequentially with
  ascending chimes, thresholds remain visible, the score counts up and four
  individually illustrated resource icons accompany the earned rewards.
  The rank bar animates the exact change in player XP; new records are shown
  only when the saved best score improves. The next unlocked campaign level
  has a preview with guardian or world artwork. World map, next level and
  replay operate against the actual game state. Defeat, final campaign level
  and additional modes have appropriate results and return routes.
- **Accessibility & persistence:** reduced motion shows the actual final
  values immediately. Results do not award anything twice, and a failed
  write displays no fictional rewards. The existing save format remains
  compatible, and no new campaign rules or economy values have been added.

Screenshots are captured from the running game under SDL dummy video, using
a temporary demonstration profile. They are not flattened UI mock-ups.

![Actual animated victory interface, after the reveal](docs/screenshots/victory-normal.png)

![Guardian victory with English localization](docs/screenshots/victory-boss.png)

![Companion wardrobe with unlocked signature costume](docs/screenshots/wardrobe.png)

![Standard-outfit story expressions](docs/screenshots/story-expressions.png)

**Result controls:** Enter / Space activates the selected button; left and
right select a button, R replays a completed campaign stage when available,
M / Escape returns to the level map or mode menu, Tab switches language.

## Version 10.2 — Living Bonds

Living Bonds connects the companion dashboard with Astral Haven through
individual relationship stories. Open **Bonds & encounters** in the hero
portal (or press `B`), or follow the rotating Haven encounter card.

- Seven personal story paths explore the companions' different personalities,
  motivations and interests. Campaign progress unlocks encounters in order,
  respecting when the characters join the story. Relationships are optional and
  never required to win a puzzle level. All 21 encounters are bilingual,
  with choices and distinct character reactions. Friendship is always possible;
  five companions have an optional romantic date choice, while Aoi and Yuki
  retain their established relationship and offer personal friendship scenes.
  Completed moments can be replayed, and relationship choices are reversible.
- Each companion has a personal signature costume, distinct from the existing
  festival wardrobe. Seven original outfit illustrations and 14 additional
  expressions/poses are selected to suit the specific scene and response. An
  outfit unlocks after two completed encounters and
  can be equipped or removed. It changes the character's large dashboard and
  resting battle portraits, without changing puzzle tiles or power animations.
- Astral Haven evolves throughout a simulated day, with atmospheric lighting,
  different weather, illuminated constructed buildings and individual movement
  patterns. A full simulated day lasts 128 seconds; clear weather, petal wind
  and rain cycle independently over 107 seconds. The encounter card links
  directly to an available featured companion.
  The existing city economy, building controls, academy and campaign remain.
- Both languages and the reduced-motion option are supported. Existing save
  data remains compatible; bond progress is a new optional save field.
  Reduced motion keeps Haven in a static daytime scene. The original title
  artwork now stays visible for two seconds before the name-entry screen.

See [Living Bonds and the living city](docs/ui/living-bonds.md) for the controls
and technical details.

### Signature outfits

| Aoi · Tidal Silks | Yuki · Crystal Archivist | Hana · Blossom Tea Ceremony | Luna · Midnight Observatory |
| --- | --- | --- | --- |
| ![Aoi](medien/grafiken/bindung_0.jpg) | ![Yuki](medien/grafiken/bindung_1.jpg) | ![Hana](medien/grafiken/bindung_2.jpg) | ![Luna](medien/grafiken/bindung_3.jpg) |

| Ren · Twilight Watch | Kai · Emerald Herbalist | Akio · Ember Artisan |
| --- | --- | --- |
| ![Ren](medien/grafiken/bindung_4.jpg) | ![Kai](medien/grafiken/bindung_5.jpg) | ![Akio](medien/grafiken/bindung_6.jpg) |

### In-game screenshots

![Living Bonds portal with an original costume preview](docs/screenshots/living-bonds.png)

![Personal encounter and dialogue options](docs/screenshots/living-bonds-dialogue.png)

![A signature outfit equipped](docs/screenshots/living-bonds-outfit.png)

| Day | Dusk |
| --- | --- |
| ![Day in Astral Haven](docs/screenshots/living-haven-day.png) | ![Dusk in Astral Haven](docs/screenshots/living-haven-dusk.png) |
| **Night and rain** | **Dawn** |
| ![Illuminated city at night](docs/screenshots/living-haven-night.png) | ![Morning light](docs/screenshots/living-haven-dawn.png) |

## Version 10.1 — Astral Awakening

The original splash duration in version 10.1 was one second; it is now two seconds in 10.2.

The approved battle and guardian-arena concepts are now implemented as live,
interactive interfaces. The city, world atlas and hero dashboard from version
10.0 remain available.

- **Normal battle:** a large companion illustration and matching world
  atmosphere, a clear golden-edged interactive board, a seven-power legend,
  and a dedicated HUD show the actual score, remaining moves, objectives,
  star thresholds and available power-ups. The board and click targets are
  coordinated; the existing controls and matching rules still apply.
- **Guardian arena:** the original guardian artwork dominates the arena without
  a portrait-card border. Real guardian and Bond health, phases, weakness,
  incoming-attack signals, and battle objectives are displayed with five
  world-specific visual palettes. Existing guardian transformations remain
  tied to the actual damage and animation sequence.
- **Cinematic timing:** an initial guardian entrance takes approximately
  0.9 seconds once the battle can begin; the defeat presentation takes one
  second after the actual combat effects. The effects respect pause and
  reduced-motion settings. Special-power effects originate at the real
  board position in either layout.
- **Original title:** the original ensemble title artwork
  (`medien/grafiken/hauptmenue.jpg`) and logo return as a one-second,
  non-blocking startup splash, immediately before the existing name-entry
  screen. Input cannot unintentionally pass through to the form.
- **Release:** source code only. Existing game rules, save format, campaign,
  stories, academy lessons, soundtrack, inventory and player progress
  remain unchanged.

These are functional implementations inspired by the visual references,
not non-interactive images or pixel-for-pixel reproductions.

See [the battle and startup interface guide](docs/ui/kampf-und-start.md)
for layout and technical details.

### In-game screenshots

Captured directly from the running game.

**Normal battle**

![Normal battle with companion and actual level objectives](docs/screenshots/battle-normal.png)

**Guardian arena**

![Guardian arena with actual battle state](docs/screenshots/battle-boss.png)

**Original title presentation**

![Original ensemble artwork and logo during startup](docs/screenshots/startup.png)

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
continues to be supported.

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
  backgrounds and guardians with animated transitions. Since version 10.3,
  story expressions and character-specific poses use 42 original standard-
  clothing portrait variants; the wardrobe never overrides these images.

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

The separate Ultimate Lab introduced in 10.4 provides seven additional
free practice boards, one for each fully charged companion Ultimate.
These are repeatable demonstrations of real attacks, not new persistent
mastery lessons; the original 55-lesson curriculum is unchanged.

| Academy key | Action |
| --- | --- |
| Tab / 1–7 (lesson selection) | Change training module |
| Arrow keys and Enter | Select lesson / select and swap adjacent portraits |
| D | Demonstrate the lesson |
| R | Restart the practice board |
| H | Toggle move hint |
| N | Next lesson after mastery |
| U (lesson selection) | Open Ultimate Lab |
| F1–F7 (Ultimate Lab) | Choose a companion |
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
| F1–F7 (campaign and festivals) | Activate an available companion Ultimate |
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
- **Astral Academy:** 55 isolated, repeatable real-engine lessons with persistent mastery, plus the seven-attack Ultimate Lab.
- **Endless:** pursue a high score with your preferred region.
- **Festivals:** four permanent seasonal mini-stories, twelve themed puzzle stages, four exclusive cosmetic outfits and one-time stage rewards.
- **Puzzle atelier:** design and test a custom puzzle configuration.
- **Team powers:** special companion pairings and combination effects.
- **Heroes & Talents:** individual hero illustrations, dialogue, lore, experience, talents, avatar frames and unlockable costumes.
- **Missions and achievements:** local daily goals and persistent achievements.
- **Local leaderboard:** player names, campaign results and endless records.
- **Magic shop:** spend earned coins on illustrated power-ups.

Living Haven provides all previous main-menu destinations; the World Atlas and hero dashboard also provide shortcuts to existing systems such as the academy. No account, server or online multiplayer is required.

## Audio and accessibility

Thirteen original looping instrumental tracks are bundled:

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
| Lanterns in Bloom | Sakura festival |
| Sunlit Shores | Summer festival |
| Moonlit Masquerade | Halloween festival |
| Snowlight Promise | Winter festival |

The soundtrack player previews all thirteen tracks. The re-composed boss theme is documented in [its music provenance and reproduction guide](medien/musik/QUELLE-BOSS.txt). Three original pieces accompany story scenes and academy training; see [music provenance and reproduction](medien/musik/QUELLE-STORY.txt). Four original generated cues accompany [seasonal festivals](medien/musik/QUELLE-FESTIVAL.txt). Dedicated effects accompany moves, cascades, powers, guardian attacks and victories. Short synthetic Japanese reactions include Sugoi, Kawaii, Perfect, Kirameke and Yatta. The previous six [Ultimate calls](medien/stimmen/standard/QUELLE-ULTIMATES.txt) use individual synthetic Japanese voices and attack names in both interface languages. The optional private [approved cast](medien/stimmen/heygen/QUELLE.md) adds Japanese action cries for Aoi, Hana and Ren; Ren retains the generic Japanese fallback when this pack is absent. All seven individual sound effects remain. The source release includes default voice files; use the existing import utility for properly licensed custom combo voices or add appropriately named personal Ultimate voice files as explained in [the voice guide](medien/stimmen/README.md).

The game supports English and German, keyboard navigation, mouse input, resizable windows, fullscreen, configurable music/effect volume and reduced motion. Reduced motion suppresses cinematic overlays and most decorative movement while retaining textual combat feedback.

## Save data and troubleshooting

Save data and logs are stored in the user's local application-data directory. On Windows, back up:

```text
%LOCALAPPDATA%\KizunaAstralBloom
```

Version 9.0 adds two independent progress lists for viewed story scenes and mastered academy lessons. Existing version 8.1 saves are migrated with empty lists while preserving campaign, city and character progress. Existing completed levels unlock their story archive entries without requiring a replay. Upgrading from version 9.0 preserves mastery of a combined create-and-activate lesson only if both former individual lessons were mastered. Uncombined lesson progress remains preserved; campaign resources and level progression are unaffected. Versions 10.0 and 10.1 use the existing save data for all redesigned views and do not introduce a new game-economy or campaign schema. Version 10.2 adds optional relationship records; old profiles migrate with empty bond progress while retaining existing costumes and progression. Version 10.3 uses the same outfit fields and save schema; story expressions and result animations are presentation-only. Version 10.4 retains the original festival stage-one reward marker and score key, introduces additional stage markers/records and an optional selected-seasonal-outfit mapping. Existing unlocked costumes, festival completion markers, campaign progress and coins remain; previous stage-one rewards cannot be collected again. Ultimate charge is temporary for each puzzle and not stored as permanent character progression. Version 10.5 adds an optional validated expedition record including active trips and collected keepsakes. The album is derived from existing progress and needs no duplicate save fields. Successful changes are written atomically, with backup recovery for invalid saves. Keep a backup before updating or replacing files. Version 10.6 extends local names into separately persisted player profiles with shared campaign and endless leaderboards. Names are not online accounts or authentication. Never downgrade without restoring a compatible backup. Version 10.8 adds the local lock and `spielstand.profile.json` recovery archive beside the main save and `spielstand.bak`; keep all of them together. It cannot reconstruct missing progress when no valid snapshot exists.

If the source edition does not start, verify that the ZIP was fully extracted, Python 3.12 is available, and dependencies were installed into the same environment used to launch `main.py`. Check the terminal output and `logs/spiel.log` in the local application-data folder. Missing artwork or audio should degrade gracefully where supported, rather than silently losing saved progress.

## Development and testing

**Version 11.3:** 497 distinct automated cases passed: 496 passed in the full
three-group regression, and one older hero-dialogue assertion was updated
to reflect the intentionally changed bond greeting, then passed its final
targeted rerun. The assertion still checks text bounds, correct per-character
and per-language content, XP and unchanged save data.
See [integration and QA](docs/qa/integration.md) for all test details.
The existing media files are unchanged except for the artwork documentation.
Native Windows execution, real-world FPS and physical audio remain untested.

**Historical version 11.2:** 457 distinct automated cases passed: the 453-case regression
run (three disjoint groups of 151) and the final 27-case targeted rerun,
including four newly added sprite hit-mask checks. The final rerun covered
all new city-event, artwork, foreground-flight and main-menu integration
tests. See [integration and QA](docs/qa/integration.md) for the environment
and limitations. Actual Windows FPS and the physical game-audio mix are not
verified.

**Historical version 11.1:** all 430 collected automated cases in 48 test files passed
in three disjoint parallel groups (144/143/143). This includes 17 new
tests for actual character poses, city population and the live city tour.
See [integration and QA](docs/qa/integration.md) for renderer measurements,
test environment and remaining Windows verification.

**Historical version 11.0:** 413 distinct automated cases passed across the full regression run and final targeted rerun. The full run reported 412 passes and one older mixer test double that did not accept the new looping-sound API; after updating the test double, all 28 cases in the affected voice/animation and Haven interaction files passed. See [detailed verification](docs/qa/integration.md) for limitations and renderer measurements.

**Historical version 10.9:** 380 distinct automated cases passed across regression and final targeted runs; see [detailed verification](docs/qa/integration.md) for the corrected/retested cases and measured renderer performance. Native Windows FPS and physical audio remain untested.

**Historical version 10.8:** 359 distinct automated cases passed across regression and final targeted runs; see [detailed QA](docs/qa/integration.md) for the two corrected/retested cases, final profile subprocess coverage and limitations.

The codebase uses German identifiers and explanatory comments, with separate model, presentation, persistence and audio modules. The original source includes the following development structure:

```text
Kizuna-Astral-Bloom/
├── main.py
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
│   ├── kampfoberflaeche.py  Normal battle presentation
│   ├── bossarena.py       Cinematic guardian presentation
│   ├── narrativ.py        Story scenes and archive
│   ├── akademie.py        Deterministic training on real rules
│   ├── akademieoberflaeche.py  Training presentation
│   ├── ultimates.py        Character-specific Ultimate targets and limits
│   ├── ultimateoberflaeche.py  Ultimate HUD, cut-ins and practice lab
│   ├── aoi_25d_szene.py    Perspective stage and spell effects
│   ├── aoi_25d_figur.py    Weighted illustration mesh and effect anchors
│   ├── heldenkino.py      Shared 2.5D engine with six distinct choreographies
│   ├── festivaloberflaeche.py   Seasonal stage selection and stories
│   ├── havenoberflaeche.py  Living Haven main menu
│   ├── atlasoberflaeche.py  Interactive World Atlas
│   ├── heldenoberflaeche.py Heroes & Talents dashboard
│   ├── weltoberflaeche.py  Shared navigation and other views
│   ├── speicherung.py     Save validation and transactions
│   └── ...                Effects, audio, localization and other modules
├── tests/
└── werkzeuge/             Music, voice and development utilities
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

**Historical version 10.7 validation:** 330 distinct cases passed (312 previous,
8 new film integration/audio/onboarding tests, 10 new renderer cases).
Four groups passed 43 + 93 + 92 + 92 tests. After the final textured
effects and Japanese titles were installed, all 18 new tests passed
again. Two historical assertions were explicitly scoped to the retained
Classic mode; new tests assert Full and Quick timing and exactly-once
voice/hit behavior for all six new films. All 195 previous game graphics,
41 previous voice files/documents, 16 soundtrack files/documents, Aoi's
effects and original title font, campaign/story data and gameplay/save
modules were checked byte for byte against version 10.6.2. English
visual review included eye close-ups, signature shots, final attacks and
board reveals, with bilingual UI tests. Native Windows FPS and physical
audio playback remain untested.

The software-only renderer uses a shared 42 × 56 weighted texture mesh,
480/565 px adaptive sampling for illustration motion, three reused
640 × 360 effects buffers and bounded caches. Median renderer-only
stage-frame times measured in an isolated Linux process (48 frames per
hero): Aoi 64.44 ms, Yuki 40.24 ms, Hana 69.96 ms, Luna 37.81 ms,
Ren 39.19 ms, Kai 33.52 ms, Akio 38.87 ms. These timings do not guarantee
60 FPS. The actual game uses real elapsed film time; low-end PCs can
choose Quick, Classic or Instant. No GPU backend or full 3D engine.
The separate 30.1-second showcase is an offline render of actual
Ultimate Lab frames with the existing voices and cinematic sound effects
mixed into its audio track, not a real-time FPS recording.

**Historical version 10.6.2 validation:** 312 distinct automated cases passed
(292 prior, 20 new). Staged groups passed 90 + 69 + 80 + 62, followed by
two new timing checks and nine isolated character/stage renderer checks.
The final targeted run passed 44 cinematic, integration, and audio tests.
Eight sampled Classic 2D cinematic frames matched version 10.6.1 pixel
for pixel; all 191 existing graphics files, 41 voice files/documents, 16
soundtrack files/documents, three effect files and campaign/story data
were retained. In a 216-frame renderer-only benchmark per style, under
parallel Linux test load, Classic had a 21.33 ms median (p95 75.27 ms);
Depth Trial had a 32.06 ms median (p95 121.90 ms). These are not full-game
measurements or a Windows FPS guarantee. The silent comparison MP4
was generated separately from 300 actual paired gameplay renders at
60 frames per second offline. It is not a real-time performance recording.
Native Windows execution and physical audio output remain untested.

**Historical version 10.6.1 validation:** 292 distinct automated cases passed
(90 + 69 + 80 + 48 + 5), including 16 new checks for the cinematic
renderer, deterministic timeline, missing-media fallback, audio decoding,
dedicated sound channel, pause, skip, reduced motion and the real training
and combat integration. The 216-frame renderer-only benchmark under Linux
had a 20.34 ms median and 36.32 ms 95th percentile; this is not a Windows
or full-game frame-rate guarantee. All 184 prior graphics files, 41 prior
voice files/documents, 16 prior soundtrack files/documents and four data
files are byte-identical to 10.6. No new save schema or gameplay rules.

**Historical version 10.6 validation:** 276 distinct automated cases passed in four
isolated Linux/Pygame regression groups (90, 69, 80 and 37). These cover
local profile migration and atomicity, the three deterministic introductory
exercises, shared ranking, shop purchase/consumption/rollback, wardrobe and
album rewards, English/German UI rendering, the approved voice clips and
old-audio fallback, and Aoi's full/quick/instant cinematic with skip,
pause, reduced motion and exactly-once hit and voice requests. The final renderer optimization was subsequently verified by all eight
cinematic tests. All 16 previous soundtrack files and provenance documents
were byte-identical to 10.5. Native Windows execution, physical
audio output and independent listening remain untested.

**Historical version 10.5 validation:** All 239 distinct automated tests passed (223
previous cases and 16 new cases). The initial parallel groups passed 90,
65 and 80 tests; two tests in the middle group had been collected before
the final UI/encounter test updates and passed in their targeted reruns.
Two new encounter tests also passed. Final targeted runs verified the
updated Haven and Atlas labels, all album and expedition cases (16 tests)
and the three encounter cases. All tests ran under Python 3.12.16 /
Pygame 2.6.1 on Linux with SDL dummy video and audio. Each process reported
one third-party plugin deprecation warning. The 16 existing music files
and documentation files matched the preceding release byte for byte.
Actual UI screenshots were reviewed; 588 new German/English dialogue lines
were checked for fit. Native Windows execution, physical audio and
independent listening verification remain outstanding.

**Historical version 10.4 validation:** All 223 automated tests passed (188 previous
cases and 35 new cases) in three isolated parallel processes (90 + 67 + 66)
under Python 3.12.16 / Pygame 2.6.1 on Linux with SDL dummy video and audio
drivers. The longest process completed in 167.92 seconds. One third-party
pytest plugin deprecation warning per process, no failures. Dedicated audio
tests included decoding the festival loops and distinct Ultimate files,
separate sound channels, voice queue and safe fallback.
Native Windows execution and physical audio output are not tested. A subjective
listening pass of the new generated music and voice pronunciations is outstanding.

**Historical version 10.3 validation:** all 188 automated tests passed (157 previous
cases and 31 added cases) in three isolated parallel processes (55 + 72 + 61)
under Python 3.12.16 / Pygame 2.6.1 on Linux with SDL dummy video and audio
drivers. Overall wall time was 153 seconds. Tests cover wardrobe persistence
and exclusive selection, all story expression assets and deterministic
dialogue direction, star timing, genuine score/reward/XP differences,
resource limits, save failure, navigation, both languages, reduced motion,
all existing gameplay and Academy regressions. Real Pygame screenshots were
visually reviewed. Each process reported one third-party pytest plugin
deprecation warning; no tests failed. Native Windows execution and physical
audio output remain untested.

**Historical version 10.2 validation:** all 157 automated tests passed (127 previous tests
and 30 new cases) in five isolated parallel test processes under Linux/Pygame
with SDL dummy video/audio drivers, in 74 seconds overall. The tests cover
all 21 encounters, both languages, progression gates, save migration and
rollback, relationship choice, outfit exclusivity, the original two-second
splash, all 21 new media files, the city atmosphere and interaction, plus the
existing campaign, Academy and combat suite. One third-party pytest plugin
deprecation warning per process was reported; no test failed. Native Windows
execution and physical audio output remain untested.

**Historical version 10.1 validation:** all 127 automated tests passed (108 existing
regressions plus 19 new cases) in 103.08 seconds under Linux/Pygame using
SDL dummy video/audio drivers. One third-party pytest plugin deprecation
warning was reported; no test failed. The new cases exercise both battle
layouts, actual board interaction, guardian presentation and timing,
voice/cut-in ordering, special-effect positions, the startup splash, text
bounds and all campaign levels in both languages. Native Windows execution
and physical audio output remain untested.

**Historical version 10.0 validation:** all 108 automated tests passed (90 existing plus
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

**Current Japanese cast:** [CREDITS.md](CREDITS.md) records the seven VOICEVOX source models, character-specific terms, archived IDs and the unresolved original-engine provenance. The approved recordings are for private evaluation pending redistribution review. The in-game Credits screen shows the model names in both scripts.

Project concept and development: **Daniel Badura**, with AI-assisted programming, art direction, original illustrated assets and generated audio.

- The original fantasy artwork was generated for this project; see `medien/GRAFIKEN.md`.
- The nine prior instrumental tracks are original synthesized compositions; their generation scripts are included in `werkzeuge/`. Four added seasonal tracks were generated from original descriptions with Sound, then loop-edited for the game; see `medien/musik/QUELLE-FESTIVAL.txt`.
- The five earlier bundled synthetic reactions use HTS Voice Mei (MMDAgent Project Team), licensed under CC BY 3.0. See `medien/stimmen/standard/QUELLE.txt` for attribution and modifications. Six Japanese Ultimate calls from 10.5 use individual Sound voice profiles and original attack names; Ren uses the existing Japanese reaction when the optional approved cast is absent; see `medien/stimmen/standard/QUELLE-ULTIMATES.txt`.
- Python and Pygame have their own third-party licenses. Version 10.1 and later do not bundle either runtime; previous Portable archives include their applicable runtime notices.
- No project-wide software license has been assigned here. A public GitHub repository does not automatically grant unrestricted redistribution rights; confirm the intended license before publication.

Historical German release notes are preserved in [CHANGELOG-DE.md](CHANGELOG-DE.md).

**Connect. Awaken. Shine. Build your own Astral Haven.**
