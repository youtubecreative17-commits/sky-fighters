--!strict
-- The map of objectives: pictures of the island and the list of everything that can be destroyed.
-- The pictures are real photos of the place taken from above. After moving or adding an
-- objective, rebuild Targets (see /src/tools/gen_map_config.lua in the repository) and retake the picture.
local M = {}

-- the whole picture: 3 x 3 tiles, north (-Z) is up
M.X0, M.Z0, M.Width, M.Height = -6016, -6000, 13440, 12000
M.Tiles = {
	{ 122759845463649, 121867634162166, 95157981730606 },
	{ 84120969675228, 136118863911507, 89156734307626 },
	{ 120823421887563, 89682023781119, 107860872031786 },
}
M.Sea = Color3.fromRGB(20, 72, 124)

-- one small square picture for the round map in flight
M.Round = { Image = 135391422123169, X0 = -10016, Z0 = -10720, StudsPerPixel = 21440 / 1024 }

M.Icons = 107915733888757 -- 8 x 4 cells
M.IconCell = 128
M.IconNames = {
	"jet", "fuel", "hangar", "radar", "store", "tower", "bunker", "crate",
	"truck", "aa", "hq", "factory", "power", "drop", "armor", "barracks",
	"heli", "antenna", "container", "crane", "ship", "rig", "city", "refinery",
	"me", "arrow", "close", "coin", "plus", "minus", "ring", "wreck",
}
M.Photos = 131545062735456 -- 4 x 3 cells, 256 x 160 each

export type Group = { Id: string, Title: string, Icon: string, Photo: number, Detail: number, Rect: { number } }
-- Rect: x0, z0, x1, z1 of the close picture in the world
M.Groups = {
	{ Id = "air", Title = "Вражеская авиабаза", Icon = "jet", Photo = 0, Detail = 109852143869515, Rect = { 2073.5, -3255, 3053.5, -2675 } },
	{ Id = "base", Title = "Военная база", Icon = "hq", Photo = 1, Detail = 73084444396275, Rect = { 5860.4, -484.8, 6539.6, 94.7 } },
	{ Id = "fac", Title = "Военный завод", Icon = "factory", Photo = 2, Detail = 88704923545464, Rect = { -280, -5095.4, 590, -4362.2 } },
	{ Id = "ammo", Title = "Склад боеприпасов", Icon = "bunker", Photo = 3, Detail = 86930252632101, Rect = { -5125.4, -442.1, -4635.4, -20 } },
	{ Id = "fuel", Title = "Топливная станция", Icon = "fuel", Photo = 4, Detail = 72379089717237, Rect = { -190, -1915, 190, -1585 } },
	{ Id = "port", Title = "Порт", Icon = "ship", Photo = 5, Detail = 78300062110731, Rect = { 5470.4, 544.6, 6109.6, 1059.7 } },
	{ Id = "city", Title = "Город", Icon = "city", Photo = 6, Detail = 100467055799382, Rect = { 2479, -2248, 3699, -1020 } },
	{ Id = "ref", Title = "Нефтезавод", Icon = "refinery", Photo = 7, Detail = 91994157157488, Rect = { 1714.8, -2280, 2225.8, -1980 } },
	{ Id = "power", Title = "Электростанция", Icon = "power", Photo = 8, Detail = 74906168645746, Rect = { -435.2, -2255, -45.2, -1955 } },
	{ Id = "radar", Title = "Радарная станция", Icon = "radar", Photo = 9, Detail = 137950248045169, Rect = { -4225.8, -500, -4005.8, -260 } },
	{ Id = "rig", Title = "Морская платформа", Icon = "rig", Photo = 10, Detail = 83256768604566, Rect = { 4570.1, 2559.8, 4890.2, 2860.1 } },
} :: { Group }

-- own places
M.Places = {
	{ Title = "Наш аэродром", X = -1499, Z = 2693 },
	{ Title = "Авианосец", X = 2000, Z = 2048 },
}

function M.Icon(name: string): Vector2
	local at = (table.find(M.IconNames, name) or 8) - 1
	return Vector2.new(at % 8, at // 8) * M.IconCell
end

-- group ("post" = stands alone), name in World.Targets, title, icon, coins, x, y of the top, z
