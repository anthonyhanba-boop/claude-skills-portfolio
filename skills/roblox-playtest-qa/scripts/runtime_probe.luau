--!nocheck
-- Runtime QA probe. Run ONCE on the SERVER during play via execute_luau.
-- Then call `return _G.QAProbe.report()` any time to read the log.
if _G.QAProbe then return "QAProbe already running" end
local Players = game:GetService("Players")
local LogService = game:GetService("LogService")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")

local P = { log = {}, perf = {}, t0 = os.clock() }
local function note(kind, msg)
	table.insert(P.log, ("%6.1fs [%s] %s"):format(os.clock() - P.t0, kind, msg))
	if #P.log > 400 then table.remove(P.log, 1) end
end

LogService.MessageOut:Connect(function(msg, mtype)
	if mtype == Enum.MessageType.MessageError then note("ERROR", msg)
	elseif mtype == Enum.MessageType.MessageWarning then note("WARN", msg) end
end)

local function watchStats(plr)
	local ls = plr:WaitForChild("leaderstats", 10)
	if not ls then note("info", plr.Name .. " has no leaderstats") return end
	for _, v in ipairs(ls:GetChildren()) do
		if v:IsA("ValueBase") then
			local last = v.Value
			v.Changed:Connect(function(new)
				if typeof(new) == "number" and typeof(last) == "number" then
					local d = new - last
					note("stat", ("%s %s %+g -> %g"):format(plr.Name, v.Name, d, new))
					if new < 0 then note("BUG?", plr.Name .. " " .. v.Name .. " went negative") end
					if new ~= new then note("BUG?", plr.Name .. " " .. v.Name .. " is NaN") end
				end
				last = new
			end)
		end
	end
end

local function watchChar(plr, char)
	local hum = char:WaitForChild("Humanoid", 10)
	local root = char:WaitForChild("HumanoidRootPart", 10)
	if hum then hum.Died:Connect(function() note("death", plr.Name .. " died at " .. (root and tostring(root.Position) or "?")) end) end
	task.spawn(function()
		local lastPos, stuck = nil, 0
		while char.Parent and root do
			task.wait(2)
			if root.Position.Y < workspace.FallenPartsDestroyHeight + 20 then note("BUG?", plr.Name .. " fell out of map") end
			if lastPos and hum and hum.MoveDirection.Magnitude > 0.1 and (root.Position - lastPos).Magnitude < 0.5 then
				stuck += 1
				if stuck == 3 then note("BUG?", plr.Name .. " stuck while moving at " .. tostring(root.Position)) end
			else stuck = 0 end
			lastPos = root.Position
		end
	end)
end

local function hook(plr)
	note("join", plr.Name)
	task.spawn(watchStats, plr)
	plr.CharacterAdded:Connect(function(c) watchChar(plr, c) end)
	if plr.Character then watchChar(plr, plr.Character) end
end
for _, p in ipairs(Players:GetPlayers()) do hook(p) end
Players.PlayerAdded:Connect(hook)

task.spawn(function()
	while true do
		local dt = RunService.Heartbeat:Wait()
		task.wait(5)
		table.insert(P.perf, ("%.0fs hb=%.1fms mem=%.0fMB inst=%d"):format(
			os.clock() - P.t0, dt * 1000, Stats:GetTotalMemoryUsageMb(), Stats.InstanceCount))
		if #P.perf > 60 then table.remove(P.perf, 1) end
	end
end)

function P.report()
	local errors = 0
	for _, l in ipairs(P.log) do if l:find("%[ERROR%]") then errors += 1 end end
	return ("errors=%d\n--- log ---\n%s\n--- perf (last) ---\n%s"):format(
		errors, table.concat(P.log, "\n"), table.concat(P.perf, "\n", math.max(1, #P.perf - 5)))
end
_G.QAProbe = P
return "QAProbe started"
