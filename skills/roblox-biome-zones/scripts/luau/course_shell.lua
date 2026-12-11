-- course_shell.lua (run in Studio Edit with execute_luau): builds Workspace.CourseShell, a cheap stand-in for the
-- throw course (floor, terraced canyon walls and their tops, in the real colours) that never streams out
-- (ModelStreamingMode Persistent). Max-power throws fly 11 km in ~10 s, faster than streaming can deliver the ~40K
-- detailed parts, so without it the far zones showed as empty void until they loaded. Every part sits a little behind
-- the real geometry, so the real map covers it as soon as it arrives. Re-run after changing the course.
local SL = 40                                   -- slice length along the course (studs)
local Z0, Z1 = 62, 11180
local BANDS = { 0, 20, 45, 80, 130, 190 }       -- wall band edges, studs outward from the canyon wall
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Include
params.FilterDescendantsInstances = { workspace.Areas }
local function ray(o, d) return workspace:Raycast(o, d, params) end
local function q(c) return string.format("%d,%d,%d", c.R * 255 + 0.5, c.G * 255 + 0.5, c.B * 255 + 0.5) end

local old = workspace:FindFirstChild("CourseShell")
if old then old:Destroy() end
local shell = Instance.new("Model")
shell.Name = "CourseShell"
shell.ModelStreamingMode = Enum.ModelStreamingMode.Persistent

-- sample every slice
local slices = {}
for z = Z0, Z1 - 1, SL do
	local zc = z + SL / 2
	local f = ray(Vector3.new(0, 300, zc), Vector3.new(0, -600, 0))
	local fy = f and f.Position.Y or -24
	local s = { z = z, floor = { y = math.floor(fy + 0.5), col = f and f.Instance.Color or Color3.new(0.4, 0.7, 0.2) }, sides = {} }
	for _, dir in ipairs({ -1, 1 }) do
		local w = ray(Vector3.new(0, fy + 6, zc), Vector3.new(dir * 400, 0, 0))
		local wx = w and w.Position.X or dir * 60
		local body = w and w.Instance.Color or Color3.new(0.5, 0.35, 0.2)
		local bands, lastTop, lastCol = {}, fy + 40, body
		for b = 1, #BANDS - 1 do
			local mid = wx + dir * (BANDS[b] + BANDS[b + 1]) / 2
			local t = ray(Vector3.new(mid, 500, zc), Vector3.new(0, -900, 0))
			local top = t and t.Position.Y or lastTop
			local col = t and t.Instance.Color or lastCol
			top = math.max(top, fy + 2)
			lastTop, lastCol = top, col
			bands[b] = { top = math.floor(top / 2 + 0.5) * 2, col = col }
		end
		s.sides[dir] = { wx = math.floor(wx + 0.5), body = body, bands = bands }
	end
	table.insert(slices, s)
	if #slices % 40 == 0 then task.wait() end
end

local count = 0
local function part(name, size, pos, col, parent)
	local p = Instance.new("Part")
	p.Name = name; p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false
	p.Material = Enum.Material.SmoothPlastic; p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
	p.Size = size; p.Position = pos; p.Color = col; p.Parent = parent
	count += 1
	return p
end

-- merge runs of slices that look the same into one long part
local function runs(key)
	local out, cur = {}, nil
	for _, s in ipairs(slices) do
		local k = key(s)
		if cur and cur.k == k then cur.z1 = s.z + SL
		else cur = { k = k, z0 = s.z, z1 = s.z + SL, s = s }; table.insert(out, cur) end
	end
	return out
end

local folder = Instance.new("Folder"); folder.Name = "Floor"; folder.Parent = shell
for _, r in ipairs(runs(function(s) return s.floor.y .. "|" .. q(s.floor.col) .. "|" .. s.sides[-1].wx .. "|" .. s.sides[1].wx end)) do
	local s = r.s
	local l, rr = s.sides[-1].wx, s.sides[1].wx
	part("Floor", Vector3.new(rr - l + 2, 2, r.z1 - r.z0), Vector3.new((l + rr) / 2, s.floor.y - 1.4, (r.z0 + r.z1) / 2), s.floor.col, folder)
end
for _, dir in ipairs({ -1, 1 }) do
	local side = Instance.new("Folder"); side.Name = dir < 0 and "WallLeft" or "WallRight"; side.Parent = shell
	for b = 1, #BANDS - 1 do
		for _, r in ipairs(runs(function(s)
			local sd = s.sides[dir]; local bd = sd.bands[b]
			return sd.wx .. "|" .. bd.top .. "|" .. q(bd.col) .. "|" .. q(sd.body) .. "|" .. s.floor.y
		end)) do
			local s = r.s; local sd = s.sides[dir]; local bd = sd.bands[b]
			local inner = sd.wx + dir * (BANDS[b] + 0.6)
			local outer = sd.wx + dir * BANDS[b + 1]
			local x = (inner + outer) / 2
			local w = math.abs(outer - inner)
			local zc, zl = (r.z0 + r.z1) / 2, r.z1 - r.z0
			local bottom, top = s.floor.y - 2, bd.top - 0.4
			if top - 2 > bottom then
				part("Body", Vector3.new(w, top - 2 - bottom, zl), Vector3.new(x, (bottom + top - 2) / 2, zc), sd.body, side)
			end
			part("Cap", Vector3.new(w, 2, zl), Vector3.new(x, top - 1, zc), bd.col, side)
		end
		task.wait()
	end
end
shell.Parent = workspace
return "CourseShell parts: " .. count .. " from " .. #slices .. " slices"
