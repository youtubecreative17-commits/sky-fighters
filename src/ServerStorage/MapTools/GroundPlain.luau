--!strict
-- The look of the ground without own pictures. Phones often do not get the TexturePack of a
-- MaterialVariant and show pale, almost white ground. The built-in Roblox materials are part
-- of the app itself, so with them the ground has its colour and grain on every device.
--   Apply()  own pictures off, built-in Grass / LeafyGrass / Ground / Rock with a tint per slot
--   Rocks()  the same for the loose rock parts, RocksBack() undoes it
--   Revert() own pictures back on (NaturePaint.Slots() then sets its own tints again)
local GroundPlain = {}

type Slot = { base: Enum.Material, variant: string, color: Color3 }

-- color = the average colour that this ground has with its own pictures on
local SLOTS: { [number]: Slot } = {
	[23] = { base = Enum.Material.Rock, variant = "SF_Cliff", color = Color3.fromRGB(137, 126, 106) },
	[24] = { base = Enum.Material.Rock, variant = "SF_Cliff", color = Color3.fromRGB(108, 99, 84) },
	[25] = { base = Enum.Material.Ground, variant = "SF_Scree", color = Color3.fromRGB(120, 108, 88) },
	[26] = { base = Enum.Material.Grass, variant = "SF_Meadow", color = Color3.fromRGB(79, 93, 45) },
	[27] = { base = Enum.Material.Grass, variant = "SF_Meadow", color = Color3.fromRGB(97, 99, 45) },
	[28] = { base = Enum.Material.Grass, variant = "SF_Meadow", color = Color3.fromRGB(62, 83, 37) },
	[29] = { base = Enum.Material.LeafyGrass, variant = "SF_ForestFloor", color = Color3.fromRGB(66, 76, 28) },
	[30] = { base = Enum.Material.Grass, variant = "SF_Meadow", color = Color3.fromRGB(73, 90, 40) },
	[31] = { base = Enum.Material.LeafyGrass, variant = "SF_ForestFloor", color = Color3.fromRGB(55, 64, 23) },
}
local ROCK_VARIANT = "SF_Cliff"
local ROCK_SHADE = 0.655 -- average brightness of the SF_Cliff picture, now part of the colour
local PAUSE = 0.5 -- a changed slot redraws the whole terrain: one at a time

GroundPlain.Slots = SLOTS

function GroundPlain.Apply(only: number?)
	for index, slot in SLOTS do
		if only == nil or only == index then
			workspace.Terrain:SetMaterialSlot(index, slot.base, "", slot.color)
			task.wait(PAUSE)
		end
	end
end

function GroundPlain.Revert()
	for index, slot in SLOTS do
		workspace.Terrain:SetMaterialSlot(index, slot.base, slot.variant, slot.color)
		task.wait(PAUSE)
	end
end

function GroundPlain.Rocks(root: Instance): number
	local count = 0
	for _, part in root:GetDescendants() do
		if part:IsA("BasePart") and part.MaterialVariant == ROCK_VARIANT then
			local old = part.Color
			part:SetAttribute("OwnVariant", ROCK_VARIANT)
			part:SetAttribute("OwnColor", old)
			part.MaterialVariant = ""
			part.Color = Color3.new(old.R * ROCK_SHADE, old.G * ROCK_SHADE, old.B * ROCK_SHADE)
			count += 1
			if count % 200 == 0 then
				task.wait()
			end
		end
	end
	return count
end

function GroundPlain.RocksBack(root: Instance)
	for _, part in root:GetDescendants() do
		local color = part:GetAttribute("OwnColor")
		if part:IsA("BasePart") and typeof(color) == "Color3" then
			part.MaterialVariant = part:GetAttribute("OwnVariant") :: string
			part.Color = color
			part:SetAttribute("OwnVariant", nil)
			part:SetAttribute("OwnColor", nil)
		end
	end
end

return GroundPlain
