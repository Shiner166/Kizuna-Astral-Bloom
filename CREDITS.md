# Credits and third-party voice notices

KIZUNA: Astral Bloom is an original game. Its characters, including Aoi, Yuki,
Hana, Luna, Ren, Kai and Akio, are fictional KIZUNA characters. The final Japanese
voice performances use synthetic VOICEVOX voice libraries, not recordings by
actors commissioned to play these characters. No affiliation, endorsement or
transfer of ownership of the underlying voice libraries is implied.

## Final Japanese voices

The project owner's supplied audio archive contains 21 final WAV files (one
greeting, battle cry and ultimate per character). These are kept unchanged in
[`medien/stimmen/final/`](medien/stimmen/final/). The archived style IDs map to
these libraries in the official [VOICEVOX voice-model table](https://github.com/VOICEVOX/voicevox_vvm).
The required Japanese credit names are reproduced below; romanized names are
provided for English readers.

| KIZUNA character | VOICEVOX library | Credit | Archived style ID and style |
| --- | --- | --- | --- |
| Aoi | Tōhoku Kiritan | VOICEVOX:東北きりたん | 108 (ノーマル) |
| Yuki | Shikoku Metan | VOICEVOX:四国めたん | 2 (ノーマル), 6 (ツンツン) |
| Hana | Amehare Hau | VOICEVOX:雨晴はう | 10 (ノーマル) |
| Luna | Meimei Himari | VOICEVOX:冥鳴ひまり | 14 (ノーマル) |
| Ren | Aoyama Ryūsei | VOICEVOX:青山龍星 | 81 (熱血) |
| Kai | Shirakami Kotarō | VOICEVOX:白上虎太郎 | 12 (ふつう) |
| Akio | Kurono Takehiro | VOICEVOX:玄野武宏 | 40 (ツンギレ) |

Engine attribution: **VOICEVOX** — <https://voicevox.hiroshiba.jp/>.
See the official [VOICEVOX software terms](https://voicevox.hiroshiba.jp/term/)
and [voice resource notices](https://github.com/VOICEVOX/voicevox_resource/blob/main/engine/README.md).
The supplied voice profiles record the style IDs and the synthesis parameters;
exact local engine version, historical model version and original speaker UUID
are not established by the archive. Style mapping is verified against the
published official table, not a contemporaneous engine log. The game does not
bundle the VOICEVOX engine or its voice-model files.

## Voice-specific conditions

This is a non-exhaustive English summary of the official provider terms
consulted on 2026-12-30. The Japanese source terms take precedence; copies of
this notice are not a substitute for any required permissions.

| Libraries | Official terms and important points |
| --- | --- |
| Tōhoku Kiritan, Shikoku Metan | [Tohoku Zunko project voice terms](https://zunko.jp/con_ongen_kiyaku.html). Commercial and noncommercial use subject to the terms, including credit, restrictions on prohibited uses, and accessible in-app attribution. |
| Amehare Hau | [Amehare Hau usage rules](https://amehau.com/rules/amehare-hau-rule). Individual and corporate commercial/noncommercial usage subject to the rules, VOICEVOX attribution, restrictions including adult audio, and restrictions on creating voice-changing models from the generated speech. |
| Meimei Himari | [Meimei Himari terms](https://www.meimeihimari.com/terms-of-use). Commercial and noncommercial usage subject to attribution and restrictions on uses including harm and ideological activity. |
| Kurono Takehiro, Shirakami Kotarō, Aoyama Ryūsei | [VirVox Project VOICEVOX terms](https://virvoxproject.wixsite.com/official/voicevox%E3%81%AE%E5%88%A9%E7%94%A8%E8%A6%8F%E7%B4%84) and [official FAQ](https://virvoxproject.wixsite.com/official/qa). Usage is subject to attribution and provider restrictions. When distributing generated voice as voice material, impose the attribution requirement on the recipients (§4). Sale of audio intended for other people's public transmission requires VirVox permission (§11). The terms also prohibit use for training new voice/acoustic models (§12). **Aoyama Ryūsei additionally requires prior permission from Nanahapi for uses by companies, sole proprietors or individuals under corporate contract, regardless of monetization** (§5 and special conditions); [Nanahapi contact](https://v.seventhh.com/contact/). |

## Distribution boundary

The VOICEVOX terms allow generated speech for commercial and noncommercial
works **subject to the applicable voice-library conditions**. Permissions to
use audio embedded in a game and permissions to distribute raw, reusable
voice assets are not interchangeable. VOICEVOX requires downstream users of
redistributed speech to be bound by the relevant terms; VirVox adds the
specific material-distribution and sale conditions noted above. None of these
sources establishes a blanket public-domain or open-source license for the
21 final WAVs.

The included final files are the project owner's private development/testing
copy. Do not treat them as generally licensed downloadable voice assets. Before
publishing a source repository, public game archive, reusable voice pack or
commercial build, verify the current provider and relevant historical model
terms, establish the exact provenance where needed, preserve in-game credits,
secure any required permissions (especially for Aoyama Ryūsei), and enforce
any requirements for onward distribution. Until cleared, keep the raw final
voice folder out of publicly downloadable releases and use only separately
cleared fallback audio. Public source-code licensing, if adopted, must exclude
third-party voice assets unless their rights holders expressly permit inclusion.
The final WAV paths are ignored by Git by default; this does not remove any
previously tracked files or protect a manually uploaded source ZIP.

## Legacy audio

The older fallback reactions, samples and test recordings are not part of this
final cast. Their separate origin/license restrictions remain applicable. See
[`medien/stimmen/README.md`](medien/stimmen/README.md),
[`standard/QUELLE.txt`](medien/stimmen/standard/QUELLE.txt),
[`standard/QUELLE-ULTIMATES.txt`](medien/stimmen/standard/QUELLE-ULTIMATES.txt),
[`varianten/QUELLE.txt`](medien/stimmen/varianten/QUELLE.txt) and
[`heygen/QUELLE.md`](medien/stimmen/heygen/QUELLE.md).

## Original Haven environment audio (11.0)

The three background environmental loops in [medien/atmosphaere](medien/atmosphaere/README.md)
were newly generated with OpenAI Sound for KIZUNA, and processed into
periodic Ogg Vorbis sound effects. They are separate from the prior music
and voice libraries. Original source takes are retained privately.

## Original Haven Moments artwork (11.2)

The two new transparent group-pose atlases
`haven_ereignisse_wasser_garten.png` and
`haven_ereignisse_training_laternen.png` were generated with ImageGen
for KIZUNA using the project's own original character references.
They depict four companion activities with two poses each. The new
foreground air traffic reuses the original 11.1 traffic atlas.
No new audio recordings or voice-model assets were added.
See [artwork documentation](medien/GRAFIKEN.md).


## Original Living Companions artwork (11.3)

The three transparent companion activity atlases
`haven_tagesablauf_morgen.png`, `haven_tagesablauf_abend.png` and
`haven_tagesablauf_nacht.png`, and the six-cell building activity atlas
`haven_gebaeude_alltag.png`, were generated with ImageGen specifically for
KIZUNA using the project's own original character and environment references.
They contain 21 companion poses and six building activity illustrations.
No new audio or voice-model assets were added; existing recordings and their
credits remain unchanged. See [artwork documentation](medien/GRAFIKEN.md).
