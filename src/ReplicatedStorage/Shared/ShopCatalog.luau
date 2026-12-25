--!strict
-- Everything for the jet the hangar sells besides the upgrades (UpgradeConfig). What a player has and wears is
-- in the player attributes "Own_" .. Id and "Wear" .. Slot (set by the server).
local ShopCatalog = {}

export type Item = {
	Id: string, Slot: string, Title: string, Text: string, Short: string?, -- Short: for a small card
	Price: number, -- a bundle: Price 0, see BundlePrice
	Image: string, Cell: number?, -- Cell: place in a sheet of 512 x 256 pictures, two in a row
	Texture: string?, TextureA: string?, -- TextureA: for the other side, where a picture may not be mirrored
	Glow: { [string]: Color3 }?, Dark: Color3?, Parts: { string }?,
	Only: string?, -- only for this plane (PlaneConfig); its pictures are there
}

local SKINS, TRAILS, SETS = "rbxassetid://111682460854004", "rbxassetid://102780590303115", "rbxassetid://76474472964853"
local rgb = Color3.fromRGB
ShopCatalog.Discount = 0.25 -- bundles

ShopCatalog.Tabs = {
	{
		Id = "Skin", Title = "Скины", Items = {
			{ Id = "skin_crimson", Slot = "Skin", Title = "Багровый фантом", Short = "Багровый", Text = "Графит и красные светящиеся разрезы", Price = 25000, Image = SKINS, Cell = 0, Texture = "rbxassetid://90405077235213", Dark = rgb(20, 21, 23), Glow = { Glow_crimson = rgb(255, 43, 48) } },
			{ Id = "skin_arctic", Slot = "Skin", Title = "Арктический фантом", Short = "Арктический", Text = "Цифровой камуфляж для льдов", Price = 20000, Image = SKINS, Cell = 1, Texture = "rbxassetid://137033316610488", Dark = rgb(47, 74, 85) },
			{ Id = "skin_neon", Slot = "Skin", Title = "Неоновый импульс", Short = "Неоновый", Text = "Фиолетовый с бирюзовым светом", Price = 30000, Image = SKINS, Cell = 2, Texture = "rbxassetid://137979965760408", Dark = rgb(52, 22, 74), Glow = { Glow_neon = rgb(56, 255, 248), Glow_neon2 = rgb(255, 91, 220) } },
			{ Id = "skin_tiger", Slot = "Skin", Title = "Золотой тигр", Short = "Тигр", Text = "Чёрные полосы на золоте", Price = 25000, Image = SKINS, Cell = 3, Texture = "rbxassetid://79331947102238", Dark = rgb(29, 24, 18) },
			{ Id = "skin_storm", Slot = "Skin", Title = "Грозовой фронт", Short = "Гроза", Text = "Тучи и светящиеся молнии", Price = 30000, Image = SKINS, Cell = 4, Texture = "rbxassetid://127160833934506", Dark = rgb(12, 20, 32), Glow = { Glow_storm = rgb(214, 239, 255) } },
			{ Id = "skin_shark", Slot = "Skin", Title = "Акула глубин", Short = "Акула", Text = "Морской серый и красные кончики", Price = 20000, Image = SKINS, Cell = 5, Texture = "rbxassetid://114114183288076", Dark = rgb(48, 56, 62) },
			{ Id = "skin_desert", Slot = "Skin", Title = "Пустыня", Text = "Песочный камуфляж", Price = 20000, Image = "", Only = "F16" },
			{ Id = "skin_digital", Slot = "Skin", Title = "Цифровой", Text = "Серый цифровой камуфляж", Price = 20000, Image = "", Only = "F16" },
			{ Id = "skin_blackout", Slot = "Skin", Title = "Чёрный", Text = "Чёрный матовый", Price = 20000, Image = "", Only = "F16" },
		},
	},
	{
		Id = "Trail", Title = "Следы", Items = {
			{ Id = "trail_inferno", Slot = "Trail", Title = "Инферно", Text = "Огненный след", Price = 10000, Image = TRAILS, Cell = 0 },
			{ Id = "trail_frost", Slot = "Trail", Title = "Мороз", Text = "Ледяной след со снежинками", Price = 10000, Image = TRAILS, Cell = 1 },
			{ Id = "trail_cosmic", Slot = "Trail", Title = "Космическая пыль", Short = "Космос", Text = "Фиолетовый след со звёздами", Price = 12500, Image = TRAILS, Cell = 2 },
			{ Id = "trail_golden", Slot = "Trail", Title = "Золотой поток", Short = "Золото", Text = "Золото и искры", Price = 12500, Image = TRAILS, Cell = 3 },
			{ Id = "trail_ion", Slot = "Trail", Title = "Ионный", Text = "Синий след с разрядами", Price = 10000, Image = TRAILS, Cell = 4 },
			{ Id = "trail_prism", Slot = "Trail", Title = "Призма", Text = "Радуга за самолётом", Price = 12500, Image = TRAILS, Cell = 5 },
		},
	},
	{
		Id = "Emblem", Title = "Эмблемы", Items = {
			{ Id = "emblem_falcon", Slot = "Emblem", Title = "Небесный сокол", Short = "Сокол", Text = "На обоих килях", Price = 4000, Image = "rbxassetid://95977408718019" },
			{ Id = "emblem_phoenix", Slot = "Emblem", Title = "Феникс", Text = "На обоих килях", Price = 4000, Image = "rbxassetid://107198152677947" },
			{ Id = "emblem_wolf", Slot = "Emblem", Title = "Стальной волк", Short = "Волк", Text = "На обоих килях", Price = 4000, Image = "rbxassetid://89732597749365" },
			{ Id = "emblem_crown", Slot = "Emblem", Title = "Королевская корона", Short = "Корона", Text = "На обоих килях", Price = 4000, Image = "rbxassetid://117814331183981" },
			{ Id = "emblem_shield", Slot = "Emblem", Title = "Громовой щит", Short = "Щит", Text = "На обоих килях", Price = 4000, Image = "rbxassetid://80373695100861" },
			{ Id = "emblem_dragon", Slot = "Emblem", Title = "Ночной дракон", Short = "Дракон", Text = "На обоих килях", Price = 4000, Image = "rbxassetid://115472297894636" },
		},
	},
	{
		Id = "Sticker", Title = "Наклейки", Items = {
			{ Id = "sticker_shark", Slot = "Sticker", Title = "Пасть акулы", Text = "На носу с двух сторон", Price = 2500, Image = "rbxassetid://100090298629723" },
			{ Id = "sticker_eyes", Slot = "Sticker", Title = "Глаза хищника", Short = "Глаза", Text = "На носу с двух сторон", Price = 2500, Image = "rbxassetid://91355102874886" },
			{ Id = "sticker_bolt", Slot = "Sticker", Title = "Молния", Text = "На носу с двух сторон", Price = 2500, Image = "rbxassetid://93748320903398" },
			{ Id = "sticker_skull", Slot = "Sticker", Title = "Череп", Text = "На носу с двух сторон", Price = 2500, Image = "rbxassetid://98873330045691" },
			{ Id = "sticker_claws", Slot = "Sticker", Title = "Следы когтей", Short = "Когти", Text = "На носу с двух сторон", Price = 2500, Image = "rbxassetid://101904135582714" },
			{ Id = "sticker_seven", Slot = "Sticker", Title = "Номер 07", Text = "На носу с двух сторон", Price = 2500, Image = "rbxassetid://92905560635342", TextureA = "rbxassetid://129582169546396" },
		},
	},
	{
		Id = "Set", Title = "Наборы", Items = {
			{ Id = "set_crimson", Slot = "Set", Title = "Багровый набор", Short = "Багровый", Text = "Багровый фантом, Инферно, Феникс", Price = 0, Image = SETS, Cell = 0, Parts = { "skin_crimson", "trail_inferno", "emblem_phoenix" } },
			{ Id = "set_ice", Slot = "Set", Title = "Ледяной набор", Short = "Ледяной", Text = "Арктический фантом, Мороз, Сокол", Price = 0, Image = SETS, Cell = 1, Parts = { "skin_arctic", "trail_frost", "emblem_falcon" } },
			{ Id = "set_neon", Slot = "Set", Title = "Неоновый набор", Short = "Неоновый", Text = "Неоновый импульс, Космос, Дракон", Price = 0, Image = SETS, Cell = 2, Parts = { "skin_neon", "trail_cosmic", "emblem_dragon" } },
			{ Id = "set_gold", Slot = "Set", Title = "Золотой набор", Short = "Золотой", Text = "Золотой тигр, Золотой поток, Корона", Price = 0, Image = SETS, Cell = 3, Parts = { "skin_tiger", "trail_golden", "emblem_crown" } },
		},
	},
	{
		Id = "Plane", Title = "Самолёты", Items = {
			{ Id = "plane_f16", Slot = "Plane", Title = "F-16", Text = "Лёгкий истребитель с одним мотором", Price = 40000, Image = "" },
			{ Id = "plane_a10", Slot = "Plane", Title = "A-10", Text = "Штурмовик с большой пушкой", Price = 40000, Image = "" }, -- the price is not chosen yet
			{ Id = "plane_f14", Slot = "Plane", Title = "F-14", Text = "Перехватчик, складывает крылья на скорости", Price = 40000, Image = "" }, -- the price is not chosen yet
			{ Id = "plane_su57", Slot = "Plane", Title = "Су-57", Text = "Ракеты спрятаны внутри", Price = 40000, Image = "" }, -- the same
		},
	},
	{ Id = "Up", Title = "Улучшения", Items = {} },
	{
		Id = "Other", Title = "Другое", Items = {
			{ Id = "frame_gold", Slot = "Frame", Title = "Рамка профиля", Short = "Рамка", Text = "Её видят те, кого ты сбил", Price = 5000, Image = "rbxassetid://135978620386685" },
			{ Id = "victory_gold", Slot = "Victory", Title = "Эффект победы", Short = "Взрыв победы", Text = "Золотой взрыв, когда ты сбил врага", Price = 10000, Image = "rbxassetid://125616769127476" },
			{ Id = "canopy_gold", Slot = "Canopy", Title = "Золотая кабина", Short = "Золотая", Text = "Золотое зеркальное стекло", Price = 7500, Image = SKINS, Cell = 6 },
		},
	},
} :: { { Id: string, Title: string, Items: { Item } } }

ShopCatalog.Items = {} :: { [string]: Item }
for _, tab in ShopCatalog.Tabs do
	for _, item in tab.Items do
		ShopCatalog.Items[item.Id] = item
	end
end

function ShopCatalog.Owns(player: Player, id: string): boolean
	return player:GetAttribute("Own_" .. id) == true
end

function ShopCatalog.Wears(player: Player, slot: string): Item?
	local id = player:GetAttribute("Wear" .. slot)
	return if typeof(id) == "string" then ShopCatalog.Items[id] else nil
end

-- the things a purchase would add, and their price; a bundle costs less and skips what is owned
function ShopCatalog.Deal(item: Item, owns: (string) -> boolean): ({ string }, number)
	local missing, price = {}, 0
	for _, id in item.Parts or { item.Id } do
		if not owns(id) then
			table.insert(missing, id)
			price += ShopCatalog.Items[id].Price
		end
	end
	if item.Parts and #missing > 1 then
		price = math.floor(price * (1 - ShopCatalog.Discount) / 10 + 0.5) * 10
	end
	return missing, price
end

return ShopCatalog
