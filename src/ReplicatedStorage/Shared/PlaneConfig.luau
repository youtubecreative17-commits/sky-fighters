--!strict
-- The planes a player can fly. Which one: the player attribute "WearPlane" = the id of the thing in
-- ShopCatalog (nil = the first plane). Rockets, Bombs and Rail1.. (where the rockets leave) are
-- attributes of the template in ServerStorage; the price is in ShopCatalog.
-- Model = ReplicatedStorage.Hangar.<Model>, its attributes Rockets, Bombs, Health are shown in the hangar.
local PlaneConfig = {}

export type Plane = {
	Id: string, Item: string?, Title: string, Text: string, Template: string, Model: string,
	Nozzles: { Vector3 }, -- where the trails begin, studs from the middle of the jet
	Pins: { [string]: Vector3 }?, -- the parts to tap in the hangar
	Skin: string?, -- picture of the usual look, for planes that are painted by a picture
	Skins: { [string]: string }?, -- ShopCatalog id -> picture for this plane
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
		Nozzles = { Vector3.new(-1.2, 0, 15), Vector3.new(1.2, 0, 15) },
	},
	F16 = {
		Id = "F16", Item = "plane_f16", Title = "F-16", Text = "Лёгкий истребитель с одним мотором", Template = "JetTemplate_F16", Model = "F16",
		Nozzles = { Vector3.new(0, -0.93, 12.6) },
		Pins = {
			Sticker = Vector3.new(-0.9, -0.9, -7.6), Skin = Vector3.new(-3, 0, 1), Canopy = Vector3.new(0, 1.4, -5),
			Emblem = Vector3.new(-0.2, 3, 9.7), Trail = Vector3.new(-0.9, -0.5, 12.2),
		},
		Skin = "rbxassetid://118593222571956",
		Skins = {
			skin_crimson = "rbxassetid://86226539028886", skin_arctic = "rbxassetid://101044837077383", skin_neon = "rbxassetid://86904846102468",
			skin_tiger = "rbxassetid://107996791234106", skin_storm = "rbxassetid://110959282908653", skin_shark = "rbxassetid://140105789986744",
			skin_desert = "rbxassetid://82032443217480", skin_digital = "rbxassetid://110500206609461", skin_blackout = "rbxassetid://116291108535988",
		},
		Mark = {
			usual = hex("2b323b"), skin_desert = hex("40301f"), skin_digital = hex("1f262e"), skin_blackout = hex("8a9097"),
			skin_arctic = hex("1d3a47"), skin_neon = hex("22e6e0"), skin_shark = hex("262e35"),
		},
		CardImage = "rbxassetid://116841230642259",
		Cards = {
			skin_crimson = 0, skin_arctic = 1, skin_neon = 2, skin_tiger = 3, skin_storm = 4, skin_shark = 5, skin_desert = 6, skin_digital = 7, skin_blackout = 8, plane_f16 = 9,
		},
		EmblemText = "На киле с двух сторон",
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

-- the plane of a jet in the world (its attribute "Plane", the first plane has none)
function PlaneConfig.Kind(jet: Instance): Plane
	local id = jet:GetAttribute("Plane")
	return PlaneConfig.Planes[if typeof(id) == "string" then id else PlaneConfig.First] or PlaneConfig.Planes[PlaneConfig.First]
end

return PlaneConfig
