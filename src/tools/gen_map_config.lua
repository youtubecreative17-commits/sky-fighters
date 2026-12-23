-- Run in Studio (Edit). Rebuilds ReplicatedStorage.Shared.MapConfig from workspace.World.Targets:
-- HEAD = the part of the module above "M.Targets".
local groups = {
 {"air","Airbase","Вражеская авиабаза","jet"},
 {"base","Mil","Военная база","hq"},
 {"fac","Fac","Военный завод","factory"},
 {"ammo","Ammo","Склад боеприпасов","bunker"},
 {"fuel","Fuel","Топливная станция","fuel"},
 {"port","Port","Порт","ship"},
 {"city","City","Город","city"},
 {"ref","Refinery","Нефтезавод","refinery"},
 {"power","PowerPlant","Электростанция","power"},
 {"radar","RadarStation","Радарная станция","radar"},
 {"rig","OilRig","Морская платформа","rig"},
}
local kinds = {
 {"Казарма","barracks"},{"Комендатура","hq"},{"Штаб$","hq"},{"Штабель","crate"},{"Бак","fuel"},{"баки","fuel"},{"езервуар","fuel"},{"Газгольдер","fuel"},
 {"Гараж","hangar"},{"Ангар","hangar"},{"Самолёт","jet"},{"Радарная","radar"},{"Радар","radar"},{"вышка","tower"},{"Вышка","tower"},{"хранилище","bunker"},{"Хранилище","bunker"},{"Бункер","bunker"},
 {"Грузовик","truck"},{"Зенитная","aa"},{"ЗРК","aa"},{"Генератор","power"},{"Электро","power"},{"Насосная","drop"},{"Наливная","drop"},{"БТР","armor"},{"Танк","armor"},{"Вертолёт","heli"},
 {"Контейнеры","container"},{"кран","crane"},{"корабль","ship"},{"платформа","rig"},{"Нефтезавод","refinery"},{"Котельная","factory"},{"Цех","factory"},{"корпус","factory"},{"склад","store"},{"Склад","store"},
}
local function kindOf(name,title,coins)
 if coins==0 then return "house" end
 if title=="Радиовышка" then return "antenna" end
 for _,k in kinds do if string.find(title,k[1]) then return k[2] end end
 return "crate"
end
local list={}
for _,t in workspace.World.Targets:GetChildren() do
 local id="post"
 for _,g in groups do if string.sub(t.Name,1,#g[2])==g[2] then id=g[1] break end end
 local cf,size=t:GetBoundingBox()
 table.insert(list,{id=id,name=t.Name,title=t:GetAttribute("Title"),coins=t:GetAttribute("Coins") or 0,x=math.round(cf.X),y=math.round(cf.Y+size.Y/2),z=math.round(cf.Z)})
end
table.sort(list,function(a,b) return if a.id==b.id then a.name<b.name else a.id<b.id end)
local out={}
for _,t in list do table.insert(out,string.format('\t{ %q, %q, %q, %q, %d, %d, %d, %d },',t.id,t.name,t.title,kindOf(t.name,t.title,t.coins),t.coins,t.x,t.y,t.z)) end
local src=HEAD.."M.Targets = {\n"..table.concat(out,"\n").."\n}\n\nreturn M\n"
local s=game.ReplicatedStorage.Shared:FindFirstChild("MapConfig") or Instance.new("ModuleScript")
s.Name="MapConfig" s.Source=src s.Parent=game.ReplicatedStorage.Shared
local M=require(s:Clone())
local k={} for _,t in M.Targets do k[t[4]]=(k[t[4]] or 0)+1 end
return #M.Targets, game.HttpService:JSONEncode(k), src
