--!strict
-- Landing gear of the other players' jets: out at the base, hidden in flight.
-- The player's own gear is handled by FlightClient.
local Players = game:GetService("Players")
local me = "Jet_" .. Players.LocalPlayer.UserId

local function apply(folderName: string, transparency: number)
	local folder = workspace:FindFirstChild(folderName)
	if not folder then
		return
	end
	for _, jet in ipairs(folder:GetChildren()) do
		local visual = jet.Name ~= me and jet:FindFirstChild("Visual")
		if visual then
			for _, p in ipairs(visual:GetChildren()) do
				if p:IsA("BasePart") and p:GetAttribute("GearPart") and p.Transparency ~= transparency then
					p.Transparency = transparency
				end
			end
		end
	end
end

while true do
	apply("Jets", 1)
	apply("ParkedJets", 0)
	task.wait(0.5)
end
