"""QuestieDB's WoW Forever data with its Static Corrections applied.

The raw tables in data/Forever/ (what make_sources.py read before) leave out
everything QuestieDB adds on top: Forever's new items, quests and NPCs (the
generated delta-base), what players' traces saw (drops, vendors, quest
rewards) and the hand-made Forever fixes. QuestieDB applies those in game;
this applies the same files, in the same order (src/config.lua
ownedCorrections, Static ones only), to the raw tables.

load(L, qdb) -> {"Npc": table, "Item": table, "Quest": table, "Object": table}
(Lua tables in the LuaRuntime L, keyed like the raw data)."""
import os, re

APPLY = r'''
local function same(a, b)
  if type(a) ~= "table" or type(b) ~= "table" then return a == b end
  for k, v in pairs(a) do if not same(v, b[k]) then return false end end
  for k in pairs(b) do if a[k] == nil then return false end end
  return true
end
local function isList(t)
  local n = 0
  for k in pairs(t) do
    if type(k) ~= "number" then return false end
    n = n + 1
  end
  return n == #t
end
local function appendList(t, v)
  for _, x in ipairs(v) do
    local dup = false
    for _, y in ipairs(t) do if same(x, y) then dup = true break end end
    if not dup then t[#t + 1] = x end
  end
end
-- add members of v into t: a list of values or tuples, groups ({npcs, objects,
-- items} for quest givers) or lists keyed by zone (spawns)
local function addInto(t, v, grouped)
  if grouped then
    for k, sub in pairs(v) do
      t[k] = t[k] or {}
      appendList(t[k], type(sub) == "table" and sub or { sub })
    end
  elseif isList(v) then
    appendList(t, v)
  else
    for k, sub in pairs(v) do
      if type(sub) == "table" then
        t[k] = t[k] or {}
        appendList(t[k], sub)
      else
        t[k] = sub
      end
    end
  end
end
local function removeFrom(t, v)
  if type(t) ~= "table" then return end
  for k, sub in pairs(v) do
    if type(sub) == "table" and type(t[k]) == "table" and not isList(v) then
      removeFrom(t[k], sub)
    else
      for i = #t, 1, -1 do if same(t[i], sub) then table.remove(t, i) end end
    end
  end
end
function PP_ApplyFixes(db, fixes, noNew, noOverwrite, grouped)
  local n = 0
  for id, fields in pairs(fixes) do
    local e = db[id]
    if not e and not noNew then e = {}; db[id] = e end
    if e and type(fields) == "table" then
      n = n + 1
      for k, v in pairs(fields) do
        if type(k) == "number" and k > 1000 then
          local i = k - 1000
          if type(e[i]) ~= "table" then e[i] = (e[i] ~= nil) and { e[i] } or {} end
          addInto(e[i], type(v) == "table" and v or { v }, grouped and grouped[i])
        elseif type(k) == "number" and k < 0 then
          removeFrom(e[k + 1000], type(v) == "table" and v or { v })
        elseif type(k) == "number" then
          if not (noOverwrite and e[k] ~= nil) then e[k] = v end
        end
      end
    end
  end
  return n
end
'''


def _keys(qdb, kind):
    src = open(os.path.join(qdb, "src", "meta", kind.lower() + "Meta.lua"), encoding="utf-8").read()
    block = src.split("keys = {", 1)[1].split("\n  },", 1)[0]
    keys = {}
    for name, idx in re.findall(r"\['(\w+)'\]\s*=\s*(\d+)", block):
        idx = int(idx)
        keys[name] = idx
        keys[name + "_add"] = idx + 1000
        keys[name + "_remove"] = idx - 1000
    return keys


def load(L, qdb, raw, verbose=True):
    """raw: {"Npc": lua table, ...} from data/Forever. Returns the same tables, corrected."""
    old = os.getcwd()
    os.chdir(qdb)
    try:
        L.execute(APPLY)
        consts = L.execute('return dofile("src/corrections/enum/constants.lua")')
        G = L.globals()
        forever = consts["byExpansion"]["Forever"]
        any_zero = L.eval('setmetatable({}, { __index = function() return 0 end })')
        def tbl(d):
            t = L.table()
            for k, v in d.items(): t[k] = v
            return t
        qdbmod = L.table()
        for kind, field in (("Item", "itemKeys"), ("Quest", "questKeys"), ("Npc", "npcKeys"), ("Object", "objectKeys")):
            qdbmod[field] = tbl(_keys(qdb, kind))
        qdbmod["raceKeys"] = forever["raceKeys"]
        qdbmod["npcFlags"] = forever["npcFlags"]
        for name in ("factionIDs", "itemClasses", "npcRanks", "questFlags", "sortKeys", "specialFlags", "waypointPresets"):
            qdbmod[name] = consts[name] or any_zero
        qdbmod["classKeys"] = any_zero
        G.PP_MODS = L.table()
        G.PP_IMPORTS = L.table()
        G.PP_IMPORTS["QuestieDB"] = qdbmod
        G.PP_IMPORTS["ZoneDB"] = tbl({"zoneIDs": consts["zoneIDs"]})
        G.PP_IMPORTS["QuestieProfessions"] = tbl({"professionKeys": consts["professionKeys"], "rankNames": consts["rankNames"],
                                                  "specializationKeys": consts["specializationKeys"]})
        G.PP_IMPORTS["Phasing"] = tbl({"phases": consts["phases"] or any_zero})
        L.execute(r'''
          local mt
          mt = { __index = function(t, k) local v = setmetatable({}, mt); rawset(t, k, v); return v end,
                 __call = function(_, s) return s end }
          local function anything() return setmetatable({}, mt) end
          PP_IMPORTS.QuestieCorrections = anything()
          QuestieLoader = {
            CreateModule = function(_, name) PP_MODS[name] = PP_MODS[name] or {}; return PP_MODS[name] end,
            ImportModule = function(_, name) return PP_IMPORTS[name] or anything() end,
          }
          Questie = anything()
        ''')
        specs = L.execute('return dofile("src/config.lua").ownedCorrections')
        done = []
        for i in sorted(specs.keys()):
            spec = specs[i]
            if spec["owned"] != "Forever" or not spec["static"]: continue
            path = os.path.join("src", "corrections", spec["file"])
            ok = L.eval('function(p) local f, err = loadfile(p); if not f then return false, err end; return pcall(f) end')(path)
            if isinstance(ok, tuple) and not ok[0]:
                if verbose: print("questie_forever: could not load", spec["file"], ok[1])
                continue
            mod = G.PP_MODS[spec["module"]]
            opts = spec["options"]
            for j in sorted(spec["static"].keys()):
                fn = spec["static"][j]
                res = L.eval('function(m, fn) return pcall(m[fn], m) end')(mod, fn)
                if not res[0] or res[1] is None:
                    if verbose: print("questie_forever: %s:%s failed: %s" % (spec["file"], fn, res[1] if len(res) > 1 else "?"))
                    continue
                grouped = L.eval("{[2]=true,[3]=true}") if spec["datatype"] == "Quest" else None
                n = G.PP_ApplyFixes(raw[spec["datatype"]], res[1], bool(opts and opts["noNewEntries"]), bool(opts and opts["noOverwrites"]), grouped)
                done.append("%s %d" % (spec["file"].split("/")[-1], n))
        if verbose: print("questie_forever: applied", ", ".join(done))
    finally:
        os.chdir(old)
    return raw
