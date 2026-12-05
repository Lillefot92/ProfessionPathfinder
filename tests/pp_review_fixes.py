"""Fixes from the code review of 1.5.1:
R1 "Reset all settings" resets only the options (characters, recipes, trainer
   data and logs stay); R2 a trainer recipe isn't used to make materials before
   the plan reaches its skill; R3 a step whose recipe isn't learned says so even
   when making materials already counted its training; R4 another character's
   faction never sticks after its missing list; R5 the Characters view scrolls;
   R6 the bank is read as soon as it opens; R8 class trainers' filters are left
   alone and their windows aren't read over and over."""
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
BAGS = { [0] = {} }
-- keep every frame, to send it events
local cf = CreateFrame
ALL_FRAMES = {}
function CreateFrame(...) local f = cf(...); ALL_FRAMES[#ALL_FRAMES + 1] = f; return f end
function Fire(event, ...)
	for _, f in ipairs(ALL_FRAMES) do
		local h = f:GetScript("OnEvent")
		if h then h(f, event, ...) end
	end
end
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
SP.Fishing.eventFrame:GetScript("OnEvent")(SP.Fishing.eventFrame, "PLAYER_LOGIN")
SP.SaveCharacter()
local me = SP.MyKey()

-- R1: reset keeps what the addon learned, puts the options back
SP.db.chars[me].profs = { Blacksmithing = { skill = 208, max = 225 } }
SP.db.learn = { [10841] = { gray = 300 } }
SP.db.teach = { [9928] = 200 }
SP.db.legacy = { Blacksmithing = { [150] = true } }
SP.db.fishSaved = { Sound_MusicVolume = "0.4" }
SP.db.bagsFree, SP.db.resale, SP.db.target, SP.db.fishKey = false, "best", 250, "G"
SP.ResetSettings()
assert(SP.db.chars[me] and SP.db.chars[me].profs.Blacksmithing, "characters kept")
assert(SP.db.learn[10841] and SP.db.teach[9928] and SP.db.legacy.Blacksmithing[150], "learned data kept")
assert(SP.db.bagsFree == true and SP.db.resale == "vendor" and SP.db.target == 0 and SP.db.fishKey == "F", "options reset")
assert(SP.db.fishSaved == nil or SP.db.fishSaved.Sound_MusicVolume == "0.4", "saved sound settings not lost")
-- the Options window's Defaults button does the same
SP.db.resale = "off"
SP.optionsPanel.OnDefault()
assert(SP.db.resale == "vendor" and SP.db.chars[me], "Defaults keeps characters")

-- R2 + R3: Grinding Stone is learned at 195; the helm steps at 190 need one each
SP.COOLDOWN = nil
SP.OvertimeBonus = function() return 0 end
AH = { [1] = 100, [2] = 5000, [3] = 100 }
OWNED = {}
local helm = { id = 900001, name = "Helm", diff = 0, gray = 230, yellow = 200, ups = 1, reagents = { { itemID = 3, count = 4 }, { itemID = 2, count = 1 } } }
local stone = { id = 900002, name = "Grinding Stone", gray = 230, yellow = 215, ups = 1, unlearned = true, learn = 195, trainCost = 100,
  how = "trainer", reagents = { { itemID = 1, count = 2 } }, output = 2 }
local plan = SP.MakePlan({ name = "Blacksmithing", skill = 190, max = 225, id = 164 }, { helm }, SP.db, {}, { stone })
for _, s in ipairs(plan.steps) do print(string.format("  step %d-%d %dx %s learn=%s", s.from, s.to, s.crafts, s.recipe.name, tostring(s.learn))) end
for _, p in ipairs(plan.prep) do
  assert(not (p.recipe == stone and (p.learnAt or 0) > 190 and plan.steps[1].recipe == helm and plan.steps[1].from < 195),
    "Grinding Stones made before 195")
end
local stoneStep
for _, s in ipairs(plan.steps) do if s.recipe == stone then stoneStep = stoneStep or s end end
assert(stoneStep and stoneStep.learn, "the Grinding Stone step says to learn it")
local n = 0 for _, t in ipairs(plan.toLearn) do if t.recipe == stone then n = n + 1 end end
assert(n == 1, "listed once to learn")
-- from 195, where it can be learned, it may make materials again
local plan2 = SP.MakePlan({ name = "Blacksmithing", skill = 195, max = 225, id = 164 }, { helm }, SP.db, {}, { stone })
assert(plan2.steps[1], "a plan from 195")

-- R4: an error while building another character's list doesn't leave its faction behind
local old = SP.MissingEntry
SP.MissingEntry = function() error("boom") end
local ok = pcall(SP.MissingRecipes, { name = "Blacksmithing", id = 164, skill = 1, max = 75 },
  { learned = {}, specs = {}, faction = "Alliance", key = "X" })
SP.MissingEntry = old
assert(not ok and SP.missingFor == nil, "faction reset after an error")
assert(SP.FactionLetter() == "H", "your own faction again")

-- R5: many characters: the Characters view scrolls
for i = 1, 12 do
  SP.db.chars["Alt" .. i .. "-Moonshade"] = { name = "Alt" .. i, class = "ROGUE", level = 10 + i, faction = "Horde",
    profs = { Mining = { skill = 50, max = 75 }, Skinning = { skill = 40, max = 75 } } }
end
SP.UI.view = "chars"
SP.UI:Show(nil, nil)
local total = #SP.UI.charRows
assert(total > SP.UI:RowCount(), "more lines than rows: " .. total)
local rows = SP.UI:AllRows()
assert(rows[#rows].text._text:find("more %(scroll down%)"), rows[#rows].text._text)
local first = rows[1].text._text
SP.UI.frame:GetScript("OnMouseWheel")(SP.UI.frame, -1)
assert(SP.UI.scroll == 3 and rows[1].text._text ~= first, "scrolled")
for i = 1, 20 do SP.UI.frame:GetScript("OnMouseWheel")(SP.UI.frame, -1) end
assert(SP.UI.scroll == total - SP.UI:RowCount(), "stops at the end")
assert(not rows[#rows].text._text:find("scroll down"), "last line shown at the end")
assert(SP.UI.frame.note._text:find("Scroll with the mouse wheel"))

-- R6: a quick bank visit still counts: read at once, before the 1 s rescan
BANK_CONTAINER = -1
BAGS = { [0] = {}, [-1] = { 7983 } }
TIMERS = {}
Fire("BANKFRAME_OPENED")
Fire("BANKFRAME_CLOSED")
TIMERS = {} -- the later rescan never runs (the bank is closed by then)
assert(SP.db.chars[me].recipeBank and SP.db.chars[me].recipeBank[7983] == 1, "bank read when it opened")

-- R8: trainers
FILTER = { available = true, unavailable = false, used = true }
function GetTrainerServiceTypeFilter(k) return FILTER[k] end
CHANGES = 0
function SetTrainerServiceTypeFilter(k, v) CHANGES = CHANGES + 1; FILTER[k] = v end
-- a class trainer the game names as one: nothing touched
function IsTradeskillTrainer() return false end
function GetNumTrainerServices() return 3 end
function GetTrainerServiceInfo(i) return "Battle Shout", "", "available" end
function GetTrainerServiceSkillReq(i) return nil, nil end
assert(SP.Trainer.Read() == 0 and CHANGES == 0 and FILTER.used == true, "class trainer left alone")
-- a game that can't tell: read, but the filters go back exactly (used stays on)
IsTradeskillTrainer = nil
SP.Trainer.Read()
assert(FILTER.used == true and FILTER.unavailable == false, "filters as they were")
-- no endless re-reading: updates after the window opens read at most 3 times
local reads, origRead = 0, SP.Trainer.Read
SP.Trainer.Read = function() reads = reads + 1; return origRead() end
SP.Trainer.pending = false -- (this test sends every event to every frame)
Fire("TRAINER_SHOW"); RunTimers()
for i = 1, 10 do Fire("TRAINER_UPDATE"); RunTimers() end
SP.Trainer.Read = origRead
print("class trainer reads:", reads)
assert(reads <= 3, "read " .. reads .. " times")
-- a profession trainer still hides known recipes (option on)
GetTrainerServiceSkillReq = function(i) return "Blacksmithing", 200 end
GetTrainerServiceInfo = function(i) return "Heavy Mithril Gauntlet", "", "unavailable" end
FILTER.used = true
SP.Trainer.Read()
assert(FILTER.used == false, "known recipes hidden at a profession trainer")
''')
print("ok")
