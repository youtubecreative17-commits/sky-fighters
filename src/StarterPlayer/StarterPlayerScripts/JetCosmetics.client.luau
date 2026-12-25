--!strict
-- Dresses the jets in what their pilots bought: skin, emblem, stickers, golden canopy, trail.
-- Everything is made by every client for itself, from the player attributes "Wear" .. slot.
-- The jet behind the start menu shows the look of this player. The jet in the hangar of the shop
-- also tries on what is not bought yet: its attributes "Try" .. slot; "ShowTrail" = flames at the nozzles.
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Catalog = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ShopCatalog"))
local Planes = require(ReplicatedStorage.Shared:WaitForChild("PlaneConfig"))
local pieces = ReplicatedStorage:WaitForChild("JetCosmetics") -- a folder in it = the pieces for that plane
local VictoryFx = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("VictoryFx") :: RemoteEvent
local player = Players.LocalPlayer

local FROM_BODY2 = CFrame.new(0, -2.875, -8.7) -- from the part Body2 to the middle of the jet
local GOLD_GLASS = Color3.fromRGB(255, 176, 32)
local TRAIL_SPEED = 90 -- studs/s, slower = no trail
local rgb = Color3.fromRGB
local STAR, FLAKE, ARC = "rbxassetid://102923626132393", "rbxassetid://74076533047795", "rbxassetid://110170209999514"
local BAND, RAINBOW = "rbxassetid://102641034413239", "rbxassetid://93751447860974"

type TrailLook = { Colors: { Color3 }, Texture: string, Size: number, Light: number, One: boolean?, Spark: string?, SparkSize: number?, SparkColor: Color3? }
local TRAILS: { [string]: TrailLook } = {
	-- the trail is hundreds of studs long, so the first colour is the one that is seen
	trail_inferno = { Colors = { rgb(255, 112, 20), rgb(236, 62, 10), rgb(170, 28, 12), rgb(70, 30, 26) }, Texture = BAND, Size = 1.6, Light = 0.25 },
	trail_frost = { Colors = { rgb(150, 220, 255), rgb(96, 190, 250), rgb(70, 150, 230) }, Texture = BAND, Size = 1.5, Light = 0.1, Spark = FLAKE, SparkSize = 1.8, SparkColor = rgb(235, 250, 255) },
	trail_cosmic = { Colors = { rgb(178, 92, 255), rgb(130, 58, 240), rgb(74, 34, 190) }, Texture = BAND, Size = 1.5, Light = 0.2, Spark = STAR, SparkSize = 1.8, SparkColor = rgb(244, 190, 255) },
	trail_golden = { Colors = { rgb(255, 196, 34), rgb(246, 166, 16), rgb(196, 116, 10) }, Texture = BAND, Size = 1.5, Light = 0.15, Spark = STAR, SparkSize = 1.7, SparkColor = rgb(255, 226, 120) },
	trail_ion = { Colors = { rgb(40, 190, 255), rgb(24, 120, 255), rgb(20, 60, 230) }, Texture = BAND, Size = 1.4, Light = 0.3, Spark = ARC, SparkSize = 3.4, SparkColor = rgb(170, 236, 255) },
	trail_prism = { Colors = { rgb(255, 255, 255), rgb(255, 255, 255) }, Texture = RAINBOW, Size = 2.6, Light = 0.2, One = true },
}

local function colors(list: { Color3 }): ColorSequence
	local keys = {}
	for i, c in list do
		keys[i] = ColorSequenceKeypoint.new((i - 1) / (#list - 1), c)
	end
	return ColorSequence.new(keys)
end

local function numbers(...: number): NumberSequence -- time, value, time, value ...
	local list, keys = { ... }, {}
	for i = 1, #list, 2 do
		table.insert(keys, NumberSequenceKeypoint.new(list[i], list[i + 1]))
	end
	return NumberSequence.new(keys)
end

-- one trail for each nozzle; a trail of the kind One goes from the middle
local function starts(look: TrailLook, plane: Planes.Plane): { Vector3 }
	local list = plane.Nozzles
	return if look.One then { Vector3.new(0, list[1].Y, list[1].Z) } else list
end

local function addTrail(body: BasePart, id: string, into: Folder, made: { Instance }, plane: Planes.Plane)
	local look = TRAILS[id]
	if not look then
		return
	end
	for _, at in starts(look, plane) do
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		a.Position, b.Position = at + Vector3.new(0, look.Size / 2, 0), at - Vector3.new(0, look.Size / 2, 0)
		a.Parent, b.Parent = body, body
		table.insert(made, a)
		table.insert(made, b)
		local trail = Instance.new("Trail")
		trail.Name = "Flight"
		trail.Attachment0, trail.Attachment1 = a, b
		trail.FaceCamera = true
		trail.Texture, trail.TextureMode = look.Texture, Enum.TextureMode.Stretch
		trail.Color = colors(look.Colors)
		trail.Lifetime = 1.7
		trail.MinLength = 2
		trail.LightEmission, trail.LightInfluence = look.Light, 0.2
		trail.Transparency = numbers(0, 0.15, 0.6, 0.45, 1, 1)
		trail.WidthScale = if look.One then numbers(0, 0.8, 1, 1.6) else numbers(0, 0.7, 0.3, 1.6, 1, 3)
		trail.Enabled = false
		trail.Parent = into
		if look.Spark then
			local fx = Instance.new("ParticleEmitter")
			fx.Name = "Flight"
			fx.Texture = look.Spark
			fx.Color = ColorSequence.new(look.SparkColor or Color3.new(1, 1, 1))
			fx.LightEmission, fx.LightInfluence = 0.3, 0
			fx.Size = numbers(0, (look.SparkSize or 1) * 0.6, 0.3, look.SparkSize or 1, 1, 0)
			fx.Transparency = numbers(0, 0, 0.7, 0.2, 1, 1)
			fx.Lifetime = NumberRange.new(0.7, 1.5)
			fx.Rate = 32
			fx.Speed, fx.Drag = NumberRange.new(6, 30), 1.5 -- wide, else they fly in bunches: one bunch a frame
			fx.SpreadAngle = Vector2.new(180, 180)
			fx.Rotation, fx.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-120, 120)
			fx.Enabled = false
			fx.Parent = a
			table.insert(made, fx)
		end
	end
end

-- a trail for a jet that stands: short flames behind the nozzles
local function addFlames(body2: BasePart, toMiddle: CFrame, id: string, into: Folder, made: { Instance }, plane: Planes.Plane)
	local look = TRAILS[id]
	if not look then
		return
	end
	for _, at in starts(look, plane) do
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		local y = at.Y + (if plane.Item then 0 else 0.4)
		a.CFrame = toMiddle * CFrame.new(at.X, y, at.Z + (if plane.Item then 0.3 else 2.6))
		b.CFrame = toMiddle * CFrame.new(at.X * 1.6, y, at.Z + 29)
		a.Parent, b.Parent = body2, body2
		table.insert(made, a)
		table.insert(made, b)
		local beam = Instance.new("Beam")
		beam.Attachment0, beam.Attachment1 = a, b
		beam.FaceCamera, beam.Segments = true, 6
		beam.Texture, beam.TextureMode = look.Texture, Enum.TextureMode.Stretch
		beam.Color = colors(look.Colors)
		beam.LightEmission, beam.LightInfluence = look.Light, 0
		beam.Transparency = numbers(0, 0.05, 0.5, 0.35, 1, 1)
		beam.Width0, beam.Width1 = look.Size * 0.9, look.Size * 2.6
		beam.Parent = into
		if look.Spark then
			local fx = Instance.new("ParticleEmitter")
			fx.Texture, fx.Color = look.Spark, ColorSequence.new(look.SparkColor or Color3.new(1, 1, 1))
			fx.LightEmission, fx.LightInfluence = 0.3, 0
			fx.Size = numbers(0, (look.SparkSize or 1) * 0.4, 0.4, (look.SparkSize or 1) * 0.8, 1, 0)
			fx.Lifetime, fx.Rate, fx.Speed = NumberRange.new(0.8, 1.4), 14, NumberRange.new(14, 24)
			fx.EmissionDirection, fx.SpreadAngle = Enum.NormalId.Back, Vector2.new(9, 9)
			fx.Rotation, fx.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-120, 120)
			fx.Parent = a
		end
	end
end

type Dressed = { key: string, wish: string, since: number, folder: Folder?, made: { Instance }, painted: { [BasePart]: { Usual: SurfaceAppearance?, New: SurfaceAppearance } }, old: { [BasePart]: { Color: Color3, Reflectance: number, Transparency: number, Material: Enum.Material } } }
local dressed: { [Instance]: Dressed } = {}

local function undress(state: Dressed)
	if state.folder then
		state.folder:Destroy()
		state.folder = nil
	end
	for _, o in state.made do
		o:Destroy()
	end
	table.clear(state.made)
	for part, look in state.old do
		part.Color, part.Reflectance, part.Transparency, part.Material = look.Color, look.Reflectance, look.Transparency, look.Material
	end
	table.clear(state.old)
	for part, look in state.painted do
		look.New:Destroy()
		if look.Usual and part:IsDescendantOf(game) then
			look.Usual.Parent = part
		end
	end
	table.clear(state.painted)
end

-- Colour, relief and gloss of a skin are one ready SurfaceAppearance: scripts may not set its pictures.
local function paint(state: Dressed, part: BasePart, look: SurfaceAppearance)
	local usual = part:FindFirstChildOfClass("SurfaceAppearance")
	if usual then
		usual.Parent = nil
	end
	local new = look:Clone()
	new.Parent = part
	state.painted[part] = { Usual = usual, New = new }
end

-- The pictures of a skin are big: they are downloaded while the hangar is open, by a tiny part inside the
-- jet for each skin. Until they are here the jet keeps its look (not longer than PATIENCE seconds).
local PATIENCE = 15
local function warm(jet: PVInstance, plane: Planes.Plane)
	if not plane.Skins or jet:FindFirstChild("Warm") then
		return
	end
	local shelf = pieces:WaitForChild(plane.Id)
	local folder = Instance.new("Folder")
	folder.Name = "Warm"
	for _, look in shelf:WaitForChild("Paint"):GetChildren() do
		local bit = (shelf:WaitForChild("Emblem") :: MeshPart):Clone()
		bit.Size, bit.CFrame, bit.Anchored = Vector3.one * 0.2, jet:GetPivot(), true
		look:Clone().Parent = bit
		bit.Parent = folder
	end
	folder.Parent = jet
end

local function dress(jet: Instance, visual: Instance, owner: Player)
	local wear: { [string]: Catalog.Item } = {}
	local count = 0 -- parts may arrive later than the jet
	for _, part in visual:GetChildren() do
		if part:IsA("BasePart") then
			count += 1
		end
	end
	local key = tostring(count)
	for _, slot in { "Skin", "Trail", "Emblem", "Sticker", "Canopy" } do
		local try = jet:GetAttribute("Try" .. slot)
		local item = if typeof(try) == "string" then Catalog.Items[try] else Catalog.Wears(owner, slot)
		if item then
			wear[slot] = item
			key ..= item.Id
		end
	end
	local flames = jet:GetAttribute("ShowTrail") == true
	if flames then
		key ..= "flames"
	end
	local state = dressed[jet]
	if state and state.key == key then
		return
	end
	local plane = Planes.Kind(jet)
	local picture = if wear.Skin and plane.Skins then plane.Skins[wear.Skin.Id] else nil
	if state and picture then
		if state.wish ~= key then
			state.wish, state.since = key, os.clock()
		end
		if ContentProvider:GetAssetFetchStatus(picture) ~= Enum.AssetFetchStatus.Success and os.clock() - state.since < PATIENCE then
			return
		end
	end
	-- the part everything is measured from, and the way from it to the middle of the jet
	local body2 = visual:FindFirstChild(if plane.Item then "Body" else "Body2") :: BasePart?
	if not body2 then
		return
	end
	local toMiddle = if plane.Item then body2:GetAttribute("ToMiddle") :: CFrame else FROM_BODY2
	if not state then
		state = { key = "", wish = "", since = 0, folder = nil, made = {}, painted = {}, old = {} }
		dressed[jet] = state
	end
	undress(state)
	state.key = key
	if next(wear) == nil then
		return
	end

	local main = if jet:IsA("Model") and jet.PrimaryPart then jet.PrimaryPart :: BasePart else body2
	local middle = body2.CFrame * toMiddle
	local shelf = if plane.Item then pieces:WaitForChild(plane.Id) else pieces
	local folder = Instance.new("Folder")
	folder.Name = "Cosmetics"
	state.folder = folder
	local function add(name: string): MeshPart
		local piece = (shelf:WaitForChild(name) :: MeshPart):Clone()
		piece.CFrame = middle * (piece:GetAttribute("Offset") :: CFrame)
		piece.Anchored = main.Anchored
		if not main.Anchored then
			local weld = Instance.new("WeldConstraint")
			weld.Part0, weld.Part1 = main, piece
			weld.Parent = piece
		end
		piece.Parent = folder
		return piece
	end
	local function change(part: BasePart): BasePart
		if not state.old[part] then
			state.old[part] = { Color = part.Color, Reflectance = part.Reflectance, Transparency = part.Transparency, Material = part.Material }
		end
		return part
	end

	local skin = wear.Skin
	if plane.Skins then -- painted on its own parts
		local look: SurfaceAppearance? = nil
		if skin and plane.Skins[skin.Id] then
			look = shelf:WaitForChild("Paint"):WaitForChild(skin.Id) :: SurfaceAppearance
		else
			skin = nil
		end
		local mark = if plane.Mark then plane.Mark[if skin then skin.Id else "usual"] else nil
		for _, part in visual:GetChildren() do
			if look and part:IsA("MeshPart") and part:GetAttribute("Paint") then
				paint(state, part, look)
			elseif part:IsA("BasePart") and part.Name == "Falcon" then
				change(part).Transparency = if mark and not wear.Emblem then 0 else 1
				part.Color = mark or part.Color
			end
		end
	elseif skin and not skin.Texture then
		skin = nil -- a skin of another plane
	end
	if skin and (skin.Texture or plane.Skins) then
		if skin.Texture and not plane.Skins then
			add("Skin").TextureID = skin.Texture
		end
		for name, color in skin.Glow or {} do
			add(name).Color = color
		end
	end
	for _, part in visual:GetChildren() do
		if not part:IsA("BasePart") or part:GetAttribute("GearPart") then
			continue
		elseif skin and not plane.Skins and part.Name == "Paint" then -- the usual grey of the first plane
			change(part).Transparency = 1
		elseif skin and skin.Dark and part.Name == "Dark" then
			change(part).Color = skin.Dark
		elseif wear.Canopy and part.Name == "Glass" then
			change(part).Color = GOLD_GLASS
			part.Material, part.Reflectance = Enum.Material.SmoothPlastic, 0.35
		end
	end
	-- a little transparent: only then the clear places of the picture are clear
	if wear.Emblem then
		local piece = add("Emblem")
		piece.TextureID, piece.Transparency = wear.Emblem.Image, 0.02
	end
	if wear.Sticker then
		for _, side in { "StickerA", "StickerB" } do
			local piece = add(side)
			piece.TextureID, piece.Transparency = if side == "StickerA" and wear.Sticker.TextureA then wear.Sticker.TextureA else wear.Sticker.Image, 0.02
		end
	end
	if wear.Trail and main ~= body2 then
		addTrail(main, wear.Trail.Id, folder, state.made, plane)
	elseif wear.Trail and flames then
		addFlames(body2, toMiddle, wear.Trail.Id, folder, state.made, plane)
	end
	folder.Parent = jet
end

-- ===== the victory effect: a golden burst that is seen from far away =====
VictoryFx.OnClientEvent:Connect(function(at: Vector3)
	local camera = workspace.CurrentCamera
	if typeof(at) ~= "Vector3" or not camera then
		return
	end
	local far = math.clamp((camera.CFrame.Position - at).Magnitude / 700, 1, 4)
	local holder = Instance.new("Part")
	holder.Name = "VictoryFx"
	holder.Anchored, holder.CanCollide, holder.CanQuery, holder.CanTouch, holder.CastShadow = true, false, false, false, false
	holder.Shape, holder.Material, holder.Color = Enum.PartType.Ball, Enum.Material.Neon, rgb(255, 170, 30)
	holder.Size, holder.Position = Vector3.one * 8, at
	local function emitter(texture: string, color: ColorSequence, size: number, speed: number, life: number, drag: number): ParticleEmitter
		local fx = Instance.new("ParticleEmitter")
		fx.Texture, fx.Color, fx.LightEmission, fx.LightInfluence = texture, color, 0.25, 0
		fx.Size = numbers(0, size * far * 0.4, 0.2, size * far, 1, 0)
		fx.Transparency = numbers(0, 0, 0.6, 0.1, 1, 1)
		fx.Lifetime, fx.Speed, fx.Drag = NumberRange.new(life * 0.6, life), NumberRange.new(speed * far * 0.4, speed * far), drag
		fx.SpreadAngle, fx.Rotation, fx.RotSpeed = Vector2.new(180, 180), NumberRange.new(0, 360), NumberRange.new(-90, 90)
		fx.Acceleration, fx.Rate, fx.Enabled = Vector3.new(0, -14, 0), 0, false
		fx.Parent = holder
		return fx
	end
	local gold = ColorSequence.new(rgb(255, 216, 90), rgb(255, 150, 16))
	local stars = emitter(STAR, gold, 10, 200, 2.6, 1.6)
	local glow = emitter("rbxasset://textures/particles/smoke_main.dds", ColorSequence.new(rgb(255, 176, 40), rgb(206, 84, 6)), 30, 70, 1.6, 2)
	holder.Parent = workspace
	stars:Emit(70)
	glow:Emit(24)
	TweenService:Create(holder, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = Vector3.one * 70 * far, Transparency = 1 }):Play()
	task.delay(3, holder.Destroy, holder)
end)

-- ===== the loop =====
local function fly(jet: Instance, on: boolean)
	local state = dressed[jet]
	if not state or not state.folder then
		return
	end
	for _, list in { state.folder:GetChildren(), state.made } do
		for _, o in list do
			if o.Name == "Flight" and (o :: any).Enabled ~= on then
				(o :: any).Enabled = on
			end
		end
	end
end

-- behind the start menu stands the plane the player flies
local guest: Model? = nil
local hiding = false
local function menuJet(jet: Model): Model
	local plane = Planes.Of(player)
	if guest and (guest:GetAttribute("Plane") ~= plane.Id or not guest.Parent) then
		guest:Destroy()
		guest = nil
	end
	if plane.Item and not guest then
		local new = ReplicatedStorage:WaitForChild("Hangar"):WaitForChild(plane.Model):Clone() :: Model
		new.Name = "MenuPlane"
		new:PivotTo(jet:GetPivot())
		new.Parent = workspace
		guest = new
	end
	if guest or hiding then
		hiding = guest ~= nil
		local hide = if guest then 1 else 0
		for _, d in jet:GetDescendants() do -- its parts may arrive later
			if d:IsA("BasePart") and d.LocalTransparencyModifier ~= hide then
				d.LocalTransparencyModifier = hide
			end
		end
	end
	return guest or jet
end

while true do
	for _, name in { "Jets", "ParkedJets" } do
		local folder = workspace:FindFirstChild(name)
		for _, jet in if folder then folder:GetChildren() else {} do
			local id, visual = jet:GetAttribute("OwnerUserId"), jet:FindFirstChild("Visual")
			local owner = if typeof(id) == "number" then Players:GetPlayerByUserId(id) else nil
			if owner and visual and jet:IsA("Model") and jet.PrimaryPart then
				dress(jet, visual, owner)
				fly(jet, name == "Jets" and jet.PrimaryPart.AssemblyLinearVelocity.Magnitude > TRAIL_SPEED and not jet:GetAttribute("Sinking"))
			end
		end
	end
	local world = workspace:FindFirstChild("World")
	local airport = world and world:FindFirstChild("Airport")
	local stand = airport and airport:FindFirstChild("ParkedJets")
	for _, jet in if stand then stand:GetChildren() else {} do
		if jet:GetAttribute("MenuJet") and jet:IsA("Model") then -- the one in the middle of the start menu
			local other = menuJet(jet)
			dress(other, other, player)
		end
	end
	local room = workspace:FindFirstChild("HangarRoom")
	for _, plane in Planes.Planes do
		local mine = room and room:FindFirstChild(plane.Model)
		if mine then
			dress(mine, mine, player)
			if mine:IsA("PVInstance") then
				warm(mine, plane)
			end
		end
	end
	for jet in dressed do
		if not jet:IsDescendantOf(workspace) then
			undress(dressed[jet]) -- the jet of the hangar comes back
			dressed[jet] = nil
		end
	end
	task.wait(0.2)
end
