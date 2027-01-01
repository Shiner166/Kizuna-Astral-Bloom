# Living Astral World — Version 11.0

The approved 2.5D cinematics are the only selectable cinematic
presentation. Full, Quick and Instant remain; reduced motion avoids
the long film. Legacy Classic saves migrate to the current renderer,
without changing gameplay timing, target rules or rewards. The Lab
no longer presents the historical comparison mode. The 21 supplied
final WAVs remain unchanged; see the audio documentation for the
Luna and Ren mix adjustment. Earlier documentation below describes
historical versions, not currently available controls.

---

# Astral Harmony (Version 10.8)

The approved 21 Japanese WAV files are retained byte-for-byte. Full mode
computes call onset from its real duration with the call ending around
3.45 seconds; Quick starts at 0.15 seconds and the call can continue into
the impact. A dedicated voice channel keeps cinematic timing independent
of normal combo FIFO. Older callers remain optional fallbacks. See
[voice credits and conditions](../../CREDITS.md).

## Phoenix Flight

Akio's firebird enters the scene in motion and beats its wings using four
matching transparent original poses. Its approach is integrated into the
existing depth-rendered stage. The previous visual texture remains as a
fallback; the rest of the film, timings, attack rules and other
companions remain unchanged. The effect belongs to the existing shared
2.5D mode; Quick follows the shortened timeline.

# Astral Ascendants — Cinematic Ultimate 4.0 (Version 10.7)

All companions now share the same 3.60-second cinematic timeline and
0.92-second Quick version in Depth mode. This is a deterministic real-time
Pygame renderer, not a prerecorded video, and it does not change hit rules.

- **Yuki:** crystalline palace, ice prisms, frost traces and an erupting icy
  wave.
- **Hana:** flower sanctuary, growing blossom and petal surge.
- **Luna:** moon observatory, eclipse, orbital spheres and diagonal rift.
- **Ren:** thunder sanctuary, branched lightning and crossed blade traces.
- **Kai:** ancient forest, roots and growing foliage, expanding green surge.
- **Akio:** volcanic sanctuary, spreading fiery wings and phoenix release.
- **Aoi:** approved 4.0 scene is unchanged.

The six new scenes use two individual illustrated key poses, a unique
background and a transparent spell illustration per hero, projected world
geometry and perspective camera trajectories. The character deformation uses
the existing weighted texture technology with individual body anchors. Faces
stay stable, hair and clothes move; the transition between illustration poses
is an anime cut (not full 3D skeleton interpolation). Depth-sorted animated
magic surrounds the hero rather than concealing the actual match-3 hit.

A small separate SIL OFL-licensed Noto Serif CJK JP Bold subset provides
the Japanese signature glyphs. The approved Aoi subset is unchanged.

The original profile key `aoi_kino_stil` is reused for backwards compatibility.
It now selects the **Ultimate cinematic style** for all heroes. In Classic,
Aoi keeps her full 2D film; other heroes use the old 0.68-second cut-in.
In Depth, all seven have Full and Quick. A player's local choice in
Ultimate Lab applies to all heroes in that session and never changes the
saved profile. Skip (Space/Enter or button), pause in campaign, immediate
mode, reduced motion, and the isolated onboarding exercise are supported.

Historically in version 10.7 the first attack cry was scheduled at 1.60 s (Quick 0.25 s); if skipped
before that point, the existing hit requests it exactly once. A dedicated
film channel stops before the separate hit channel. Twelve new Ogg clips
(Full/Quick for six heroes) are optional; missing or invalid media never
block an attack. Version 10.7 added no new voices or music; 10.8 replaces the active character cast with the final archive. Linux headless QA and
renderer measurements are documented separately; native Windows FPS
and physical audio output remain untested.

| Hero | In-game stage shot |
| --- | --- |
| Yuki | ![Crystal Waltz](../screenshots/ascendants-yuki.jpg) |
| Hana | ![Blossom Sanctuary](../screenshots/ascendants-hana.jpg) |
| Luna | ![Lunar Eclipse](../screenshots/ascendants-luna.jpg) |
| Ren | ![Duskblade](../screenshots/ascendants-ren.jpg) |
| Kai | ![Emerald Grove](../screenshots/ascendants-kai.jpg) |
| Akio | ![Phoenix Ascension](../screenshots/ascendants-akio.jpg) |

---

## Historical version 10.6.2 — Aoi: Depth Trial

Two independent rendering styles share the same 3.6-second timeline
and real gameplay event. Classic is the unchanged 3.0 composition;
Depth Trial is the enhanced experimental 2.5D renderer.

- **Lab:** use the 2D/2.5D buttons or V to compare on the identical
  deterministic board. The local selection neither grants rewards nor
  writes to the player save.
- **Battle:** choose the Aoi cinematic style in Settings. Existing profiles
  automatically receive a new optional preference with 2.5D as the default.
- Perspective-projected scene elements at different depths give
  independent parallax and scaling during virtual camera translation and
  rotation; the character and magic are rendered against the original
  illustrated artwork, not as full 3D models.
- The camera orbits and changes distance and pitch. The remote palace,
  floating island and nearby decorated pillars move at different speeds;
  depth-sorted lotus petals, helix segments and drops retain their spatial
  relationship to the character. The crown, hand lights, water reflection
  and final expanding wave follow the stage action.
- A 42 × 56 weighted 2D mesh gives independent motion to hair, fabric,
  shoulders and arms, with the three original anime keyposes and stable
  facial features. Effect anchors use the same deformation. This is not
  skeletal rigging or continuous full 3D pose interpolation.
- The original eye shot, attack rules, voice and sound remain exactly the
  same. Real elapsed cinematic time, separate from the capped simulation
  timestep, keeps the film duration synchronized even on slow renderers.
  Pause and skip retain their established behavior.
- NumPy is installed from requirements.txt. Missing media or limited setup
  has a safe renderer fallback. No GPU backend or new game engine required.
  The depth scene is more CPU-intensive than Classic; it is not guaranteed
  to run at 60 FPS in the actual game. The two styles can be selected independently
  of Full/Quick/Instant and reduced motion.

![2.5D crown](../screenshots/aoi-v4-crown.jpg)

![2.5D release](../screenshots/aoi-v4-release.jpg)

![Laboratory comparison controls](../screenshots/aoi-v4-lab.jpg)

## Retained timeline and Classic 2D reference


Aoi's upgraded 3.6-second presentation is the reference for the six other companions. It is an original real-time Pygame scene, not a pre-rendered video. The art shows her canonical outfit; unlocking cosmetics does not change the cutscene or any rules.

## Timing and controls

| Time | Direction |
| --- | --- |
| 0.00–0.43 s | The pre-hit board darkens. Two depths of petals and gold particles drift across the scene. |
| 0.43–1.15 s | The camera cuts tightly to Aoi's illuminated eyes. |
| 1.15–1.75 s | The camera opens onto a separate stage; Aoi rises while individual lotus petals unfold and ring layers expand. |
| 1.75–2.42 s | Aoi opens her arms and summons a water crown. Water spirals, gold-pink light, parallax and a localized title build the anticipation. |
| 2.42–2.88 s | The pose changes into a forward thrust; the crown releases its energy towards the camera. |
| 2.88–3.60 s | A sweeping tide reveals the unchanged pre-hit board. |
| After 3.60 s | The existing attack, sound, score and match-3 board animation begin. |

- **Full Cinematic** (default): 3.60 s for Aoi.
- **Quick Cinematic:** 0.92 s for Aoi; the eye shot is omitted, the stage and wave are compressed, and the signature and Japanese call remain.
- **Instant Ultimate:** bypasses the film for all companions, but not the normal hit animation or sound.
- Press **Space/Enter** or click **Skip** during Aoi's new film to start the pending hit. The attack and voice are not repeated.
- Reduced motion always bypasses the film and the animated board sequence, as before. Escape pauses the campaign film without advancing its timeline.
- At this historical point the six other companions retained their 0.68-second cut-ins; since 10.7 these are the Classic option.
- All settings are per local profile, and the same cinematic can be replayed free in the Astral Academy's Ultimate Lab.

The name `Tidal Crown` / `Gezeitenkrone` and the Japanese `潮の王冠` are retained; `Celestial Blossom Awakening` is the cinematic subtitle. Its two-row effect, charge cost and activation limits are unchanged. The screen renderer reads a single elapsed-time value; its stage, illustrated poses, lotus petals, crown, water, lighting and particle layers are independent of game logic. The dedicated non-musical cinematic SFX starts and stops with the film, pauses with the game and never replaces or duplicates the actual board-hit sound. Aoi’s approved Japanese call remains separately scheduled at 1.60 s (0.25 s in Quick mode). Artwork and a tiny OFL Japanese font subset are bundled for offline use.

![Aoi’s eye close-up](../screenshots/aoi-v3-eyes.jpg)

![Unfolding lotus stage](../screenshots/aoi-v3-rise.jpg)

![The summoned water crown](../screenshots/aoi-v3-crown.jpg)

![Aoi's forward attack](../screenshots/aoi-v3-release.jpg)

![Tidal wave crossing the board](../screenshots/aoi-v3-wave.jpg)

![Actual hits after the cinematic](../screenshots/aoi-v3-impact.jpg)


### 11.0 – Rens Sprachmischung

Kanalverstärkung 1,62 (früher 1,35) mit gleicher .92-Grenze. Nur während Rens tatsächlicher Stimme wird konkurrierender Kinoton (.28) und Trefferklang (.34) gedämpft. Zeitplanung und Original-WAV bleiben unverändert.
