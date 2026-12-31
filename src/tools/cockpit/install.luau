-- Puts the repaired cockpits (fix.py -> SF_Cockpits.glb, uploaded as one model) into the game. Run once in Studio, Edit, play stopped.
-- ApplyMesh changes only the shape: place, welds and paint of each part stay. NOT RUN YET.
local MODEL = 0 -- asset id of the uploaded SF_Cockpits.glb
local ONLY = { "SU25" } -- which planes; every name of OLD is in the model
local OLD: { [string]: string } = {
	SU25 = "140691991128723", F22 = "123052928747359", F5 = "136608855891860", F35 = "97617300203978", MIG21 = "137044709685663",
	MIG31 = "99661348357921", MIG29 = "116193494864245", SU27 = "75268034908298", SU57 = "135644258852324", F15 = "81992871669377",
	F14 = "122841014672618", A10 = "132088453630094", F18 = "88747115774242", F16 = "135400589244607",
}
assert(MODEL ~= 0, "upload the glb first")
local got = game:GetService("InsertService"):LoadAsset(MODEL)
local jobs = {}
for _, id in ONLY do
	local new = got:FindFirstChild("Cockpit_" .. id, true) :: MeshPart
	assert(new, "no cockpit for " .. id)
	for _, root in { workspace, game:GetService("ServerStorage"), game:GetService("ReplicatedStorage") } do
		for _, p in root:GetDescendants() do
			if p:IsA("MeshPart") and string.find(p.MeshId, OLD[id], 1, true) then
				assert((p.MeshSize - new.MeshSize).Magnitude < 0.03, id .. ": another size, turned or an older model")
				table.insert(jobs, { p, new, id })
			end
		end
	end
end
for _, j in jobs do
	local p = j[1] :: MeshPart
	p:SetAttribute("MeshBefore", p.MeshId) -- the way back
	p:ApplyMesh(j[2])
	print(j[3], p:GetFullName())
end
print("changed", #jobs)
got:Destroy()
