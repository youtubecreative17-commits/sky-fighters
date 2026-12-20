-- Edit-time: makes the built world cheaper to draw. Run again after any builder:
-- require(game.ServerStorage.MapTools.Optimizer:Clone()).Apply()      undo: .Revert()
-- 1) small things get the tag NearDetail and the attribute Near (studs): the client script
--    DetailLOD draws them only that close; 2) only big shapes cast shadows;
-- 3) parts nobody can hit do not send touch events. Original values stay in attributes.
local CollectionService = game:GetService("CollectionService")
local O = {}

-- whole models (Port and Airport)
local MODEL = {
	Fence = 1000, Barrel = 700, Crate = 800, DW = 500, DL = 700, FK = 900, RS = 1400, TR = 1500, TS = 1500, TU = 1500,
	Truck = 1200, Jeep = 1000, Tug = 1000, Tanker = 1300, Lamp = 1300, LP = 2400, Windsock = 1600, Flag = 1600, Barrier = 1200, BY = 2200, LA = 2200, PR = 2200,
}
-- loose parts
local PART = { Edge = 1500, Line = 1500, Rail = 1500, Post = 1000, RailLine = 1400, Lane = 1500, Patch = 1600, Pile = 1800 }
-- fine parts of the airbase models
local FINE = { Metal = true, Dark = true, Yellow = true, Red = true, Gear = true, White = true, Glass = true }
local TINY = { SteelD = true, Glass = true, Dark = true, Metal = true, Rubber = true } -- rails, windows, hatches
local SHIPS = { DD = true, CS = true, TK = true, TB = true, PB = true }
local NO_SHADOW_MODEL = { Fence = true, Barrel = true, Crate = true, DW = true, DL = true, Barrier = true, Flag = true, Lamp = true, Windsock = true, BY = true, WE = true, LP = true }
local NO_SHADOW_PART = { Glass = true, Dark = true, Metal = true, Red = true, Rubber = true }

local function near(p, distance)
	p:SetAttribute("Near", distance)
	CollectionService:AddTag(p, "NearDetail")
end
local function shadowOff(p)
	if p.CastShadow then
		p:SetAttribute("HadShadow", true)
		p.CastShadow = false
	end
end

function O.Revert()
	for _, p in CollectionService:GetTagged("NearDetail") do
		CollectionService:RemoveTag(p, "NearDetail")
		p:SetAttribute("Near", nil)
	end
	for _, p in workspace.World:GetDescendants() do
		if p:IsA("BasePart") then
			if p:GetAttribute("HadShadow") then
				p.CastShadow = true
				p:SetAttribute("HadShadow", nil)
			end
			if p:GetAttribute("HadTouch") then
				p.CanTouch = true
				p:SetAttribute("HadTouch", nil)
			end
		end
	end
end

function O.Apply()
	O.Revert()
	local world = workspace.World
	local count = { near = 0, shadow = 0, touch = 0 }
	local function model(m, area)
		local parts, biggest, volume = {}, nil, 0
		for _, p in m:GetChildren() do
			if p:IsA("BasePart") and p.Transparency < 1 then
				table.insert(parts, p)
				local v = p.Size.X * p.Size.Y * p.Size.Z
				if v > volume then
					biggest, volume = p, v
				end
			end
		end
		local small = m:GetExtentsSize().Magnitude < 75
		for _, p in parts do
			-- distance
			local d = MODEL[m.Name]
			if not d then
				if area == "Port" and m.Name == "WE" then
					d = if p.Name == "Conc" or p.Name == "ConcD" then nil else 900
				elseif m.Name == "Fighter" then
					d = if p.Name:sub(1, 4) == "Body" then 3000 else 1200
				elseif area == "Port" and not p.CastShadow and p.Name:sub(1, 5) ~= "Light" and #m.Name == 2 then
					d = if TINY[p.Name] then (if SHIPS[m.Name] then 1100 else 1000) elseif SHIPS[m.Name] then 2000 else 1300
				elseif area == "Airport" and FINE[p.Name] and not m:HasTag("SpinningRadar") and m.Name ~= "Radome" and m.Name ~= "FuelTank" then
					d = 1300
				end
			end
			if d then
				near(p, d)
			end
			-- shadow
			if NO_SHADOW_MODEL[m.Name] or (small and p ~= biggest) or NO_SHADOW_PART[p.Name] then
				shadowOff(p)
			end
		end
	end
	for _, area in { "Port", "Airport" } do
		for _, g in world[area]:GetChildren() do
			for _, c in g:GetChildren() do
				if c:IsA("Model") then
					model(c, area)
				elseif c:IsA("BasePart") then
					if area == "Port" and PART[c.Name] then
						near(c, PART[c.Name])
					end
					if c.Name:find("Trunk") then
						shadowOff(c)
					end
					if c.Name:find("Trunk") or c.Name:find("Canopy") or c.Name:find("Needles") or c.Name:find("Palm_") then
						near(c, 2600)
					end
				end
			end
		end
	end
	local carrier = world.AircraftCarrier
	for _, p in carrier.Details:GetChildren() do
		if p:IsA("BasePart") then
			near(p, 2600)
		end
	end
	for _, m in carrier.DeckProps:GetChildren() do
		if m:IsA("Model") then
			model(m, "Carrier")
		end
	end
	for _, p in world:GetDescendants() do
		if p:IsA("BasePart") then
			-- joined and light meshes (LiteBuilder) know their own distance
			local lite = p:GetAttribute("LiteNear")
			if lite then
				near(p, lite)
			end
			if not p.CanCollide and p.CanTouch then
				p:SetAttribute("HadTouch", true)
				p.CanTouch = false
				count.touch += 1
			end
			if p:GetAttribute("HadShadow") then
				count.shadow += 1
			end
			if p:HasTag("NearDetail") then
				count.near += 1
			end
		end
	end
	return count
end

return O
