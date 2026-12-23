--!strict
-- Tells every player which objectives are destroyed. The objectives themselves are streamed,
-- so a client does not have the far ones; the map reads these attributes instead:
-- nil = stands, a number = the server time when it is built again.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local state = Instance.new("Folder")
state.Name = "TargetState"

local function watch(target: Instance)
	if not target:IsA("Model") then
		return
	end
	local function publish()
		local gone = target:GetAttribute("Condition") == "Destroyed"
		state:SetAttribute(target.Name, if gone then target:GetAttribute("RespawnAt") or 0 else nil)
	end
	target:GetAttributeChangedSignal("Condition"):Connect(publish)
	target:GetAttributeChangedSignal("RespawnAt"):Connect(publish)
	publish()
end

local targets = workspace:WaitForChild("World"):WaitForChild("Targets")
targets.ChildAdded:Connect(watch)
for _, target in targets:GetChildren() do
	watch(target)
end
state.Parent = ReplicatedStorage
