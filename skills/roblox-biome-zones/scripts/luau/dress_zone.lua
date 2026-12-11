-- dress_zone.lua: run in Studio EDIT mode (execute_luau) AFTER build_zone.lua and after the biome's prop pack is
-- imported into ServerStorage (flattened: <Prop>_Node children directly under ServerStorage.<Pack>, see assets.md).
-- Does, in order (each step can be switched off in CONFIG.steps):
--   floor + ledge scatter (ZoneKit scatterer: flat-top check, no-overlap radius, ground-only raycast)
--   noise-clustered groves on the terraces (dense clumps + clearings, not an even sprinkle)
--   landmarks on the plateaus, never over the throw path (|x| must stay > 100)
--   glow lights on a few props, floating particle volumes
--   a ZoneLighting entry, a ThrowZones list entry, distance lines every 50 studs
-- Re-running replaces what it made (Nature, Landmarks, Sparkles folders; lines in the zone's range).
local CONFIG = {
	zone = "MyZone", z0 = 11180, z1 = 13260,
	pack = "MyZoneAssets",                       -- ServerStorage folder holding <Prop>_Node children
	label = "MY ZONE",                           -- name shown in the throw HUD (ThrowZones.List)
	c1 = Color3.fromRGB(255, 150, 160), c2 = Color3.fromRGB(60, 190, 170),   -- HUD gradient colours
	lineCol = Color3.fromRGB(120, 240, 220),     -- distance line colour
	-- scatter: {folder, count, xRange, yMin, yMax, props, scaleMin, scaleMax, gap, side(1/-1/nil)}
	floor = { "Floor", 52, { 8, 54 }, -25, -23, { "Grass", "Flowers", "Bush", "Grass", "Rock" }, 1.2, 1.7, 1.1 },
	ledge = { "Ledge", 90, { 62, 86 }, 15, 17, { "Grass", "Bush", "Tree_Small", "Flowers", "Tree", "Rock_Big" }, 1.2, 1.8, 0.85 },
	groves = { tries = 1300, trees = { "Tree", "Tree_B", "Tree_Big", "Tree_Small" }, under = { "Bush", "Grass", "Flowers", "Bush_Big" },
		treeScale = { 1.0, 1.6 }, underScale = { 0.9, 1.4 }, noise = 60, seed = 1401 },
	landmarks = { { "Ruin", 4 } },               -- {prop, how many}, spread along the zone on the terraces
	glow = { Flowers = Color3.fromRGB(255, 210, 110) },   -- prop name -> PointLight colour (keep it to a few)
	sparkleCol = { Color3.fromRGB(140, 255, 230), Color3.fromRGB(255, 255, 255) },
	look = {                                     -- ZoneLighting entry: blended in by camera Z over `fade` studs
		ClockTime = 13.5, Brightness = 2.4, Ambient = Color3.fromRGB(120, 110, 120), OutdoorAmbient = Color3.fromRGB(150, 150, 160),
		Exposure = 0.05, Density = 0.3, AtmoColor = Color3.fromRGB(110, 214, 196), Decay = Color3.fromRGB(240, 150, 170), Haze = 1.4,
		Tint = Color3.fromRGB(255, 242, 246), Sat = 0.25, Bright = 0.02, Bloom = 1.0, Rays = 0.1, EnvD = 1, EnvS = 1,
	},
	steps = { scatter = true, groves = true, landmarks = true, lights = true, lighting = true, zonelist = true, lines = true },
}

local SS, RS = game:GetService("ServerStorage"), game:GetService("ReplicatedStorage")
local C = CONFIG
local function fresh(ms) local c = ms:Clone() c.Parent = ms.Parent local m = require(c) c:Destroy() return m end
local K, T = fresh(SS.ZoneKit), fresh(SS.TerraceKit)
local Z = workspace.Areas[C.zone]
local lib = SS[C.pack]
local report = {}
local function folder(parent, name, reset)
	local f = parent:FindFirstChild(name)
	if f and reset then f:Destroy() f = nil end
	if not f then f = Instance.new("Folder") f.Name = name f.Parent = parent end
	return f
end
local function src(n)
	local nd = lib:FindFirstChild(n .. "_Node")
	local mp = nd and nd:FindFirstChildWhichIsA("MeshPart") or lib:FindFirstChild(n)
	assert(mp, "prop missing from " .. C.pack .. ": " .. n)
	return mp
end
local N = folder(Z, "Nature", true)
local ZR = { C.z0 + 16, C.z1 - 16 }

-- scatter on the canyon floor and the T1 ledges (heights: floor -24, ledge top 16)
if C.steps.scatter then
	local SC = K.scatterer(Z, { lib })
	local fl = C.floor local f = folder(N, fl[1])
	local a = SC.scatter(f, fl[2] // 2, fl[3], ZR, fl[4], fl[5], fl[6], fl[7], fl[8], fl[9], -1)
		+ SC.scatter(f, fl[2] // 2, fl[3], ZR, fl[4], fl[5], fl[6], fl[7], fl[8], fl[9], 1)
	local ld = C.ledge
	local b = SC.scatter(folder(N, ld[1]), ld[2], ld[3], ZR, ld[4], ld[5], ld[6], ld[7], ld[8], ld[9])
	table.insert(report, ("floor %d ledge %d"):format(a, b))
end

-- groves: noise-clustered trees with undergrowth at the edges, on terraces and shelf tops
local rp = RaycastParams.new() rp.FilterType = Enum.RaycastFilterType.Include
rp.FilterDescendantsInstances = { Z:FindFirstChild("Terraces"), Z:FindFirstChild("Shelves") }
local function place(parent, name, x, z, s, yawStep)
	local r = workspace:Raycast(Vector3.new(x, 400, z), Vector3.new(0, -500, 0), rp)
	if not r then return nil end
	local p = src(name):Clone() p.Anchored = true p.CanCollide = false p.CanTouch = false p.CanQuery = false
	p.Color = Color3.new(1, 1, 1) p.Size = p.Size * s p:SetAttribute("Prop", name) p.Name = name
	if p.Size.Magnitude < 5 then p.CastShadow = false end
	p.CFrame = CFrame.new(x, r.Position.Y + p.Size.Y / 2 - 0.2, z) * CFrame.Angles(0, math.rad(yawStep or 0), 0)
	p.Parent = parent return p
end
if C.steps.groves then
	local g = C.groves local G = folder(N, "Groves") local rng = Random.new(g.seed) local n = 0
	for k = 1, g.tries do
		local sd = rng:NextNumber() < 0.5 and 1 or -1
		local x, z = rng:NextNumber(100, 276), rng:NextNumber(ZR[1], ZR[2])
		local dens = math.noise(x / g.noise, z / g.noise, sd * 5.2 + g.seed % 97)
		if dens > -0.25 then
			local tree = dens > 0
			local list = tree and g.trees or g.under local sc = tree and g.treeScale or g.underScale
			if place(G, list[rng:NextInteger(1, #list)], sd * x, z, rng:NextNumber(sc[1], sc[2]), rng:NextInteger(0, 3) * 90) then n += 1 end
		end
		if k % 300 == 0 then task.wait() end
	end
	table.insert(report, "grove props " .. n)
end

-- landmarks: spread evenly along the zone, alternating sides, ON the plateaus (|x| 120..240), never across the canyon
if C.steps.landmarks then
	local L = folder(Z, "Landmarks", true) local rng = Random.new(7) local n = 0
	for _, lm in ipairs(C.landmarks) do
		for i = 1, lm[2] do
			local z = C.z0 + (C.z1 - C.z0) * (i - 0.5) / lm[2] + rng:NextNumber(-40, 40)
			local sd = (i + n) % 2 == 0 and 1 or -1
			local p = place(L, lm[1], sd * rng:NextNumber(140, 230), z, 1, sd > 0 and 270 or 90)
			if p then p.CanCollide = true p.CanQuery = true n += 1 end
		end
	end
	table.insert(report, "landmarks " .. n)
end

-- lights + sparkles (lights inside a mesh are blocked: light big pieces from outside or use Neon parts)
if C.steps.lights then
	local lit = 0
	for _, p in ipairs(N:GetDescendants()) do
		local col = p:IsA("MeshPart") and C.glow[p:GetAttribute("Prop") or p.Name]
		if col and lit < 250 then
			local l = Instance.new("PointLight") l.Color = col l.Range = 10 l.Brightness = 0.8 l.Shadows = false l.Parent = p lit += 1
		end
	end
	local E = folder(Z, "Sparkles", true)
	for zz = C.z0 + 40, C.z1 - 40, 80 do
		local v = Instance.new("Part") v.Name = "SparkleVolume" v.Anchored = true v.CanCollide = false v.CanQuery = false v.CanTouch = false
		v.Transparency = 1 v.Size = Vector3.new(260, 60, 80) v.Position = Vector3.new(0, 20, zz) v.Parent = E
		local pe = Instance.new("ParticleEmitter") pe.Texture = "rbxasset://textures/particles/sparkles_main.dds"
		pe.Color = ColorSequence.new(C.sparkleCol[1], C.sparkleCol[2]) pe.LightEmission = 1 pe.Rate = 10
		pe.Lifetime = NumberRange.new(6, 10) pe.Speed = NumberRange.new(0.2, 0.8) pe.SpreadAngle = Vector2.new(180, 180)
		pe.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.3, 0.4), NumberSequenceKeypoint.new(1, 0) })
		pe.Parent = v
	end
	table.insert(report, "lights " .. lit)
end

-- ZoneLighting entry (StarterPlayerScripts.ZoneLighting has `local ZONES = {` ... one entry per zone)
local function fmt(v)
	if typeof(v) == "Color3" then return ("Color3.fromRGB(%d, %d, %d)"):format(math.floor(v.R * 255 + .5), math.floor(v.G * 255 + .5), math.floor(v.B * 255 + .5)) end
	return tostring(v)
end
if C.steps.lighting then
	local s = game.StarterPlayer.StarterPlayerScripts:FindFirstChild("ZoneLighting")
	if s and not s.Source:find('"' .. C.zone .. '"', 1, true) then
		local parts = {}
		for _, k in ipairs({ "ClockTime", "Brightness", "Ambient", "OutdoorAmbient", "Exposure", "Density", "AtmoColor", "Decay",
			"Haze", "Tint", "Sat", "Bright", "Bloom", "Rays", "EnvD", "EnvS" }) do table.insert(parts, k .. " = " .. fmt(C.look[k])) end
		local entry = ('\t{ name = "%s", z0 = %d, z1 = %d, fade = 90, look = {\n\t\t%s,\n\t} },\n'):format(C.zone, C.z0, C.z1, table.concat(parts, ", "))
		local _, j = s.Source:find("local ZONES = {\n", 1, true)
		if j then s.Source = s.Source:sub(1, j) .. entry .. s.Source:sub(j + 1) table.insert(report, "lighting added") end
	end
end

-- ThrowZones list entry (ReplicatedStorage.ThrowEvents.ThrowZones). MAX_Z / ZoneStrength / luck are BALANCE: ask first.
if C.steps.zonelist then
	local tz = RS:FindFirstChild("ThrowEvents") and RS.ThrowEvents:FindFirstChild("ThrowZones")
	if tz and not tz.Source:find('"' .. C.label .. '"', 1, true) then
		local line = ('\t{ name = "%s", z0 = %d, z1 = %d, c1 = %s, c2 = %s },\n'):format(C.label, C.z0, C.z1, fmt(C.c1), fmt(C.c2))
		local i = tz.Source:find("\n}\nfunction Z.at", 1, true)
		if i then tz.Source = tz.Source:sub(1, i) .. line .. tz.Source:sub(i + 1) table.insert(report, "zone list added (MAX_Z unchanged)") end
	end
end

-- distance lines every 50 studs: clone the Line/Num templates at 2400 and shift them
if C.steps.lines then
	local D = workspace.Areas:FindFirstChild("DistanceLines")
	if D and D:FindFirstChild("Line2400") then
		local V do local cc = RS.VibeMenus:Clone() cc.Parent = RS V = require(cc) cc:Destroy() end
		local line = D.Line2400 local nums = {}
		for _, x in ipairs(D:GetChildren()) do if x.Name == "Num2400" then table.insert(nums, x) end end
		local made = 0
		for n = math.ceil((C.z0 + 1) / 50) * 50, C.z1 - 30, 50 do
			for _, x in ipairs(D:GetChildren()) do if x.Name == "Line" .. n or x.Name == "Num" .. n then x:Destroy() end end
			local dz = n - 2400
			local l = line:Clone() l.Name = "Line" .. n l.Position = line.Position + Vector3.new(0, 0, dz) l.Color = C.lineCol
			l.Material = Enum.Material.Neon l.Transparency = 0.3 l.Parent = D
			for _, s2 in ipairs(nums) do
				local q = s2:Clone() q.Name = "Num" .. n q.Position = s2.Position + Vector3.new(0, 0, dz) q.Parent = D
				local fr = q:FindFirstChild("PixelFill", true) if fr then V.fillText(fr.Parent, tostring(n)) end
			end
			made += 1
		end
		table.insert(report, "lines " .. made)
	end
end

workspace.CurrentCamera.CameraType = Enum.CameraType.Fixed
return table.concat(report, " | ")
