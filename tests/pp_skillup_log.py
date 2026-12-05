"""First Aid 247 (a player's real case): Mageweave Bandage is green, Heavy
Mageweave Bandage is yellow/orange. The player's own log said green Mageweave
worked 12 times in 11 crafts (skill-ups counted twice), so the plan began with
"2x Mageweave Bandage" for one point and then switched. Recipes are now chosen
by the same odds at every point, the craft log no longer counts a skill-up
twice, and crafts at the skill cap don't count."""
import os
from lupa import LuaRuntime
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
lua = LuaRuntime(unpack_returned_tuples=True)
lua.execute(open(os.path.join(HERE, "sp_harness.lua")).read())
lua.execute(r'''
T = 0
function GetTime() return T end tinsert = table.insert; UISpecialFrames = {}
ITEMS = { [4338] = "Mageweave Cloth", [14047] = "Runecloth", [8544] = "Mageweave Bandage", [8545] = "Heavy Mageweave Bandage" }
OWNED = {}
AH = { [4338] = 300, [14047] = 500 }
VENDOR = {}
function UnitName() return "Tester" end
function GetRealmName() return "Forever" end
function GetProfessions() return 1 end
function GetProfessionInfo(i) return "First Aid", nil, 0, 0, 0, 0, 129 end
SKILL, MAX = 247, 300
BOOK = {
  [10840] = { name = "Mageweave Bandage", reagents = { { 4338, 1 } }, out = 8544 },
  [10841] = { name = "Heavy Mageweave Bandage", reagents = { { 4338, 2 } }, out = 8545 },
}
local function diffAt(yellow, gray, s) if s >= gray then return 3 end if s >= (yellow + gray) / 2 then return 2 end if s >= yellow then return 1 end return 0 end
C_TradeSkillUI.GetChildProfessionInfo = function() return { professionName = "First Aid", professionID = 129, skillLevel = SKILL, maxSkillLevel = MAX } end
C_TradeSkillUI.GetAllRecipeIDs = function() return { 10840, 10841 } end
C_TradeSkillUI.GetRecipeInfo = function(id)
  local d = SPD[129][id]
  return { name = BOOK[id].name, learned = true, relativeDifficulty = diffAt(d[1], d[2], SKILL), maxTrivialLevel = d[2], numSkillUps = 1, icon = id, craftable = true }
end
C_TradeSkillUI.GetRecipeSchematic = function(id)
  local r = BOOK[id]; local slots = {}
  for _, rg in ipairs(r.reagents) do slots[#slots+1] = { required = true, reagentType = 1, quantityRequired = rg[2], reagents = { { itemID = rg[1] } } } end
  return { reagentSlotSchematics = slots, outputItemID = r.out, quantityMin = 1 }
end
''')
ns = lua.table()
loader = lua.eval("function(src, name, ns) local f = assert(load(src, '@'..name)); return f('ProfessionPathfinder', ns) end")
for fn in ["Core.lua", "Sources.lua", "Where.lua", "Alts.lua", "Data.lua", "TrainerData.lua", "Trainer.lua", "Gathering.lua", "Learn.lua", "Planner.lua", "UI.lua", "Fishing.lua", "Diagnose.lua"]:
    loader(open(os.path.join(REPO, fn)).read(), fn, ns)
lua.execute(r'''
local SP = ProfessionPathfinder
SPD = SP.DATA
local E = SP.eventFrame:GetScript("OnEvent")
E(SP.eventFrame, "ADDON_LOADED", "ProfessionPathfinder"); E(SP.eventFrame, "PLAYER_LOGIN")
SP.OvertimeBonus = function() return 0 end

-- an old (version 1) log is cleared once, the colors seen stay
SP.db.learn = { [10840] = { green = 240, gray = 270, log = { [1] = { c = 41, u = 48 }, [2] = { c = 11, u = 12 } } } }
SP.db.learnLogVersion = nil
assert(SP.LearnEntry(10840).log == nil and SP.LearnEntry(10840).green == 240 and SP.db.learnLogVersion == 2)

-- the same inflated log, as if kept: the plan must still start with Heavy Mageweave
SP.LearnEntry(10840).log = { [1] = { c = 41, u = 48 }, [2] = { c = 11, u = 12 } }
E(SP.eventFrame, "TRADE_SKILL_SHOW"); RunTimers()
local plan = SP.lastPlan
for _, s in ipairs(plan.steps) do print(string.format("  %3d-%3d  %5.1fx %s", s.from, s.to, s.crafts, s.recipe.name)) end
assert(plan.steps[1].recipe.name == "Heavy Mageweave Bandage", "first step: " .. plan.steps[1].recipe.name)
for _, s in ipairs(plan.steps) do assert(s.recipe.name ~= "Mageweave Bandage", "green Mageweave planned") end

-- craft log: craft 1's point lands after craft 2 started; it must count once
SP.LearnEntry(10841).log = nil
local L = SP.learnFrame:GetScript("OnEvent")
local function Start() L(nil, "UNIT_SPELLCAST_START", "player", "g", 10841) end
local function Done() L(nil, "UNIT_SPELLCAST_SUCCEEDED", "player", "g", 10841) end
SKILL = 250
T = 0; Start(); T = 3; Done()          -- craft 1 finishes at 250
T = 3.1; Start()                       -- craft 2 starts, skill still reads 250
SKILL = 251; T = 4.5; RunTimers()      -- craft 1's point arrives; its timer reads 251
T = 6.1; Done()                        -- craft 2 finishes, its point not in yet
SKILL = 252; T = 7.6; RunTimers()      -- craft 2's timer reads 252
local lg = SP.LearnEntry(10841).log[SP.LearnEntry(10841).log[0] and 0 or 1] or {}
local c, u = 0, 0 for _, x in pairs(SP.LearnEntry(10841).log) do c, u = c + x.c, u + x.u end
print("crafts", c, "ups", u)
assert(c == 2 and u == 2, "two crafts, two points")

-- at the skill cap a craft is not a failed skill-up
SP.LearnEntry(10840).log = nil
SKILL, MAX = 300, 300
T = 10; L(nil, "UNIT_SPELLCAST_START", "player", "g", 10840); T = 13; L(nil, "UNIT_SPELLCAST_SUCCEEDED", "player", "g", 10840)
T = 15; RunTimers()
assert(SP.LearnEntry(10840).log == nil, "craft at the cap was logged")
''')
print("ok")
