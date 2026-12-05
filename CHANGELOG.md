# Changelog

## 1.5.2

The right trainer for every rank, and fixes from a full code review.

- Fixed: the trainer for a new rank. A crafting trainer's title is one rank above what they teach: an "Artisan Blacksmith" like Saru Steelfury teaches Expert (to 225), and only the "Master" trainers teach Artisan. The addon now sends you to the right one in every crafting profession, checked against WoW Forever's trainer lists: Artisan Blacksmithing at Brikk Keencraft in Booty Bay, Artisan Enchanting at Annora inside Uldaman, Artisan Leatherworking at Hahrana Ironhide (Feralas) or Drakk Stonehand (The Hinterlands), and so on. New WoW Forever trainers (in Dalaran, Tirisfal Glades, Felwood, Mount Hyjal and Zephras Isle) are added.
- Fixed: "Reset all settings" (and Defaults in the game's Options window) erased everything the addon had saved: your characters, the recipes they know, recipe items, trainer data and the craft and fishing logs. It now resets only the options.
- Fixed: the plan could have you make a material with a trainer recipe before you can learn it (Grinding Stones at 190 for a recipe learned at 195). A step that uses a recipe you still have to learn now always says "(learn)", and the craft button says to learn it first.
- Fixed: the Characters view showed at most 25 lines; with many characters it now scrolls with the mouse wheel.
- Fixed: a quick visit to the bank now counts its recipe items too.
- Fixed: class trainers' windows are left alone (the addon only reads profession trainers), and their filters stay as you set them.
- A rare error while listing another character's missing recipes can no longer leave that character's faction in use.
- Releases are only published when every test passes.

## 1.5.1

Better recipe choices in every profession.

- Fixed: the plan could start with a low-chance recipe for a single point (for example "Craft 2x Mageweave Bandage" while Heavy Mageweave Bandage was already orange) and switch right after. Recipes are now chosen the same way at every point; your own results only set how many crafts a step takes.
- Fixed: the craft log could count a skill-up twice when you crafted several in a row, so yellow and green recipes looked better than they are. Crafts at your skill cap no longer count as failed skill-ups. Old craft logs are cleared once (the recipe colors the addon has seen are kept).

## 1.5.0

Your whole account: recipe tooltips, every character's missing recipes, and a way to help with the data.

- New: recipe tooltips for all your characters. Hover a plan, pattern, recipe, formula or schematic anywhere (Auction House, vendor, loot, bags, bank) and the tooltip has a line per character with that profession:
  - can learn it now (with how long it still gives skill-ups), or at which skill
  - already knows it
  - needs a specialization (Armorsmith, Goblin Engineering, ...)
  - "None of your characters has Enchanting" when nobody can use it
  - A character's recipes are remembered when you open that profession on it. Until then the line says so. Turn the tooltips off in the options
- Characters view (`/ppf chars`):
  - Each profession shows how many recipes that character knows and how many it's missing. Click it to see that character's missing recipes list, from any character
  - Recipe items your characters hold for each other: "2 recipes waiting", and the tooltip says who has which, in their bags or bank (banks are read when you open them)
- The missing recipes list also finds recipes your other characters hold, without Syndicator. A recipe you have that needs more skill goes under "You have it, at a higher skill" (with the skill it needs), not "Ready to learn now"
- Fixed: about 420 recipes that come from a recipe item (a drop, quest reward or vendor) were shown as taught by a trainer, because wow.gg's lists have no item for them. Example: Twice-Spiced Raptor Slice said "a trainer teaches it from about skill 115" in Orgrimmar; it's a drop from Young Stranglethorn Raptors and a reward from the quest Changing Tastes. The addon now reads QuestieDB's full WoW Forever data (Forever's new items, quests and NPCs, and what players have seen drop and be sold), so about twice as many recipes have a real source. A recipe the game has an item for is never called a trainer recipe unless a trainer was seen teaching it. Vendors that are new in this data are shown, but only planned once they're checked to help leveling
- Fixed: recipes that no trainer teaches were listed as "ready to learn" at a trainer, for example Ironforge Chain, Ironforge Gauntlets and Rough Bronze Bracers. wow.gg lists them as trainer recipes, but no trainer, plans or quest teaches them, and the original game's trainers didn't either. The addon now checks every trainer recipe against the original game's trainer lists and the trainer windows players have opened. Recipes nothing is known to teach are listed at the bottom as "maybe not in WoW Forever yet"
- Trainer recipes now point to a trainer that actually teaches them, not just any trainer of the right rank. For example, Heavy Mithril Breastplate goes to Saru Steelfury (Orgrimmar), Bengus Deepforge (Ironforge) or Brikk Keencraft (Booty Bay)
- Recipes a quest teaches directly, without plans, now show the quest: Ornate Mithril Breastplate (The Mithril Kid), Ornate Mithril Boots and Helm, Orcish War Leggings (The Old Ways)
- Fixed: after you'd opened a specialist trainer (Goblin or Gnomish Engineering, say), the profession's other trainer recipes could be listed as "source not known"
- Fixed: a recipe you know could still be planned or listed as missing when the game has a second copy of it from another game version (Golden Scale Leggings: "Next to learn" after you'd trained it)
- Trainer windows: the addon turned on all of the trainer's filters to read what it teaches, so recipes you already know were always listed and unticking them didn't stick. It now puts your filters back after reading, and hides recipes you already know (an option, on by default)
- The Characters view and the missing recipes list no longer have empty rows in the middle
- New: `/ppf report`. After visiting your trainers, it shows a short text with what they taught that the addon doesn't know yet, and recipes your characters know that the addon thought weren't in WoW Forever. Paste it in a comment on CurseForge and it goes into the next update. It holds only recipe numbers, skill levels, trainer prices and your faction

## 1.4.0

Recipes you're missing, and when to smelt.

- New: the recipes you're missing. Once a profession reaches 300, its window shows every recipe your character doesn't know yet, and how to get each one, easiest first:
  - Ready to learn now (a trainer, a recipe in your bags or on another character)
  - Vendors (with zone and price), Merchant's Favor, and plans that need reputation (with the standing needed)
  - Quest rewards (the quest, where it starts and its level), drops (which creatures, and how likely), holiday vendors, and recipes taught by an NPC out in the world
  - "You know 40 of 116" at the top. Hover a recipe for every way to get it, left-click to open it, right-click to pin where to get it. Scroll with the mouse wheel
  - Below 300 the "Missing" button at the bottom of the window shows the same list (and "Plan" takes you back)
  - Quest chains: when the quest that gives a recipe is the end of a chain, the tooltip says how many quests the chain has and where it starts for your faction (and the map pin goes there). It also shows the profession skill the quest needs, and quests that start from an item (Sulfuron Hammer's Thorium Brotherhood Contract)
  - Holiday recipes are grouped together with the holiday they come from: Lunar Festival fireworks, Festival Dress and Suit, Winter Veil recipes, the Darkmoon Faire's Steam Tonk Controller
  - Left out: recipes only the other faction can get, other specializations' recipes, and recipes that aren't in WoW Forever (Season of Discovery versions and copies of the same recipe). Where the addon's own data has no source for a recipe, it uses wow.gg's WoW Forever lists (vendors, drops and quests). These are only shown in this list, never planned
  - The Ironvine plans have a vendor in the addon's data but aren't on wow.gg's WoW Forever lists, so they're shown at the bottom as "maybe not in WoW Forever yet"
- Gather & craft mode: the Auctionator list button is greyed out when the plan buys nothing at the Auction House, and its tooltip says why (everything is gathered or bought from a vendor) and how to turn the mode off (`/ppf gather` or the options). Before, it said "nothing to buy at the auction house" without explaining
- Mining: with no profession window open, `/ppf` now shows smelting under Mining: which smelts you know that give skill right now (by color), a smelt a trainer can teach you now (with a map pin), or the next one and the skill it needs
- A chat reminder, once each, when you can learn a new smelt
- Smelts now use the skill a trainer actually teaches them at (from wow.gg's WoW Forever lists): Smelt Tin and Bronze at 65, Silver at 75, Iron at 125, Gold at 155. Before, Smelt Tin said 50 (before the trainer has it), and Silver, Iron and Gold came too late, so easy skill-ups were missed. They're confirmed trainer recipes, so they read "(learn)" instead of "(learn?)"
- Smelt Dark Iron is no longer planned: it needs the Black Forge in Blackrock Depths

## 1.3.1

Fewer wrong trips to the trainer.

- When the addon doesn't know where a recipe comes from, it guesses "probably taught by a trainer". Every guess has been checked against wow.gg's WoW Forever recipe lists. 436 are confirmed and now read "a trainer teaches it" without the "probably"
- Recipes that really come from a drop, a quest or a vendor are no longer sent to the trainer. Examples: Troll's Blood Elixir (a rare drop in Arathi Highlands), Mithril Plate Bracers and Shoulders, the Timbermaw patterns, Major Healing Potion and Festival Suit
- Recipe items whose names differ from the recipe are now linked, so their vendors show up and can be planned. Examples: "Recipe: Mithril Head Trout" for Mithril Headed Trout, "Recipe: Elixir of Ogre's Strength" and "Recipe: Elixir of Superior Defense" for Elixir of Greater Defense
- Gordok Ogre Suit and Goldthorn Tea are taught by NPCs out in the world (in Dire Maul and Razorfen Downs), so they're no longer planned as trainer recipes

## 1.3.0

Finishing your profession, and one set of saved data per character.

- Blacksmithing now reaches 300. WoW Forever's own end-game plans are in: Bold Dirk from Pexmit (Dae'gun, Mount Hyjal) and the Goregasher and Clutchlord's plans from Vargus (Cenarion Hold, Silithus). Before, plans stopped around 286
- Plans that need reputation (Vargus, the Argent Dawn and Thorium Brotherhood quartermasters) are planned once you have the reputation. Until then the tooltip says what's needed and where you stand, like "at Friendly with Cenarion Circle (you're Neutral)"
- When a plan does stop early, the window names the best ways past that point: reputation plans, quests and common drops, instead of only "visit your trainer"
- Plans on your other characters count too, if you use Syndicator: "Mega has Plans: Thorium Boots (bank): mail it to this character"
- New plans that help you level, and only those. Every new Forever plan with a known seller was run through a 1–300 simulation, and the ones that make the climb cheaper are in:
  - Blacksmithing: the Sabatons, Waistguard and Wristguard(s) of the Officer's, Sentinel's, Warder's, Prefect's and Justicar's sets, and the Arcanite Blacksmith Hammer, from the trade camps for Merchant's Favor (Gor'mak west of the Crossroads, Stondry Darkhammer at Three Corners, Redridge)
  - Leatherworking: Forceful Thick Armor Kit from the trade camps (Pawani, Daniel Stitchsong), and Mystic and Forceful Heavy Armor Kit from Mahu (Thunder Bluff) and Saenorion (Darnassus)
  - Tailoring: Runecloth Cuffs from Pexmit (Mount Hyjal), and the Venomspew and Swarmtender's Cord plus Venomspew Footpads from Mishta (Cenarion Hold, Silithus, Cenarion Circle Honored)
  - Trade camp plans are planned when you have the Favor and the reputation they need. Until then the tooltip says what they cost, what you have and how to earn Favor (Waylaid Crates to Dokimi or Marcy Baker, reputation with Craftsman's Writs). The window shows the Favor a plan spends next to the gold, in red if you don't have that much. Turn off "Use plans bought with Merchant's Favor" in the options to keep your Favor for other things
- The plan header now says roughly how long the crafting takes, like "Plan: 142 crafts, about 12 min", from each recipe's cast time
- Magnus Frostwake's plans explain that you need the Spectral Essence from the Scholomance quest chain to see him
- Right after a profession window opens, the game can give an empty profession (no name, 0/0), which left the window without a plan. The addon now works out the profession from the window's recipes and takes your skill from your character's profession list
- Each character now keeps one set of saved data. On Forever the game sometimes gives the server's name as your realm, sometimes the second part of your character's name ("Kossan" in Krigar-Kossan) and sometimes nothing, so a character could end up saved twice (and an alt could show up twice in gather & craft mode). The character is now always known by that second part, which never changes, and what was saved under the server's name moves there when you log in on that character.

## 1.2.2

- Recipes with a cooldown are no longer planned: the transmutes (Iron to Gold, Mithril to Truesilver, Arcanite, the elemental ones), Mooncloth and Refined Scale of Onyxia. You can only make them once in a while, so they can't be part of a leveling route, and they aren't used to make materials either. Thanks for the report on CurseForge!

## 1.2.1

Specializations, and characters on realms whose name the game doesn't always give.

- Recipes only a specialist can learn (Armorsmith, Weaponsmith and the Master Axe-, Hammer- and Swordsmiths, Gnomish and Goblin Engineers, Dragonscale, Elemental and Tribal Leatherworkers) are only planned for that specialist, and you're sent to the specialization trainer to learn them. Before, plans could include Truesilver Gauntlets or Truesilver Champion for any blacksmith
- When you can pick a specialization, the window says so and who to talk to
- `/ppf scan` shows the specializations it sees on your character
- The game sometimes gives an empty realm name on Forever. Things saved then (like "Krigar-") now move to your full character name once the realm is known, instead of being kept twice

## 1.2.0

Gather & craft mode, and net cost.

- New gather & craft mode (`/ppf gather` or the options): levels a profession with only what you gather yourself, cloth from humanoids and vendor items, no Auction House. Picks the recipes that need the least gathering, lists what to gather and where, shows what each step needs, and tells you when a gathering skill has to go up first (like Mining 65 for Tin)
- Your other characters' gathering counts too: if your alt can mine it, it's in
- Cloth (Linen to Runecloth) is listed with the humanoid levels that drop it and where to farm them
- Materials you can gather right now come first; ones that need a higher gathering skill are left for later
- Gathering, cloth and fishing zones now fit your character's level: only zones you can handle are suggested, or the easiest one with its level (like "Badlands (level 35+)")
- Shows what you'd get back for what you craft (selling to a vendor, or vendor or Auction House, whichever pays more, with Auctionator prices after the 5% cut), and what the plan costs after that
- New option "Pick recipes by cost after selling": cheaper in the end, but it can need much more gold up front, so it's off by default
- Things the plan uses later, like bars for your next recipe, aren't counted as sold
- Long notes no longer cover the bottom of the shopping list

## 1.1.0

Alliance support.

- Checked every profession and rank for the Alliance: trainers, the Expert books and Artisan quests for First Aid, Cooking and Fishing, recipe vendors and gathering zones all point to Alliance (or neutral) places
- Plans reach the same skill for Alliance as for Horde in every profession
- Fixed the backup text for Artisan Cooking: the quest Clamlette Surprise comes from Dirge Quikcleave in Gadgetzan for both factions
- Added Redridge Mountains as a closer Alliance zone for Tin and Silver

## 1.0.0

First release.

- Plans the cheapest way to level any crafting profession from 1 to 300, using the game's own recipe data
- Shows which recipes to learn and where: the nearest trainer for your faction, or the vendor selling the recipe. Click to pin it on your map
- Shows who teaches your next rank, including the Expert books and Artisan quests for First Aid, Cooking and Fishing
- Shopping list with Auctionator prices, a craft button, gathering zones and a fishing helper
- Learns from the trainer windows you open and from your own crafts
- Works in any game language

Only tested on Horde so far. Alliance testing is coming.
