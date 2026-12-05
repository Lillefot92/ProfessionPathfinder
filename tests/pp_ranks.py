"""Who teaches each rank. A crafting trainer's title is one rank above what
they teach (Saru Steelfury <Artisan Blacksmith> teaches Expert, to 225); only
the "Master" trainers teach Artisan. A player at Blacksmithing 208/225 in
Orgrimmar was sent to Saru for Artisan; it's Brikk Keencraft in Booty Bay.
Checked against icy-veins.com's WoW Forever profession guides."""
import os
from lupa import LuaRuntime
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
lua = LuaRuntime(unpack_returned_tuples=True)
lua.execute(open(os.path.join(HERE, "sp_harness.lua")).read())
lua.execute('function GetTime() return 0 end tinsert = table.insert; UISpecialFrames = {}\nfunction UnitName() return "T" end function GetRealmName() return "F" end\nFACTION = "Horde" function UnitFactionGroup() return FACTION end')
loader = lua.eval("function(src, name, ns) local f = assert(load(src, '@'..name)); return f('ProfessionPathfinder', ns) end")
ns = lua.table()
for fn in ["Core.lua", "Sources.lua", "Where.lua"]:
    loader(open(os.path.join(REPO, fn)).read(), fn, ns)
lua.execute(r'''
local SP = ProfessionPathfinder
local function Names(prof, rank)
  local t = {}
  for _, p in ipairs(SP.RankPlaces(prof, rank)) do t[p.npc.name] = true end
  return t
end
local function Same(prof, rank, want)
  local got = Names(prof, rank)
  local list = {} for n in pairs(got) do list[#list + 1] = n end table.sort(list)
  print(FACTION, prof, rank, table.concat(list, ", "))
  for _, n in ipairs(want) do assert(got[n], prof .. " " .. rank .. ": " .. n .. " missing") end
  local n = 0 for _ in pairs(got) do n = n + 1 end
  assert(n == #want, prof .. " " .. rank .. ": extra trainers")
end
FACTION = "Horde"
Same("Blacksmithing", "Artisan", { "Brikk Keencraft" })
Same("Blacksmithing", "Expert", { "Saru Steelfury" })
Same("Leatherworking", "Artisan", { "Hahrana Ironhide" })
Same("Leatherworking", "Expert", { "Una" })
Same("Tailoring", "Artisan", { "Daryl Stack" })
Same("Tailoring", "Expert", { "Josef Gregorian" })
Same("Alchemy", "Artisan", { "Rogvar", "Master Mycologist Shurome" })
Same("Enchanting", "Artisan", { "Annora" })
Same("Enchanting", "Expert", { "Hgarth" })
Same("Engineering", "Artisan", { "Buzzek Bracketswing", "Kaylaena Springwhisper" })
Same("Engineering", "Expert", { "Roxxik" })
FACTION = "Alliance"
Same("Blacksmithing", "Artisan", { "Brikk Keencraft" })
Same("Blacksmithing", "Expert", { "Bengus Deepforge", "Alard Schmied" })
Same("Leatherworking", "Artisan", { "Drakk Stonehand" })
Same("Tailoring", "Artisan", { "Timothy Worthington" })
Same("Alchemy", "Artisan", { "Kylanna Windwhisper", "Master Mycologist Shurome" })
Same("Enchanting", "Artisan", { "Annora" })
Same("Engineering", "Artisan", { "Buzzek Bracketswing", "Kaylaena Springwhisper" })
-- Journeyman: an "Expert" trainer teaches it, a "Journeyman" one doesn't
FACTION = "Horde"
local j = Names("Blacksmithing", "Journeyman")
assert(j["Snarl"] and j["Traugh"] and j["Angus Hammerhand"] and not j["Saru Steelfury"] and not j["Brikk Keencraft"], "Journeyman Blacksmithing")
-- Cooking: its trainers teach Journeyman; First Aid's Trauma Surgeons don't
assert(next(Names("Cooking", "Journeyman")), "Journeyman Cooking")
assert(not Names("First Aid", "Journeyman")["Doctor Gregory Victor"], "Trauma Surgeon is not a Journeyman trainer")
-- gathering trainers teach every rank
assert(Names("Mining", "Artisan")["Makaru"], "Makaru teaches Artisan Mining")
-- the chat line for the player's case
print((SP.RankWhere("Blacksmithing", "Artisan")))
assert(SP.RankWhere("Blacksmithing", "Artisan"):find("Brikk Keencraft", 1, true))
''')
print("ok")
