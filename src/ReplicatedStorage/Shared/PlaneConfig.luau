--!strict
-- The planes a player can fly. Which one: the player attribute "WearPlane" = the id of the thing in
-- ShopCatalog (nil = the first plane). Rockets, Bombs and Rail1.. (where the rockets leave) are
-- attributes of the template in ServerStorage, also Pylon1.. (where the bombs leave); the price is in ShopCatalog.
-- Model = ReplicatedStorage.Hangar.<Model>, its attributes Rockets, Bombs, Health are shown in the hangar.
local PlaneConfig = {}

export type Plane = {
	Id: string, Item: string?, -- Item: the thing in ShopCatalog, the first plane has none
	Title: string, Text: string, Template: string, Model: string,
	Nozzles: { Vector3 }, -- where the trails begin, studs from the middle of the jet
	Pins: { [string]: Vector3 }, -- the parts to tap in the hangar
	-- Skins: ShopCatalog id -> its colour picture, the same as in
	-- ReplicatedStorage.JetCosmetics.<Id>.Paint.<ShopCatalog id>, where scripts may not read it.
	-- The usual grey is on the parts of the models.
	Skins: { [string]: string },
	Mark: { [string]: Color3 }?, -- colour of the falcon on the fin; a skin that is not here has none
	Cards: { [string]: number }?, CardImage: string?, -- pictures for the shop: cells of 256 x 128, two in a row
	EmblemText: string?,
}

local function hex(s: string): Color3
	return Color3.fromHex(s)
end

PlaneConfig.First = "F18"
PlaneConfig.Planes = {
	F18 = {
		Id = "F18", Title = "F/A-18", Text = "Твой первый истребитель", Template = "JetTemplate", Model = "F18",
		Nozzles = { Vector3.new(-1.16, -1.03, 15), Vector3.new(1.16, -1.03, 15) },
		Pins = {
			Sticker = Vector3.new(-0.8, -0.8, -10.6), Skin = Vector3.new(-5, -0.4, 3), Canopy = Vector3.new(0, 2.1, -6),
			Emblem = Vector3.new(-3, 1.8, 9.6), Trail = Vector3.new(-1.2, -0.8, 14.6),
		},
		Skins = {
			skin_crimson = "rbxassetid://130824272654421", skin_arctic = "rbxassetid://89642022118972", skin_neon = "rbxassetid://88226061415432",
			skin_tiger = "rbxassetid://104812373223316", skin_storm = "rbxassetid://88438550938260", skin_shark = "rbxassetid://85424146460952",
		},
		CardImage = "rbxassetid://117784924127681",
		Cards = { skin_crimson = 0, skin_arctic = 1, skin_neon = 2, skin_tiger = 3, skin_storm = 4, skin_shark = 5, canopy_gold = 6 },
	},
	F16 = {
		Id = "F16", Item = "plane_f16", Title = "F-16", Text = "Лёгкий истребитель с одним мотором", Template = "JetTemplate_F16", Model = "F16",
		Nozzles = { Vector3.new(0, -0.93, 12.6) },
		Pins = {
			Sticker = Vector3.new(-0.9, -0.9, -7.6), Skin = Vector3.new(-3, 0, 1), Canopy = Vector3.new(0, 1.4, -5),
			Emblem = Vector3.new(-0.2, 3, 9.7), Trail = Vector3.new(-0.9, -0.5, 12.2),
		},
		Skins = {
			skin_crimson = "rbxassetid://133673996745725", skin_arctic = "rbxassetid://79889247672640", skin_neon = "rbxassetid://118719086926029",
			skin_tiger = "rbxassetid://89332246677714", skin_storm = "rbxassetid://92144266403382", skin_shark = "rbxassetid://111838432225125",
			skin_desert = "rbxassetid://134954635660077", skin_digital = "rbxassetid://75175724687530", skin_blackout = "rbxassetid://135613906877085",
		},
		Mark = {
			skin_desert = hex("40301f"), skin_digital = hex("1f262e"), skin_blackout = hex("8a9097"),
			skin_arctic = hex("1d3a47"), skin_neon = hex("22e6e0"), skin_shark = hex("262e35"),
		},
		CardImage = "rbxassetid://134765815238743",
		Cards = {
			skin_crimson = 0, skin_arctic = 1, skin_neon = 2, skin_tiger = 3, skin_storm = 4, skin_shark = 5, skin_desert = 6, skin_digital = 7, skin_blackout = 8, plane_f16 = 9,
		},
		EmblemText = "На киле с двух сторон",
	},
	A10 = {
		Id = "A10", Item = "plane_a10", Title = "A-10", Text = "Штурмовик с большой пушкой", Template = "JetTemplate_A10", Model = "A10",
		Nozzles = { Vector3.new(-2.6, 0.7, 9.7), Vector3.new(2.6, 0.7, 9.7) },
		Pins = {
			Sticker = Vector3.new(-1, -1.2, -10.4), Skin = Vector3.new(-8, -1, 0), Canopy = Vector3.new(0, 1.9, -8),
			Emblem = Vector3.new(-4, 0.8, 5.8), Trail = Vector3.new(-2.6, 0.7, 9.6),
		},
		Skins = {}, -- none yet: the hangar says so
		CardImage = "rbxassetid://122863928743474",
		Cards = { plane_a10 = 0, canopy_gold = 1 },
		EmblemText = "На двигателях с двух сторон",
	},
	F14 = {
		Id = "F14", Item = "plane_f14", Title = "F-14", Text = "Перехватчик, складывает крылья на скорости", Template = "JetTemplate_F14", Model = "F14",
		Nozzles = { Vector3.new(-2.39, -1, 13.2), Vector3.new(2.39, -1, 13.2) },
		Pins = {
			Sticker = Vector3.new(-1.1, -0.4, -11.6), Skin = Vector3.new(-9, 0, 2.5), Canopy = Vector3.new(0, 2.1, -9.5),
			Emblem = Vector3.new(-2.7, 1.9, 10.2), Trail = Vector3.new(-2.39, -1, 13),
		},
		Skins = {}, -- none yet: the hangar says so
		CardImage = "rbxassetid://136477631606150",
		Cards = { plane_f14 = 0, canopy_gold = 1 },
		EmblemText = "На килях с двух сторон",
	},
	SU57 = {
		Id = "SU57", Item = "plane_su57", Title = "Су-57", Text = "Ракеты спрятаны внутри", Template = "JetTemplate_SU57", Model = "SU57",
		Nozzles = { Vector3.new(-2.62, -0.69, 13.6), Vector3.new(2.62, -0.69, 13.6) },
		Pins = {
			Sticker = Vector3.new(-1.1, -0.5, -14), Skin = Vector3.new(-8, -0.4, 2), Canopy = Vector3.new(0, 1.5, -10.5),
			Emblem = Vector3.new(-5.6, 3.4, 11.4), Trail = Vector3.new(-2.62, -0.69, 13),
		},
		Skins = {}, -- none yet: the hangar says so
		CardImage = "rbxassetid://82208471167218",
		Cards = { plane_su57 = 0, canopy_gold = 1 },
		EmblemText = "На килях с двух сторон",
	},
} :: { [string]: Plane }

function PlaneConfig.Of(player: Player): Plane
	local item = player:GetAttribute("WearPlane")
	for _, plane in PlaneConfig.Planes do
		if item and plane.Item == item then
			return plane
		end
	end
	return PlaneConfig.Planes[PlaneConfig.First]
end

-- the plane of a jet in the world (its attribute "Plane")
function PlaneConfig.Kind(jet: Instance): Plane
	local id = jet:GetAttribute("Plane")
	return PlaneConfig.Planes[if typeof(id) == "string" then id else PlaneConfig.First] or PlaneConfig.Planes[PlaneConfig.First]
end

return PlaneConfig
