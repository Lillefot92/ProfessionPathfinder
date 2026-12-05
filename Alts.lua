-- Profession Pathfinder - your characters' recipes
-- Remembers which recipes each character knows and which recipe items they
-- hold (bags and bank), and adds a line per character to recipe item
-- tooltips: can learn now, can learn later, already knows it, needs a
-- specialization.

local ADDON, SP = ...

local MAX_LEVEL_SKILL = 300

local function SpellName(id)
	if C_Spell and C_Spell.GetSpellName then
		local ok, n = pcall(C_Spell.GetSpellName, id)
		if ok and n then return n end
	end
	if GetSpellInfo then
		local ok, n = pcall(GetSpellInfo, id)
		if ok and n then return n end
	end
	return nil
end
SP.SpellName = SpellName

local function ClassColor(class)
	local c = class and RAID_CLASS_COLORS and RAID_CLASS_COLORS[class]
	return (c and c.colorStr) or "ffffffff"
end

---------------------------------------------------------------------------
-- What each character knows: saved when a profession window is open
---------------------------------------------------------------------------
local lastSaved = {}
function SP.SaveLearned(prof)
	local T = C_TradeSkillUI
	local data = prof and SP.DATA and SP.DATA[prof.id]
	if not (data and T and T.GetAllRecipeIDs and T.GetRecipeInfo and SP.db) then return end
	local now = GetTime and GetTime() or 0
	if lastSaved[prof.id] and now - lastSaved[prof.id] < 10 then return end
	local ok, ids = pcall(T.GetAllRecipeIDs)
	if not ok or type(ids) ~= "table" or #ids == 0 then return end
	local set, n = {}, 0
	for _, id in ipairs(ids) do
		if data[id] then
			local okI, r = pcall(T.GetRecipeInfo, id)
			if okI and type(r) == "table" and r.learned then set[id] = true; n = n + 1 end
		end
	end
	if n == 0 then return end -- the window is still loading
	lastSaved[prof.id] = now
	SP.SaveCharacter()
	local c = SP.db.chars[SP.MyKey()]
	c.learned = c.learned or {}
	c.learned[prof.id] = set
	c.learnedAt = c.learnedAt or {}
	c.learnedAt[prof.id] = time and time() or 0
end

---------------------------------------------------------------------------
-- Recipe items each character holds (bags always, bank when it's open)
---------------------------------------------------------------------------
local function NumSlots(bag)
	if C_Container and C_Container.GetContainerNumSlots then
		local ok, n = pcall(C_Container.GetContainerNumSlots, bag)
		return ok and n or 0
	end
	if GetContainerNumSlots then
		local ok, n = pcall(GetContainerNumSlots, bag)
		return ok and n or 0
	end
	return 0
end

local function SlotItem(bag, slot)
	if C_Container and C_Container.GetContainerItemInfo then
		local ok, info = pcall(C_Container.GetContainerItemInfo, bag, slot)
		if ok and type(info) == "table" then return info.itemID, info.stackCount or 1 end
		return nil
	end
	if GetContainerItemID then
		local ok, id = pcall(GetContainerItemID, bag, slot)
		if ok then return id, 1 end
	end
	return nil
end

local function ScanBags(bags)
	local out = {}
	for _, bag in ipairs(bags) do
		for slot = 1, NumSlots(bag) do
			local id, count = SlotItem(bag, slot)
			if id and SP.ITEM_RECIPE and SP.ITEM_RECIPE[id] then out[id] = (out[id] or 0) + (count or 1) end
		end
	end
	return out
end

local function BagIDs()
	local list = {}
	for b = 0, (NUM_BAG_SLOTS or 4) do list[#list + 1] = b end
	return list
end

local function BankIDs()
	local list = { BANK_CONTAINER or -1 }
	local first = (NUM_BAG_SLOTS or 4) + 1
	for b = first, first + (NUM_BANKBAGSLOTS or 6) - 1 do list[#list + 1] = b end
	return list
end

function SP.SaveRecipeItems()
	if not (SP.db and SP.ITEM_RECIPE) then return end
	SP.SaveCharacter()
	local c = SP.db.chars[SP.MyKey()]
	local function Sig(t)
		local ids = {}
		for id, n in pairs(t or {}) do ids[#ids + 1] = id .. "x" .. n end
		table.sort(ids)
		return table.concat(ids, ",")
	end
	local before = Sig(c.recipeBags) .. "|" .. Sig(c.recipeBank)
	c.recipeBags = ScanBags(BagIDs())
	if SP.bankOpen then c.recipeBank = ScanBags(BankIDs()) end
	-- the Characters view works its counts out again when recipe items move
	if Sig(c.recipeBags) .. "|" .. Sig(c.recipeBank) ~= before then SP.recipeItemsVersion = (SP.recipeItemsVersion or 0) + 1 end
end

---------------------------------------------------------------------------
-- A recipe item and a character
---------------------------------------------------------------------------
-- { line, skill to learn, spells } for a recipe item
function SP.ItemRecipe(itemID)
	local r = SP.ITEM_RECIPE and SP.ITEM_RECIPE[itemID]
	if not r then return nil end
	local sids = {}
	for i = 3, #r do sids[#sids + 1] = r[i] end
	return r[1], r[2], sids
end

-- The recipe item that teaches a recipe spell, if the game has one
local itemFor
function SP.RecipeItemFor(sid)
	if not itemFor then
		itemFor = {}
		for item, r in pairs(SP.ITEM_RECIPE or {}) do
			for i = 3, #r do
				if not itemFor[r[i]] or item < itemFor[r[i]] then itemFor[r[i]] = item end
			end
		end
	end
	return itemFor[sid]
end

-- What a recipe means for one of your characters:
-- nil (no such profession), or { state = "known" | "now" | "later" | "rank" | "spec",
--   skill, max, req, grey, checked (we know what they know), spec name }
function SP.RecipeStatus(c, isMe, line, req, sids)
	local pname = SP.PROF_KEY and SP.PROF_KEY[line]
	local p = pname and c.profs and c.profs[pname]
	if not p then return nil end
	local learned = c.learned and c.learned[line]
	local s = { skill = p.skill or 0, max = p.max or 0, req = req or 0, checked = learned ~= nil }
	for _, sid in ipairs(sids) do
		if (learned and learned[sid]) or (isMe and SP.KnowsSpell and SP.KnowsSpell(sid)) then
			s.state = "known"
			return s
		end
	end
	local sid = sids[1]
	local d = SP.DATA and SP.DATA[line] and SP.DATA[line][sid]
	s.grey = d and d[2]
	local spec = SP.SPEC_RECIPES and SP.SPEC_RECIPES[sid]
	if spec then
		local have = (c.specs and c.specs[spec]) or (isMe and SP.MySpecs and SP.MySpecs()[spec])
		if not have then
			s.state, s.spec = "spec", SP.SPECS and SP.SPECS[spec] and SP.SPECS[spec][1] or "a specialization"
			return s
		end
	end
	if s.skill >= s.req then
		s.state = "now"
	elseif s.max < s.req and s.max < MAX_LEVEL_SKILL then
		s.state = "rank"
	else
		s.state = "later"
	end
	return s
end

-- Characters, you first, then by level
function SP.CharList()
	local me, list = SP.MyKey(), {}
	for key, c in pairs(SP.db and SP.db.chars or {}) do list[#list + 1] = { key = key, c = c, me = key == me } end
	table.sort(list, function(a, b)
		if a.me ~= b.me then return a.me end
		if (a.c.level or 0) ~= (b.c.level or 0) then return (a.c.level or 0) > (b.c.level or 0) end
		return (a.c.name or a.key) < (b.c.name or b.key)
	end)
	return list
end

local function SkillUpText(s)
	if not s.grey then return "" end
	if s.skill < s.grey then return ", skill-ups until " .. math.min(s.grey, MAX_LEVEL_SKILL) end
	return ", no skill-ups left"
end

-- Tooltip lines for a recipe item: { {text, r, g, b}, ... }
function SP.RecipeTooltipLines(itemID)
	local line, req, sids = SP.ItemRecipe(itemID)
	if not line or not SP.db then return nil end
	local pname = SP.PROF_KEY[line] or "?"
	local out, any, allKnow = {}, false, true
	for _, e in ipairs(SP.CharList()) do
		local s = SP.RecipeStatus(e.c, e.me, line, req, sids)
		if s then
			any = true
			local who = "|c" .. ClassColor(e.c.class) .. (e.me and "You" or (e.c.name or e.key)) .. "|r: "
			local text
			if s.state == "known" then
				text = who .. "|cff999999already known|r"
			else
				allKnow = false
				if s.state == "now" then
					text = who .. "|cff40ff40can learn it now|r |cffbbbbbb(" .. pname .. " " .. s.skill .. SkillUpText(s) .. ")|r"
				elseif s.state == "later" then
					text = who .. "|cffffd100can learn it at " .. s.req .. "|r |cffbbbbbb(now " .. s.skill .. ")|r"
				elseif s.state == "rank" then
					text = who .. "|cffffd100can learn it at " .. s.req .. "|r |cffbbbbbb(now " .. s.skill .. "/" .. s.max .. ": train the next rank first)|r"
				elseif s.state == "spec" then
					text = who .. "|cffff6060needs " .. s.spec .. "|r"
				end
				if not s.checked then text = text .. " |cff999999(open " .. pname .. " once to check)|r" end
			end
			out[#out + 1] = text
		end
	end
	if not any then
		return { "|cff999999None of your characters has " .. pname .. ".|r" }
	end
	if allKnow and #out > 1 then return { "|cff999999All your characters with " .. pname .. " know it.|r" } end
	if #out > 6 then
		local n = #out - 6
		for i = #out, 7, -1 do out[i] = nil end
		out[#out + 1] = "|cff999999... and " .. n .. " more|r"
	end
	return out
end

---------------------------------------------------------------------------
-- The tooltip
---------------------------------------------------------------------------
local function ItemIDFromTooltip(tt, data)
	if data and data.id then return data.id end
	if tt and tt.GetItem then
		local ok, _, link = pcall(tt.GetItem, tt)
		if ok and link then
			local id = link:match("item:(%d+)")
			return id and tonumber(id)
		end
	end
	return nil
end

local function AddToTooltip(tt, data)
	if not (SP.db and SP.db.recipeTooltips ~= false) then return end
	local id = ItemIDFromTooltip(tt, data)
	if not id or not (SP.ITEM_RECIPE and SP.ITEM_RECIPE[id]) then return end
	-- recipe tooltips can be built twice (the item they make is added to them)
	if tt.ppRecipeDone == id then return end
	local ok, lines = pcall(SP.RecipeTooltipLines, id)
	if not ok or not lines then return end
	tt.ppRecipeDone = id
	tt:AddLine("|cff66bbffProfession Pathfinder|r")
	for _, l in ipairs(lines) do tt:AddLine(l, 1, 1, 1, true) end
	if tt.Show then tt:Show() end
end
SP.AddRecipeTooltip = AddToTooltip

local hooked = false
function SP.HookTooltips()
	if hooked then return end
	hooked = true
	for _, tt in ipairs({ GameTooltip, ItemRefTooltip }) do
		if tt and tt.HookScript then
			pcall(tt.HookScript, tt, "OnTooltipCleared", function(self) self.ppRecipeDone = nil end)
			pcall(tt.HookScript, tt, "OnHide", function(self) self.ppRecipeDone = nil end)
		end
	end
	if TooltipDataProcessor and TooltipDataProcessor.AddTooltipPostCall and Enum and Enum.TooltipDataType then
		TooltipDataProcessor.AddTooltipPostCall(Enum.TooltipDataType.Item, function(tt, data)
			if tt == GameTooltip or tt == ItemRefTooltip then pcall(AddToTooltip, tt, data) end
		end)
		return
	end
	for _, tt in ipairs({ GameTooltip, ItemRefTooltip }) do
		if tt and tt.HookScript then
			pcall(tt.HookScript, tt, "OnTooltipSetItem", function(self) pcall(AddToTooltip, self) end)
		end
	end
end

---------------------------------------------------------------------------
-- Recipes waiting for a character: recipe items any of your characters
-- holds that this one can use
---------------------------------------------------------------------------
-- { { item, holder = name or "you", spot = "bags" | "bank", state, req } }
function SP.WaitingRecipes(key, line)
	local target = SP.db and SP.db.chars and SP.db.chars[key]
	if not target then return {} end
	local isMe = key == SP.MyKey()
	local out, seen = {}, {}
	for _, e in ipairs(SP.CharList()) do
		for spot, items in pairs({ bags = e.c.recipeBags, bank = e.c.recipeBank }) do
			for item in pairs(items or {}) do
				local l, req, sids = SP.ItemRecipe(item)
				if l and (not line or l == line) and not seen[item] then
					local s = SP.RecipeStatus(target, isMe, l, req, sids)
					if s and (s.state == "now" or s.state == "later" or s.state == "rank") then
						seen[item] = true
						out[#out + 1] = { item = item, line = l, holder = (e.key == key) and "you" or (e.c.name or e.key),
							holderKey = e.key, spot = spot, state = s.state, req = req, gray = s.grey and s.skill >= s.grey }
					end
				end
			end
		end
	end
	table.sort(out, function(a, b)
		if (a.state == "now") ~= (b.state == "now") then return a.state == "now" end
		return (a.req or 0) < (b.req or 0)
	end)
	return out
end

-- Your other characters that hold an item (from what this addon saw)
function SP.SavedAltsWith(itemID)
	local out, me = {}, SP.MyKey()
	for key, c in pairs(SP.db and SP.db.chars or {}) do
		if key ~= me then
			local spot = (c.recipeBags and c.recipeBags[itemID] and "bags") or (c.recipeBank and c.recipeBank[itemID] and "bank")
			if spot then out[#out + 1] = { name = c.name or key, spot = spot } end
		end
	end
	return out
end

---------------------------------------------------------------------------
-- Another character's missing recipes (from what it knew last time)
---------------------------------------------------------------------------
function SP.CharMissing(key, line)
	local c = SP.db and SP.db.chars and SP.db.chars[key]
	local pname = SP.PROF_KEY[line]
	local p = c and c.profs and c.profs[pname]
	local learned = c and c.learned and c.learned[line]
	if not (p and learned) then return nil end
	local prof = { name = pname, label = p.label or pname, id = line, skill = p.skill or 0, max = p.max or 0 }
	return SP.MissingRecipes(prof, { learned = learned, specs = c.specs or {}, faction = c.faction, key = key }), prof
end

---------------------------------------------------------------------------
-- Events
---------------------------------------------------------------------------
local ev = CreateFrame("Frame")
local scanPending = false
local function ScanSoon()
	if scanPending then return end
	scanPending = true
	C_Timer.After(1, function()
		scanPending = false
		pcall(SP.SaveRecipeItems)
	end)
end
ev:SetScript("OnEvent", function(_, event)
	if event == "PLAYER_LOGIN" then
		SP.HookTooltips()
		C_Timer.After(3, ScanSoon)
	elseif event == "BANKFRAME_OPENED" then
		-- the bank is readable as soon as it opens: scan now (a quick visit
		-- counts too), and again a moment later in case it was still filling
		SP.bankOpen = true
		pcall(SP.SaveRecipeItems)
		ScanSoon()
	elseif event == "BANKFRAME_CLOSED" then
		SP.bankOpen = false
	else
		ScanSoon()
	end
end)
for _, e in ipairs({ "PLAYER_LOGIN", "BAG_UPDATE_DELAYED", "BANKFRAME_OPENED", "BANKFRAME_CLOSED", "PLAYERBANKSLOTS_CHANGED" }) do
	pcall(ev.RegisterEvent, ev, e)
end
