<p align="center"><img src="docs/logo.png" width="160" alt="Profession Pathfinder logo"></p>

# Profession Pathfinder

A profession leveling helper for WoW Forever.

Open a profession and it tells you what to craft next, how many, what it'll cost, and which recipes you still need to learn and where to get them. It reads the recipe data straight from the game, so it keeps up with hotfixes.

Download it on [CurseForge](https://www.curseforge.com/wow/addons/profession-pathfinder) or from the [releases page](https://github.com/Lillefot92/ProfessionPathfinder/releases).

![Profession Pathfinder next to the Blacksmithing window](docs/screenshot-plan.png)

## What it does

- Plans the cheapest way from your current skill to your cap, or to a skill you pick. It mixes recipes you know, trainer recipes, and recipes you can buy from a vendor or the Auction House.
- Tells you where to learn each recipe: the nearest trainer for your faction, or the vendor that sells it. Click a name to put a pin on your map (TomTom works too).
- When you hit your cap it shows who teaches the next rank, including the Expert books and Artisan quests for First Aid, Cooking and Fishing.
- Shopping list with Auctionator prices, which you can send to Auctionator as a shopping list. Materials you already have are left out, and things like smelting your own bars are planned when that's cheaper.
- Gather & craft mode: level a profession with only what you gather yourself (plus cloth and vendor items), no Auction House. It tells you what to gather, where, and which gathering skill to raise first. `/ppf gather` turns it on.
- Shows what you'd get back for what you craft (vendor or Auction House), and can pick recipes by the cost after selling if you turn that on in the options.
- A craft button that crafts the next step for you.
- Reads every trainer window you open, and learns from your own crafts, so the estimates get better as you play.
- Counts the Working Overtime Legacy perk and shows when you're close to a Legacy point.
- With no profession window open, `/ppf` shows where to mine, pick herbs, skin and fish for your skill.
- Fishing helper: one key to cast and loot, lure reminder, zone advice, catch log, and the fish your Cooking plan still needs.
- Once a profession reaches 300 (or with the Missing button), lists the recipes you don't know yet and how to get each one: trainer, vendor, reputation, quest or drop.
- Mining shows which smelts give skill now and when to learn the next one.
- Recipe tooltips for all your characters: hover a plan, pattern, recipe, formula or schematic anywhere (Auction House, vendor, bags, bank) and see which of your characters can learn it now, at which skill, already knows it, or needs a specialization, and whether it still gives skill-ups.
- Characters view (`/ppf chars`): every character's professions, next step, how many recipes each is missing (click to see the list), and recipe items your characters hold for each other.
- Works in any game language.

<p>
<img src="docs/screenshot-tooltip.png" alt="A plan step's tooltip: what to gather or buy, and where to buy the recipe">
<img src="docs/screenshot-options.png" width="420" alt="The options">
</p>

<p>
<img src="docs/screenshot-recipe-tooltip.png" alt="A recipe's tooltip with a line per character: can learn it at 195">
<img src="docs/screenshot-characters.png" width="420" alt="The Characters view: professions, recipes waiting, missing counts">
</p>

<p>
<img src="docs/screenshot-missing.png" width="380" alt="Recipes you're missing at 300 Cooking, easiest first">
<img src="docs/screenshot-character-missing.png" width="240" alt="Another character's missing recipes">
</p>

## Commands

| Command | What it does |
|---|---|
| `/ppf` | Show or hide the window. With no profession open, it shows where to gather. |
| `/ppf options` | Settings. |
| `/ppf target <skill>` | Plan up to a skill instead of your cap (`0` = cap). |
| `/ppf bags` | Leave materials you own off the shopping list (on/off). |
| `/ppf chars` | All your characters' professions. Click a profession to see the recipes that character is missing. |
| `/ppf report` | What your trainers taught and recipes the addon wasn't sure about, to paste in a CurseForge comment. |
| `/ppf fish` | One-key fishing on/off. `/ppf fish log` shows fishing by zone, `/ppf fish reset` starts a new session. |
| `/ppf scan` | Recipe data check, with a profession window open. Handy for bug reports. |
| `/ppf trainer` | Trainer data check, with a trainer window open. |
| `/ppf export` | For development: saves the game's recipe names, used to rebuild `Sources.lua`. |

`/pathfinder` works too.

## Good to know

- Works for both Horde and Alliance. Horde has had the most time in game so far, so if anything looks off on the Alliance side, let me know.
- Recipes that only drop or come from quests aren't part of the plan, since you can't count on getting them. They still show up in the tooltips.
- Recipes no item teaches are treated as trainer recipes and marked "(learn?)" until you've opened a trainer that lists them. Trainers only show recipes up to your current rank, so visit the trainer at each rank.
- Specializations (Armorsmith, Weaponsmith, Gnomish/Goblin Engineering, Dragonscale/Elemental/Tribal Leatherworking) are supported: recipes only a specialist can learn are planned only for that specialist.
- Some trainers in the new Forever zones (Zephras Isle, Riverglades) may be missing for now.
- Skill-ups are random, so the craft counts are estimates.

## Where the data comes from

| What | Source |
|---|---|
| Recipes, materials, grey levels | The game, read from your profession window |
| Where a recipe turns yellow | Blizzard's `SkillLineAbility` table, in `Data.lua` |
| Trainer skill and price | Trainer windows: `TrainerData.lua`, plus every trainer you open |
| Prices | Auctionator, if you have it |
| Trainers, rank books and quests, recipe vendors and drops, NPC locations | [QuestieDB](https://github.com/Questie/QuestieDB)'s WoW Forever data with its corrections (GPL-3.0), in `Sources.lua` |
| Which trainers teach a recipe, quests that teach a recipe directly | The original game's trainer and quest tables from [cmangos classic-db](https://github.com/cmangos/classic-db), in `tools/data/` |
| Recipe sources QuestieDB doesn't have | wow.gg's WoW Forever profession lists |
| Gathering zone tips | Community leveling guides such as wow-professions.com |

## Bugs and ideas

Open an issue here or leave a comment on CurseForge. You can help make the data better: type `/ppf report` after visiting your trainers and paste what it shows in a comment (recipe numbers and skill levels only). If something's wrong with a plan, a screenshot and the text from `/ppf scan` help a lot: open the profession window, type the command, and press Ctrl+C in the window that pops up.

## For developers

Tests run with Python and [lupa](https://pypi.org/project/lupa/) against a mocked game API:

```
pip install lupa
python tests/run_tests.py
```

- `tools/make_data.py` builds `Data.lua` from a wago.tools SkillLineAbility CSV.
- `tools/make_trainer.py` merges trainer data from SavedVariables files into `TrainerData.lua`. `--reports tools/data/player_reports.txt` adds players' `/ppf report` texts.
- `tools/make_sources.py` builds `Sources.lua` from a [QuestieDB](https://github.com/Questie/QuestieDB) checkout (with its WoW Forever corrections, `tools/questie_forever.py`) and a SavedVariables file with `/ppf export` in it.
- `tools/make_classic_data.py` lists which trainers teach each recipe and which quests teach one directly, from a cmangos classic-db dump.

Pushing a `v*` tag builds a release with the BigWigs packager.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE). `Sources.lua` is built from QuestieDB (GPL-3.0), thanks to the Questie team.

Made by Lillefot.
