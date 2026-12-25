--!strict
-- Air bombs: numbers and the fall, the same for the server, the falling model and the sight.
-- Which plane carries bombs: attribute Bombs (how many) on its template, none = no bombs.
local C = {
	Reload = 30, -- seconds after the last drop, then the whole load is back
	Interval = 0.5, -- between two drops
	Gravity = 150,
	Life = 14, -- seconds of falling at most
	-- two bombs take about half of a base (counted for all four bases, 25 December)
	Damage = 700,
	FullRadius = 40, -- full damage up to here, measured to the wall of a building
	Radius = 120, -- none from here
	Chain = 0.35, -- ammo depot: the next stores are hurt less than after a rocket, or two bombs would clear it
	Wave = 420, -- studs/s, buildings farther from the blast fall a little later
	Pylons = { Vector3.new(5.93, -1.62, 2.62), Vector3.new(-5.93, -1.62, 2.62) }, -- Bomb1 and Bomb2 of the F/A-18, from the main part of the jet
	Push = Vector3.new(0, -14, 0), -- speed away from the wing
	-- the server believes the place of the jet sent by the pilot within these limits
	PlaceSlack = 260,
	SpeedSlack = 160,
	SightTime = 9, -- the mark is shown when the bomb would fall no longer than this
}

function C.At(from: Vector3, v: Vector3, t: number): Vector3
	return from + v * t - Vector3.yAxis * (C.Gravity * t * t / 2)
end

export type Landing = { point: Vector3, normal: Vector3, time: number, water: boolean }

-- one piece of the way, from the second a to the second b
function C.Between(from: Vector3, v: Vector3, a: number, b: number, params: RaycastParams): Landing?
	local p, q = C.At(from, v, a), C.At(from, v, b)
	local hit = workspace:Raycast(p, q - p, params)
	if hit and hit.Position.Y >= 0 then
		local part = hit.Distance / math.max((q - p).Magnitude, 0.01)
		return { point = hit.Position, normal = hit.Normal, time = a + (b - a) * part, water = false }
	elseif q.Y < 0 then
		local part = math.clamp(p.Y / math.max(p.Y - q.Y, 0.01), 0, 1)
		local at = p:Lerp(q, part)
		return { point = Vector3.new(at.X, 0, at.Z), normal = Vector3.yAxis, time = a + (b - a) * part, water = true }
	end
	return nil
end

function C.Land(from: Vector3, v: Vector3, longest: number, params: RaycastParams): Landing?
	local step = 0.25
	for t = 0, longest, step do
		local landing = C.Between(from, v, t, t + step, params)
		if landing then
			return landing
		end
	end
	return nil
end

function C.Params(): RaycastParams
	local p = RaycastParams.new()
	p.FilterType = Enum.RaycastFilterType.Include
	p.FilterDescendantsInstances = { workspace.Terrain, workspace:WaitForChild("World") }
	p.IgnoreWater = true
	return p
end

function C.DamageAt(dist: number): number
	return C.Damage * math.clamp((C.Radius - dist) / (C.Radius - C.FullRadius), 0, 1)
end

return C
