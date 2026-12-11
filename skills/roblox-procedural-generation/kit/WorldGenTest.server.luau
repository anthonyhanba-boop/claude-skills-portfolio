--!strict
--[[
	WorldGenTest (Script, Disabled by default; enable for a Studio playtest, then disable again)
	Place: ServerScriptService > Systems > WorldGen > WorldGenTest

	Checks: determinism (same seed => same heights and prop layout), seed sensitivity,
	generation time per chunk, prop count, props inside their chunk, no prop overlaps,
	and walkable reachability. Prints PASS/FAIL lines; read them with the console.
]]

local Workspace = game:GetService("Workspace")
local ChunkGenerator = require(script.Parent:WaitForChild("ChunkGenerator"))

-- A throwaway prop template built in code so the test needs no assets.
local function makeTemplate(name: string, size: Vector3, color: Color3): Model
	local m = Instance.new("Model")
	m.Name = name
	local p = Instance.new("Part")
	p.Name = "Body"
	p.Size = size
	p.Anchored = true
	p.Color = color
	p.CFrame = CFrame.new(0, size.Y / 2, 0)
	p.Parent = m
	m.PrimaryPart = p
	return m
end

local function config(seed: number): ChunkGenerator.Config
	return {
		seed = seed,
		chunkSize = 64,
		maxHeight = 96,
		baseHeight = 32,
		amplitude = 18,
		scale = 220,
		octaves = 4,
		persistence = 0.5,
		lacunarity = 2,
		warpStrength = 24,
		propsPerChunk = 14,
		props = {
			{ name = "Boulder", weight = 5, template = makeTemplate("Boulder", Vector3.new(4, 3, 4), Color3.fromRGB(110, 106, 98)), radius = 3 },
			{ name = "Tree", weight = 3, template = makeTemplate("Tree", Vector3.new(2, 10, 2), Color3.fromRGB(84, 62, 44)), radius = 4, maxSlope = 1.5 },
			{ name = "Shrine", weight = 0.3, template = makeTemplate("Shrine", Vector3.new(6, 8, 6), Color3.fromRGB(150, 140, 120)), radius = 6, maxSlope = 1 },
		},
		frameBudgetMs = 3,
	}
end

local function check(label: string, ok: boolean, detail: string?)
	print(("[WorldGenTest] %s %s%s"):format(ok and "PASS" or "FAIL", label, detail and (" - " .. detail) or ""))
end

-- 1. Determinism and seed sensitivity of the height function (no world writes).
local a = ChunkGenerator.new(config(12345), Instance.new("Folder"))
local b = ChunkGenerator.new(config(12345), Instance.new("Folder"))
local c = ChunkGenerator.new(config(999), Instance.new("Folder"))
local same, different = true, false
for i = 1, 200 do
	local x, z = i * 13.7 - 900, i * -7.3 + 400
	if a:heightAt(x, z) ~= b:heightAt(x, z) then
		same = false
	end
	if math.abs(a:heightAt(x, z) - c:heightAt(x, z)) > 0.01 then
		different = true
	end
end
check("same seed gives identical heights", same)
check("different seed gives different heights", different)

-- 2. Generate a 3x3 area and time it.
local folder = Instance.new("Folder")
folder.Name = "WorldGenTest_Output"
folder.Parent = Workspace
local gen = ChunkGenerator.new(config(12345), folder)
local t0 = os.clock()
gen:generateAround(Vector3.zero, 1)
local elapsed = os.clock() - t0
check("generated 9 chunks", #folder:GetChildren() == 9, ("%.2f s total, %.0f ms per chunk incl. yields"):format(elapsed, elapsed / 9 * 1000))

-- 3. Props stay inside their chunk and never overlap within a chunk.
local propCount, outside, overlaps = 0, 0, 0
for _, chunk in folder:GetChildren() do
	local cx, cz = string.match(chunk.Name, "Chunk_(%-?%d+)_(%-?%d+)")
	local x0, z0 = tonumber(cx) :: number * 64, tonumber(cz) :: number * 64
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { chunk }
	for _, prop in chunk:GetChildren() do
		if prop:IsA("Model") then
			propCount += 1
			local pos = prop:GetPivot().Position
			if pos.X < x0 or pos.X > x0 + 64 or pos.Z < z0 or pos.Z > z0 + 64 then
				outside += 1
			end
			local cf, size = prop:GetBoundingBox()
			local hits = Workspace:GetPartBoundsInBox(cf, size * 0.9, params)
			for _, h in hits do
				if not h:IsDescendantOf(prop) then
					overlaps += 1
				end
			end
		end
	end
end
check("props placed", propCount > 0, tostring(propCount) .. " props")
check("props inside their chunk", outside == 0, tostring(outside) .. " outside")
check("no overlapping props", overlaps == 0, tostring(overlaps) .. " overlapping part hits")

-- 4. Same seed regenerated gives the same prop layout (order-independent determinism).
local function layoutSignature(root: Instance): string
	local parts = {}
	for _, chunk in root:GetChildren() do
		for _, prop in chunk:GetChildren() do
			if prop:IsA("Model") then
				local p = prop:GetPivot().Position
				table.insert(parts, ("%s:%.2f,%.2f,%.2f"):format(prop.Name, p.X, p.Y, p.Z))
			end
		end
	end
	table.sort(parts)
	return table.concat(parts, "|")
end
local sigA = layoutSignature(folder)
for _, chunk in folder:GetChildren() do
	local cx, cz = string.match(chunk.Name, "Chunk_(%-?%d+)_(%-?%d+)")
	gen:clearChunk(tonumber(cx) :: number, tonumber(cz) :: number)
end
-- regenerate in a different order
for _, cc in { { 1, 1 }, { -1, -1 }, { 0, 0 }, { 1, -1 }, { -1, 1 }, { 0, 1 }, { 1, 0 }, { 0, -1 }, { -1, 0 } } do
	gen:generateChunk(cc[1], cc[2])
end
check("prop layout identical after regenerating in another order", layoutSignature(folder) == sigA)

-- 5. Walkability: share of cells reachable with a 2-stud step on the centre chunk.
local grid = gen:sampleHeights(0, 0, 4)
local frac = ChunkGenerator.reachableFraction(grid, 2, 8, 8)
check("centre chunk mostly walkable", frac >= 0.6, ("%.0f%% reachable"):format(frac * 100))

print("[WorldGenTest] DONE (output left in Workspace.WorldGenTest_Output for a visual check)")
