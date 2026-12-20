--!strict
-- Packs forest cells into short strings (14 bytes per mesh) and back.
-- x, z: relative to the cell centre; y: absolute; rotation: yaw only.
local EncodingService = game:GetService("EncodingService")

local Codec = {}

Codec.BYTES = 14
local HALF = 1000 -- +-studs around the cell centre
local Y_MIN, Y_RANGE = -100, 1600
local MAX_SCALE = 4
local TAU = math.pi * 2
local U16 = 65535

local function q(value: number): number
	assert(value >= 0 and value <= 1, "value out of range")
	return math.round(value * U16)
end

export type Item = { kind: number, position: Vector3, yaw: number, scale: number, color: Color3 }

function Codec.Encode(items: { Item }, cx: number, cz: number): string
	local b = buffer.create(#items * Codec.BYTES)
	for i, it in ipairs(items) do
		local o = (i - 1) * Codec.BYTES
		buffer.writeu16(b, o, q((it.position.X - cx + HALF) / (2 * HALF)))
		buffer.writeu16(b, o + 2, q((it.position.Y - Y_MIN) / Y_RANGE))
		buffer.writeu16(b, o + 4, q((it.position.Z - cz + HALF) / (2 * HALF)))
		buffer.writeu16(b, o + 6, q((it.yaw % TAU) / TAU))
		buffer.writeu16(b, o + 8, q(it.scale / MAX_SCALE))
		buffer.writeu8(b, o + 10, math.round(it.color.R * 255))
		buffer.writeu8(b, o + 11, math.round(it.color.G * 255))
		buffer.writeu8(b, o + 12, math.round(it.color.B * 255))
		buffer.writeu8(b, o + 13, it.kind)
	end
	return buffer.tostring(EncodingService:Base64Encode(b))
end

function Codec.Open(data: string): (buffer, number)
	local b = EncodingService:Base64Decode(buffer.fromstring(data))
	return b, buffer.len(b) // Codec.BYTES
end

-- index is 1-based
function Codec.Read(b: buffer, index: number, cx: number, cz: number): (number, CFrame, number, Color3)
	local o = (index - 1) * Codec.BYTES
	local x = buffer.readu16(b, o) / U16 * 2 * HALF - HALF + cx
	local y = buffer.readu16(b, o + 2) / U16 * Y_RANGE + Y_MIN
	local z = buffer.readu16(b, o + 4) / U16 * 2 * HALF - HALF + cz
	local yaw = buffer.readu16(b, o + 6) / U16 * TAU
	local scale = buffer.readu16(b, o + 8) / U16 * MAX_SCALE
	local color = Color3.fromRGB(buffer.readu8(b, o + 10), buffer.readu8(b, o + 11), buffer.readu8(b, o + 12))
	return buffer.readu8(b, o + 13), CFrame.new(x, y, z) * CFrame.Angles(0, yaw, 0), scale, color
end

return Codec
