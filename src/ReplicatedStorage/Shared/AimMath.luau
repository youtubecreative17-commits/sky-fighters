--!strict
-- Aiming math shared by the server (hits) and the clients (what the pilot sees).
local AimMath = {}

-- turns the direction `from` towards `to` by at most `most` radians (both are unit vectors)
function AimMath.Turn(from: Vector3, to: Vector3, most: number): Vector3
	local angle = math.acos(math.clamp(from:Dot(to), -1, 1))
	if angle <= most then
		return to
	end
	local axis = from:Cross(to)
	if axis.Magnitude < 1e-5 then
		axis = if math.abs(from.Y) < 0.9 then from:Cross(Vector3.yAxis) else from:Cross(Vector3.xAxis)
	end
	return CFrame.fromAxisAngle(axis.Unit, most):VectorToWorldSpace(from).Unit
end

function AimMath.Angle(a: Vector3, b: Vector3): number
	return math.acos(math.clamp(a:Dot(b), -1, 1))
end

-- Where the nose has to look so that bullets meet a flying target, and after what time.
-- Bullets carry the speed of the shooter.
function AimMath.Lead(from: Vector3, myV: Vector3, at: Vector3, v: Vector3, bulletSpeed: number): (Vector3, number)
	local rel = v - myV
	local t = (at - from).Magnitude / bulletSpeed
	for _ = 1, 4 do
		t = (at + rel * t - from).Magnitude / bulletSpeed
	end
	local way = at + rel * t - from
	return if way.Magnitude > 0.01 then way.Unit else Vector3.zAxis, t
end

return AimMath
