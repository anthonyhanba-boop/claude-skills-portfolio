--!nocheck
-- Static QA sweep. Run in EDIT mode via execute_luau. Prints a report; returns it as a string.
local out = {}
local function add(s) table.insert(out, s) end

-- 1. Scripts: risky patterns
local patterns = {
	-- preceded by start/space/punctuation but NOT by '.', ':' or a word char (so task.wait( is not flagged)
	{ "[^%.:%w_]wait%(", "deprecated wait() - use task.wait" },
	{ "[^%.:%w_]spawn%(", "deprecated spawn() - use task.spawn" },
	{ "[^%.:%w_]delay%(", "deprecated delay() - use task.delay" },
	{ "while true do%s*\n%s*end", "empty busy loop" },
	{ ":Connect%(function", nil }, -- counted, not flagged
}
local scriptCount, connects = 0, 0
for _, s in ipairs(game:GetDescendants()) do
	if s:IsA("LuaSourceContainer") and not s:IsDescendantOf(game:GetService("CoreGui")) then
		local ok, src = pcall(function() return s.Source end)
		if ok and src then
			scriptCount += 1
			for _, p in ipairs(patterns) do
				local n = select(2, ("\n" .. src):gsub(p[1], ""))
				if p[2] and n > 0 then add(("[script] %s: %s (x%d)"):format(s:GetFullName(), p[2], n)) end
				if not p[2] then connects += n end
			end
		end
	end
end
add(("[info] scripts=%d  :Connect calls=%d"):format(scriptCount, connects))

-- 2. Map sanity
local parts, unanchored, lights, emitters = 0, 0, 0, 0
local floorY = workspace.FallenPartsDestroyHeight
for _, d in ipairs(workspace:GetDescendants()) do
	if d:IsA("BasePart") then
		parts += 1
		if not d.Anchored and not d:FindFirstAncestorOfClass("Model") then unanchored += 1 end
		if d.Position.Y < floorY then add("[map] below FallenPartsDestroyHeight: " .. d:GetFullName()) end
	elseif d:IsA("Light") then lights += 1
	elseif d:IsA("ParticleEmitter") then emitters += 1 end
end
if not workspace:FindFirstChildWhichIsA("SpawnLocation", true) then add("[map] no SpawnLocation found") end
add(("[info] parts=%d loose-unanchored=%d lights=%d emitters=%d"):format(parts, unanchored, lights, emitters))
if parts > 20000 then add("[perf] high part count (>20k) - check streaming / meshes") end
if lights > 150 then add("[perf] many lights (>150)") end

-- 3. Remotes with no server reference
local serverSrc = {}
for _, s in ipairs(game:GetService("ServerScriptService"):GetDescendants()) do
	if s:IsA("Script") or s:IsA("ModuleScript") then
		local ok, src = pcall(function() return s.Source end)
		if ok then table.insert(serverSrc, src) end
	end
end
local all = table.concat(serverSrc, "\n")
for _, r in ipairs(game:GetDescendants()) do
	if r:IsA("RemoteEvent") or r:IsA("RemoteFunction") or r:IsA("UnreliableRemoteEvent") then
		if not all:find(r.Name, 1, true) then add("[remote] no server script mentions: " .. r:GetFullName()) end
	end
end

local report = table.concat(out, "\n")
print("=== QA STATIC PROBE ===\n" .. report)
return report
