# A2 Auras · Game data

The A2Tools-DPS-Meter project credits Seralth (Daevalog) for contributions
to its parser and effect tables. The Global opcode profile was prepared using
local observations and [protocol research](https://github.com/lunixxx37/aion2-protocol-research/tree/fe2122f0e54e1de854c11e91e3c7bf51916a4f52).
The consumable definitions and local patch files are maintained by A2 Auras.
The GPLv3 text is provided in [licenses/GPL-3.0.txt](licenses/GPL-3.0.txt).
This source snapshot contains game data and a standalone data builder only.

## Data files

From 0.1.3, the Windows installer includes A2-Auras-data.pack beside the
executable. It contains the tables, editor selections, consumable definitions
and Global opcode profile. Source paths below refer to the uncompressed inputs.

The eight tables below come from [A2Tools-DPS-Meter at 41527a8](https://github.com/taengu/A2Tools-DPS-Meter/tree/41527a8d1342b243dccdc03add1d22da7c0db3b5/src/data),
including the [Global December 16, 2026 update](https://aion2.plaync.com/en-us/board/update/view?articleId=6b224500b91033e0fd9468f2)
for all nine classes. The reference code stays pinned separately.
The license column identifies the source project's license. It does not establish
permission from NCSOFT to redistribute game text, images or other game content.

- The only direct correction in the eight source tables is Russian effect 193200002. Its source name
  is `???`. We kept «Парализующий удар» from 19320000, matching 193200001 and
  193200003. All four have the same English name.
- The separate `data/local/corrections.json` updates Russian skill and effect names by ID.
  The December 21 review used the [Aion2DB Global catalog](https://aion2db.online/database/skills?region=GLOBAL&lang=ru),
  [DBAion2](https://dbaion2.ru/skills/), [Aion2Quest](https://aion2quest.pro/ru/skills) and
  [Gaming.Tools Global](https://aion2.gaming.tools/ru/skills). The local supplement uses
  [Единство](https://aion2.gaming.tools/ru/skills/14080000) for the Ranger's Inspiration.
- The Brawler display name comes from [A2Tools at 1019835](https://github.com/taengu/A2Tools-DPS-Meter/tree/1019835130c029ec64ad28eba693ab8f27918ca7/src/data/i18n/ui), key `FIGHTER`.
- The optional local `data/a2tools/search_aliases.json` (GPL-3.0) preserves former
  names from the [previous tables](https://github.com/taengu/A2Tools-DPS-Meter/tree/cb61f7b50b6454ffd9a5a0dd7165dda00190e5d5/src/data)
  and adds selected source skill names, spelling variants and the terms “Heat”
  and «Жар» for “Overheated”. It changes search results only.
- The editor's `app/src/lib/picker.json` and `effectGroups.json` contain selections
  of these IDs based on the pack, local recordings and checks against Aion-DPS-Meter
  [effect types](https://github.com/SkeeveAN/Aion-DPS-Meter/blob/8241321bef7eda8d5bae4746d2330b5388f19c24/Client/assets/aion2/skills/effect_types.json)
  and [skill types](https://github.com/SkeeveAN/Aion-DPS-Meter/blob/8241321bef7eda8d5bae4746d2330b5388f19c24/Client/assets/aion2/skills/skill_types.json).
  The December 23 review added 16 selectable effect IDs using local combat events
  and [Gaming.Tools Global](https://aion2.gaming.tools/skills) skill descriptions.
  A second review on that day added 98 effect IDs using local combat events and skill
  descriptions from [MetaBot](https://metabot.gg/en/aion-2/skills). Variant lists were
  compared with the Korean tables of
  [Waffle Meter](https://github.com/Waffle-ens/waffle_meter/tree/57ce65c862844eadb2a369a5690f4f519c6937a5/dotnet/Assets/json).
  No text from either source is included.
  The source tables keep all names and metadata for saved documents and diagnostics.
- The estimated cooldown of Superior Life Potion in `data/consumables.json` is from
  [Gaming.Tools Global](https://aion2.gaming.tools/items/510126002).
  Local use events identified the corresponding skill ID 2011102.
- `data/a2tools/observations.json` contains effect-to-skill links and two earlier duration
  hints. `durations.json` contains only aggregate timing counts for class effects after
  the December 16 patch.
- The December 22 catalog review uses aggregated local observations. The supplemental
  Airborne label for effect 113000381 reuses the game's existing localized status name.
  Cross-checks include [Aerial Snare](https://aion2.gaming.tools/skills/11300000),
  [Murderous Burst](https://aion2.gaming.tools/skills/11800000) and
  [Flame Blessing level durations](https://aion2.gg/database/skills/flame-blessing-16370000).
- `data/a2tools/supplement.json` adds 87 skill variants and seven effect IDs from
  [Aion-DPS-Meter at 8241321](https://github.com/SkeeveAN/Aion-DPS-Meter/tree/8241321bef7eda8d5bae4746d2330b5388f19c24/Client/assets/aion2/skills)
  (`skill_names.json` and `abnormal_names_en.json`).
  The [upstream disclaimer](https://github.com/SkeeveAN/Aion-DPS-Meter/blob/8241321bef7eda8d5bae4746d2330b5388f19c24/README.md#disclaimer-and-license)
  limits its MIT license to source code. Game content is excluded.
  Local Russian labels use the A2Tools translations where available. English placeholders
  have local translations for display. Existing icon keys are reused without bundling images.
  The labels of three availability signals that have no game name (123000001, 173500071
  and 180800381) were written for this project. The English label of a fourth signal,
  183300071, was reworded to match them.

| File | Source | License |
|---|---|---|
| `data/a2tools/abnormals.json` | `src/data/abnormals.json` with [stack corrections from the December 16 client](https://github.com/taengu/A2Tools-DPS-Meter/commit/41527a8d1342b243dccdc03add1d22da7c0db3b5). The upstream source field still names Steam build 25767555. | GPL-3.0 |
| `data/a2tools/skill_icons.json` | `src/data/skill_icons.json`. The icon's file name of each class skill, by the first four digits of its eight-digit id. | GPL-3.0 |
| `data/a2tools/i18n/abnormals/ru.json` | `src/data/i18n/abnormals/ru.json`. Effect names in Russian, by effect id. | GPL-3.0 |
| `data/a2tools/i18n/abnormals/en.json` | `src/data/i18n/abnormals/en.json`. Effect names in English, by effect id. | GPL-3.0 |
| `data/a2tools/i18n/skills/ru.json` | `src/data/i18n/skills/ru.json`. Skill names in Russian, by skill id. | GPL-3.0 |
| `data/a2tools/i18n/skills/en.json` | `src/data/i18n/skills/en.json`. Skill names in English, by skill id. | GPL-3.0 |
| `data/a2tools/i18n/npcs/ru.json` | `src/data/i18n/npcs/ru.json`. NPC names in Russian, boss and training target flags, categories and tiers. | GPL-3.0 |
| `data/a2tools/i18n/npcs/en.json` | `src/data/i18n/npcs/en.json`. NPC names in English and the corresponding metadata. | GPL-3.0 |

## Aion-DPS-Meter

MIT License

Copyright (c) 2026 SkeeveTV

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
