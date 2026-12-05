"""Your characters' recipes: recipe item tooltips (a line per character),
recipe items held in bags and banks, recipes waiting for a character, and
another character's missing recipes in the Characters view."""
import os
from lupa import LuaRuntime
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
lua = LuaRuntime(unpack_returned_tuples=True)
lua.execute(open(os.path.join(HERE, "sp_harness.lua")).read())
lua.execute(r'''
function GetTime() return 0 end tinsert = table.insert; UISpecialFrames = {}
function UnitName() return "Brakka", "Ironhide" end function UnitFullName() return "Brakka", "Ironhide" end
function UnitFactionGroup() return "Horde" end
function UnitClass() return "Warrior", "WARRIOR" end
function UnitLevel() return 40 end
-- bags: Plans: Ornate Mithril Pants (7983) and an Enchanting formula (6342)
BAGS = { [0] = { 7983, 6342 } }
C_Container = {
	GetContainerNumSlots = function(bag) return BAGS[bag] and #BAGS[bag] or 0 end,
	GetContainerItemInfo = function(bag, slot) local id = BAGS[bag] and BAGS[bag][slot]; return id and { itemID = id, stackCount = 1 } or nil end,
}
''')
ns = lua.table()
loader = lua.eval("function(src, name, ns) local f = assert(load(src, '@'..name)); return f('ProfessionPathfinder', ns) end")
for fn in ["Core.lua", "Data.lua", "TrainerData.lua", "Sources.lua", "Trainer.lua", "Where.lua", "Alts.lua", "Gathering.lua", "Learn.lua", "Planner.lua", "UI.lua", "Fishing.lua", "Diagnose.lua"]:
    loader(open(os.path.join(REPO, fn)).read(), fn, ns)
lua.execute(r'''
local SP = ProfessionPathfinder
local E = SP.eventFrame:GetScript("OnEvent")
E(SP.eventFrame, "PLAYER_LOGIN")
SP.SaveCharacter()
local me = SP.MyKey()
local c = SP.db.chars[me]
c.profs = { Blacksmithing = { skill = 182, max = 225 }, Mining = { skill = 213, max = 225 } }
c.learned = { [164] = { [2660] = true } }
-- an alt: Blacksmithing 300 that knows the pants, and a bank character with nothing
SP.db.chars["Zuli-Moonshade"] = { name = "Zuli", class = "ROGUE", level = 60, faction = "Horde",
	profs = { Blacksmithing = { skill = 300, max = 300 }, Engineering = { skill = 150, max = 225 } },
	learned = { [164] = { [9945] = true }, [202] = {} }, learnedAt = { [164] = 1, [202] = 1 } }
SP.db.chars["Banky-Moonshade"] = { name = "Banky", class = "DRUID", level = 1, faction = "Horde", profs = {},
	recipeBank = { [7192] = 1 } }

local function Has(lines, pat)
	for _, l in ipairs(lines) do if l:find(pat) then return true end end
	return false
end
-- Plans: Ornate Mithril Pants, learned at 195
local lines = SP.RecipeTooltipLines(7983)
assert(Has(lines, "You|r: |cffffd100can learn it at 195"), table.concat(lines, " / "))
assert(Has(lines, "Zuli|r: |cff999999already known"), table.concat(lines, " / "))
-- skill-ups: a recipe you can learn now shows how long it gives skill
c.profs.Blacksmithing.skill = 200
lines = SP.RecipeTooltipLines(7983)
assert(Has(lines, "can learn it now.*Blacksmithing 200, skill%-ups until"), table.concat(lines, " / "))
-- nobody has Enchanting
lines = SP.RecipeTooltipLines(6342)
assert(#lines == 1 and lines[1]:find("None of your characters has Enchanting"), lines[1])
-- a Goblin Engineering schematic: Zuli has no specialization
lines = SP.RecipeTooltipLines(7192)
assert(Has(lines, "Zuli|r: |cffff6060needs"), table.concat(lines, " / "))
-- not a recipe item: nothing
assert(SP.RecipeTooltipLines(2589) == nil)

-- the tooltip itself
local added = {}
local tt = { GetItem = function() return "Plans", "|Hitem:7983::|h[Plans]|h" end,
	AddLine = function(_, t) added[#added + 1] = t end, Show = function() end }
SP.AddRecipeTooltip(tt)
assert(added[1]:find("Profession Pathfinder") and #added >= 3, #added)
local before = #added
SP.AddRecipeTooltip(tt)
assert(#added == before, "not twice in the same tooltip")
tt.ppRecipeDone = nil
SP.db.recipeTooltips = false
added = {}
SP.AddRecipeTooltip(tt)
assert(#added == 0, "the option turns it off")
SP.db.recipeTooltips = true

-- recipe items in your bags are remembered; a bank is read while it's open
SP.SaveRecipeItems()
assert(c.recipeBags[7983] == 1 and c.recipeBags[6342] == 1 and not c.recipeBank)
-- recipes waiting for Zuli: nothing (knows the pants; the schematic needs Goblin)
assert(#SP.WaitingRecipes("Zuli-Moonshade", 164) == 0)
-- waiting for you: the pants in your own bags
local w = SP.WaitingRecipes(me, 164)
assert(#w == 1 and w[1].item == 7983 and w[1].holder == "you" and w[1].state == "now", #w)
-- another character holding a recipe shows up as a way to get it
local alts = SP.AltsWith(7192)
assert(#alts == 1 and alts[1].name == "Banky" and alts[1].spot == "bank")

-- another character's missing recipes, from what it knew last time
local m, prof = SP.CharMissing("Zuli-Moonshade", 164)
assert(m and prof.skill == 300 and m.known == 1 and m.total > 100, m and m.total)
assert(SP.missingFor == nil, "reset after the list")
assert(SP.CharMissing("Banky-Moonshade", 164) == nil)

-- the Characters view: a profession row opens that character's list
SP.UI.view = "chars"
SP.UI:Show(nil, nil)
local found
for _, r in ipairs(SP.UI:AllRows()) do
	if r._shown and r.text._text:find("Blacksmithing") and r.action and r.tip and table.concat(r.tip, " "):find("Knows 1 of") then found = r end
end
assert(found, "Zuli's Blacksmithing row")
found.action("LeftButton")
SP.UI:Show(nil, nil)
assert(SP.UI.view == "altmissing" and SP.UI.missingRows and #SP.UI.missingRows > 20)
assert(SP.UI.frame.planHeader._text:find("Recipes Zuli is missing"), SP.UI.frame.planHeader._text)
assert(SP.UI.frame.viewButton._text == "Back")
assert(SP.UI.compact == true, "the list runs its rows one under another, no gaps")
for _, r in ipairs(SP.UI:AllRows()) do assert(r.recipeID == nil, "no recipe to open for another character") end
-- your own row: waiting recipes
SP.UI.view = "chars"
SP.UI:Show(nil, nil)
local mine
for _, r in ipairs(SP.UI:AllRows()) do
	if r._shown and r.text._text and r.text._text:find("1 recipe waiting") then mine = r end
end
assert(mine, "1 recipe waiting on your Blacksmithing row")

-- a recipe you hold that needs more skill than you have isn't "ready to learn now"
local oldOwned = SP.Owned
SP.Owned = function(item) return item == 7983 and 1 or 0 end
local held = SP.MissingEntry({ name = "Blacksmithing", id = 164, skill = 100, max = 150 }, 9945, { name = "Ornate Mithril Pants" })
assert(held.group == "held" and held.where:find("at 195"), held.group)
local ready = SP.MissingEntry({ name = "Blacksmithing", id = 164, skill = 200, max = 225 }, 9945, { name = "Ornate Mithril Pants" })
assert(ready.group == "now", ready.group)
SP.Owned = oldOwned
-- the waiting count sits on the left of the row, not over the rank on the right
for _, r in ipairs(SP.UI:AllRows()) do
	if r._shown and r.right._text then assert(not r.right._text:find("waiting"), r.right._text) end
end

-- /ppf report: new trainer recipes and known recipes the addon left out
SP.db.teach = { [9950] = 200, [2661] = 30 }  -- 2661 is in the built-in trainer data already
SP.db.teachCost = { [9950] = 1500 }
c.learned[164][28463] = true                   -- an Ironvine recipe ("maybe not in WoW Forever")
local rep = table.concat(SP.PlayerReport(), "\n")
assert(rep:find("\nPPR1 ") and rep:find("\nT164 9950@200/1500") and not rep:find("2661@"), rep)
assert(rep:find("\nK164 28463"), rep)
assert(not rep:find("Brakka") and not rep:find("Zuli"), "no character names")
SP.db.teach, c.learned[164][28463] = {}, nil
assert(table.concat(SP.PlayerReport(), " "):find("Nothing new to report"))
''')
print("alts ok")
