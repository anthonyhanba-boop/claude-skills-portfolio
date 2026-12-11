--!strict
--[[
	ChunkGenerator (ModuleScript)
	Place: ServerScriptService > Systems > WorldGen > ChunkGenerator

	Seeded, chunked terrain + prop generation for Roblox.
	- Same seed + same chunk coords => same terrain and same props, in any generation order.
	- Terrain via Terrain:WriteVoxels (resolution 4, grid-aligned, <= 4,194,304 voxels per call).
	- Heights from layered math.noise (octaves) with domain warping.
	- Props from a weighted table, overlap-checked against the chunk's own props only (keeps determinism).
	- Yields every `frameBudgetMs` so generation never stalls the server frame.

	API:
		ChunkGenerator.new(config, parentFolder?) -> generator
		generator:heightAt(x, z) -> number          (studs, deterministic)
		generator:generateChunk(cx, cz) -> Model?   (nil if already generated)
		generator:generateAround(position, radiusChunks)
		generator:sampleHeights(cx, cz, step) -> {{number}}
		generator:clearChunk(cx, cz)
		ChunkGenerator.reachableFraction(heights, maxStep, startX, startZ) -> number
		ChunkGenerator.chunkSeed(worldSeed, cx, cz) -> number

	Verified against create.roblox.com on 2026-11-10: math.noise, Random, Terrain:WriteVoxels,
	WorldRoot:GetPartBoundsInBox, Enum.ModelStreamingMode. Not syntax-checked with a Luau tool.
]]

local Workspace = game:GetService("Workspace")

local VOXEL = 4
local MAX_VOXELS_PER_WRITE = 4194304
local TWO_PI = math.pi * 2

export type PropEntry = {
	name: string,
	weight: number,
	template: Model,
	radius: number, -- footprint radius in studs, used for spacing and edge margin
	maxSlope: number?, -- max height difference per 4 studs where this prop may stand (default 2)
}

export type Config = {
	seed: number,
	chunkSize: number, -- studs, multiple of 4 (64 is a good default)
	maxHeight: number, -- studs, multiple of 4; terrain is written from y=0 to maxHeight
	baseHeight: number, -- studs, average ground level
	amplitude: number, -- studs, +/- variation around baseHeight
	scale: number, -- studs per noise unit (bigger = broader hills)
	octaves: number, -- 3-5 typical
	persistence: number, -- 0.4-0.6 typical
	lacunarity: number, -- ~2
	warpStrength: number, -- studs of domain warp, 0 to disable
	propsPerChunk: number, -- placement attempts per chunk
	props: { PropEntry },
	frameBudgetMs: number, -- yield after this much work per frame (2-4 typical)
}

type Self = {
	config: Config,
	_offsets: { number },
	_parent: Instance,
	_generated: { [string]: Model },
	_totalWeight: number,
}

local ChunkGenerator = {}
ChunkGenerator.__index = ChunkGenerator

export type ChunkGenerator = typeof(setmetatable({} :: Self, ChunkGenerator))

local function assertConfig(c: Config)
	assert(c.chunkSize % VOXEL == 0 and c.chunkSize > 0, "chunkSize must be a positive multiple of 4")
	assert(c.maxHeight % VOXEL == 0 and c.maxHeight > 0, "maxHeight must be a positive multiple of 4")
	assert(c.octaves >= 1, "octaves must be >= 1")
	local voxels = (c.chunkSize // VOXEL) ^ 2 * (c.maxHeight // VOXEL)
	assert(voxels <= MAX_VOXELS_PER_WRITE, "chunk exceeds WriteVoxels limit of 4,194,304 voxels; shrink chunkSize or maxHeight")
	for _, p in c.props do
		assert(p.weight > 0, "prop weight must be > 0: " .. p.name)
		assert(p.radius * 2 < c.chunkSize, "prop radius too large for chunk: " .. p.name)
	end
end

-- Deterministic per-chunk seed from the world seed and chunk coordinates.
function ChunkGenerator.chunkSeed(worldSeed: number, cx: number, cz: number): number
	local a = (cx * 73856093) % 4294967296
	local b = (cz * 19349663) % 4294967296
	local s = worldSeed % 4294967296
	return bit32.bxor(s, a, b)
end

local function newBudget(ms: number): () -> ()
	local start = os.clock()
	return function()
		if (os.clock() - start) * 1000 >= ms then
			task.wait()
			start = os.clock()
		end
	end
end

function ChunkGenerator.new(config: Config, parentFolder: Instance?): ChunkGenerator
	assertConfig(config)
	-- Noise offsets: fractional values in [0, 256) so samples never sit on integer lattice points
	-- (math.noise returns 0 at integer coordinates and repeats every 256 units).
	local rng = Random.new(config.seed)
	local offsets = table.create(6)
	for i = 1, 6 do
		offsets[i] = rng:NextNumber(0, 255) + 0.5
	end

	local parent: Instance = parentFolder or (function()
		local f = Instance.new("Folder")
		f.Name = "GeneratedWorld"
		f.Parent = Workspace
		return f
	end)()

	local total = 0
	for _, p in config.props do
		total += p.weight
	end

	local self: Self = {
		config = config,
		_offsets = offsets,
		_parent = parent,
		_generated = {},
		_totalWeight = total,
	}
	return setmetatable(self, ChunkGenerator)
end

function ChunkGenerator.heightAt(self: ChunkGenerator, x: number, z: number): number
	local c = self.config
	local o = self._offsets
	local s = c.scale

	-- Domain warp: bend the sample position with low-frequency noise so ridges don't look gridded.
	local wx, wz = x, z
	if c.warpStrength > 0 then
		wx = x + math.noise(x / s + o[3], z / s + o[4], 0.31) * c.warpStrength
		wz = z + math.noise(x / s + o[5], z / s + o[6], 0.73) * c.warpStrength
	end

	local amp, freq, sum, norm = 1, 1, 0, 0
	for i = 1, c.octaves do
		sum += math.noise(wx / s * freq + o[1], wz / s * freq + o[2], i * 0.37) * amp
		norm += amp
		amp *= c.persistence
		freq *= c.lacunarity
	end
	local n = math.clamp(sum / norm, -1, 1) -- math.noise can slightly exceed [-1, 1]
	return math.clamp(c.baseHeight + n * c.amplitude, VOXEL, c.maxHeight - VOXEL)
end

local function surfaceMaterial(height: number, slope: number, maxHeight: number): Enum.Material
	if slope > 3 then
		return Enum.Material.Rock -- steep faces read as cliffs
	elseif height > maxHeight * 0.72 then
		return Enum.Material.Basalt
	elseif height < maxHeight * 0.22 then
		return Enum.Material.Sand
	end
	return Enum.Material.Grass
end

function ChunkGenerator.sampleHeights(self: ChunkGenerator, cx: number, cz: number, step: number): { { number } }
	local size = self.config.chunkSize
	local n = size // step
	local grid = table.create(n)
	for ix = 1, n do
		local row = table.create(n)
		for iz = 1, n do
			row[iz] = self:heightAt(cx * size + (ix - 0.5) * step, cz * size + (iz - 0.5) * step)
		end
		grid[ix] = row
	end
	return grid
end

function ChunkGenerator._writeTerrain(self: ChunkGenerator, cx: number, cz: number, budget: () -> ())
	local c = self.config
	local size = c.chunkSize
	local nx = size // VOXEL
	local ny = c.maxHeight // VOXEL
	local originX, originZ = cx * size, cz * size

	-- Heights at voxel column centres, plus one extra column/row for slope.
	local heights = table.create(nx + 1)
	for ix = 1, nx + 1 do
		local row = table.create(nx + 1)
		for iz = 1, nx + 1 do
			row[iz] = self:heightAt(originX + (ix - 0.5) * VOXEL, originZ + (iz - 0.5) * VOXEL)
		end
		heights[ix] = row
		budget()
	end

	-- WriteVoxels arrays are indexed [x][y][z].
	local materials = table.create(nx)
	local occupancy = table.create(nx)
	for ix = 1, nx do
		local matX = table.create(ny)
		local occX = table.create(ny)
		for iy = 1, ny do
			local bottom = (iy - 1) * VOXEL
			local matY = table.create(nx)
			local occY = table.create(nx)
			for iz = 1, nx do
				local h = heights[ix][iz]
				local occ = math.clamp((h - bottom) / VOXEL, 0, 1)
				if occ <= 0 then
					matY[iz] = Enum.Material.Air
					occY[iz] = 0
				elseif bottom + VOXEL >= h then
					local slope = math.max(math.abs(heights[ix + 1][iz] - h), math.abs(heights[ix][iz + 1] - h))
					matY[iz] = surfaceMaterial(h, slope, c.maxHeight)
					occY[iz] = occ
				elseif bottom + VOXEL * 3 >= h then
					matY[iz] = Enum.Material.Ground
					occY[iz] = 1
				else
					matY[iz] = Enum.Material.Rock
					occY[iz] = 1
				end
			end
			matX[iy] = matY
			occX[iy] = occY
		end
		materials[ix] = matX
		occupancy[ix] = occX
		budget()
	end

	local region = Region3.new(
		Vector3.new(originX, 0, originZ),
		Vector3.new(originX + size, c.maxHeight, originZ + size)
	):ExpandToGrid(VOXEL)
	Workspace.Terrain:WriteVoxels(region, VOXEL, materials, occupancy)
end

function ChunkGenerator._pickProp(self: ChunkGenerator, roll: number): PropEntry?
	local props = self.config.props
	if #props == 0 or self._totalWeight <= 0 then
		return nil
	end
	local target = roll * self._totalWeight
	local acc = 0
	for _, p in props do
		acc += p.weight
		if target <= acc then
			return p
		end
	end
	return props[#props]
end

function ChunkGenerator._placeProps(self: ChunkGenerator, cx: number, cz: number, chunkModel: Model, budget: () -> ())
	local c = self.config
	if c.propsPerChunk <= 0 or #c.props == 0 then
		return
	end
	local size = c.chunkSize
	local originX, originZ = cx * size, cz * size
	local rng = Random.new(ChunkGenerator.chunkSeed(c.seed, cx, cz))

	-- Only this chunk's props count for spacing: placement stays deterministic whatever order
	-- neighbouring chunks are generated in. Props keep a radius margin from the chunk edge.
	local overlap = OverlapParams.new()
	overlap.FilterType = Enum.RaycastFilterType.Include
	overlap.FilterDescendantsInstances = { chunkModel }

	for _ = 1, c.propsPerChunk do
		-- Draw every random value for this attempt up front, accepted or not, so the
		-- sequence of rolls is identical across runs.
		local roll = rng:NextNumber()
		local fx = rng:NextNumber()
		local fz = rng:NextNumber()
		local yaw = rng:NextNumber(0, TWO_PI)

		local entry = self:_pickProp(roll)
		if entry then
			local r = entry.radius
			local x = originX + r + fx * (size - 2 * r)
			local z = originZ + r + fz * (size - 2 * r)
			local y = self:heightAt(x, z)
			local slope = math.max(math.abs(self:heightAt(x + VOXEL, z) - y), math.abs(self:heightAt(x, z + VOXEL) - y))
			if slope <= (entry.maxSlope or 2) then
				local probe = CFrame.new(x, y + r, z)
				local hits = Workspace:GetPartBoundsInBox(probe, Vector3.new(r * 2, r * 2, r * 2), overlap)
				if #hits == 0 then
					local prop = entry.template:Clone()
					prop:PivotTo(CFrame.new(x, y, z) * CFrame.Angles(0, yaw, 0))
					prop.Parent = chunkModel
				end
			end
		end
		budget()
	end
end

function ChunkGenerator.generateChunk(self: ChunkGenerator, cx: number, cz: number): Model?
	local key = cx .. "," .. cz
	if self._generated[key] then
		return nil
	end
	local chunkModel = Instance.new("Model")
	chunkModel.Name = ("Chunk_%d_%d"):format(cx, cz)
	-- Stream the chunk's props in/out as one unit (Enum.ModelStreamingMode.Atomic, verified 2026-11-10).
	local ok = pcall(function()
		chunkModel.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	end)
	if not ok then
		warn("ChunkGenerator: could not set ModelStreamingMode on", chunkModel.Name)
	end
	self._generated[key] = chunkModel

	local budget = newBudget(self.config.frameBudgetMs)
	self:_writeTerrain(cx, cz, budget)
	chunkModel.Parent = self._parent -- parent before placing so overlap queries see placed props
	self:_placeProps(cx, cz, chunkModel, budget)
	return chunkModel
end

-- Generates chunks in rings around a world position, nearest first.
function ChunkGenerator.generateAround(self: ChunkGenerator, position: Vector3, radiusChunks: number)
	local size = self.config.chunkSize
	local ccx = math.floor(position.X / size)
	local ccz = math.floor(position.Z / size)
	for ring = 0, radiusChunks do
		for dx = -ring, ring do
			for dz = -ring, ring do
				if math.max(math.abs(dx), math.abs(dz)) == ring then
					self:generateChunk(ccx + dx, ccz + dz)
				end
			end
		end
	end
end

function ChunkGenerator.clearChunk(self: ChunkGenerator, cx: number, cz: number)
	local key = cx .. "," .. cz
	local model = self._generated[key]
	if not model then
		return
	end
	local size = self.config.chunkSize
	local region = Region3.new(
		Vector3.new(cx * size, 0, cz * size),
		Vector3.new(cx * size + size, self.config.maxHeight, cz * size + size)
	):ExpandToGrid(VOXEL)
	Workspace.Terrain:FillRegion(region, VOXEL, Enum.Material.Air)
	model:Destroy()
	self._generated[key] = nil
end

-- Fraction of grid cells reachable from (startX, startZ) when a step between neighbouring
-- cells may climb at most maxStep studs. Use it to reject or patch unwalkable layouts.
function ChunkGenerator.reachableFraction(heights: { { number } }, maxStep: number, startX: number, startZ: number): number
	local nx = #heights
	if nx == 0 then
		return 0
	end
	local nz = #heights[1]
	local visited: { [number]: boolean } = {}
	local queue = { startX, startZ }
	local head = 1
	local count = 0
	visited[(startX - 1) * nz + startZ] = true
	while head <= #queue do
		local x, z = queue[head], queue[head + 1]
		head += 2
		count += 1
		local h = heights[x][z]
		for _, d in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do
			local x2, z2 = x + d[1], z + d[2]
			if x2 >= 1 and x2 <= nx and z2 >= 1 and z2 <= nz then
				local id = (x2 - 1) * nz + z2
				if not visited[id] and math.abs(heights[x2][z2] - h) <= maxStep then
					visited[id] = true
					table.insert(queue, x2)
					table.insert(queue, z2)
				end
			end
		end
	end
	return count / (nx * nz)
end

return ChunkGenerator
