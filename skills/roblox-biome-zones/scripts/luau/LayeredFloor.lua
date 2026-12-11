-- LayeredFloor (ModuleScript in ServerStorage): makes long floors stop looking like one repeating tile.
-- A texture tiles across a whole part, so per-part randomising does nothing inside a 2000-stud Floor. Instead:
--   M.floors(zone)  chops Ground.Floor and every Shelves.Top into ~56 x 56-64 cells (edges on the 8-stud lattice), each
--                   with the 8-stud checker base (Top) + a 64-stud sparse speck overlay at a random offset (ZIndex 2);
--                   also re-tops FloorR, wall Rims and Drips with the zone's base.
--   M.patches(zone) world-space math.noise patch parts (0.2 thick, 4-stud greedy rectangles, no-checker tiles) over the
--                   canyon floor x -60..60, for big organic variation. Skips RiverBed / Lava / SculkStream parts.
-- Reads image ids from attributes on ServerStorage.LayeredFloorTex (a Folder), named in the zone's CFG entry.
-- Add a zone at runtime (no Source edit needed):  M.CFG.MyZone = { base="myzone_base", specks="myzone_specks", seed=71,
--   patches = { {tex="myzone_moss", col=Color3.fromRGB(58,150,136), scale=26, thr=0.38, off=19}, ... } }
-- scale = noise feature size in studs (bigger = bigger blobs), thr = noise cut (higher = fewer patches, ~0.15-0.4),
-- off = noise seed offset so two patch types do not line up. The FIRST matching patch type wins.
local M = {}
local TEX = game.ServerStorage.LayeredFloorTex
local CFG = {
  DeepDark = { base="deep_base", specks="deep_specks", seed=11,
    patches = { {tex="deep_pool", col=Color3.fromRGB(12,38,48), scale=34, thr=0.16, off=0} } },
  NetherWastes = { base="nether_base", specks="nether_specks", seed=23,
    patches = { {tex="nether_soul", col=Color3.fromRGB(92,70,54), scale=46, thr=0.20, off=0},
                {tex="nether_dark", col=Color3.fromRGB(90,26,26), scale=26, thr=0.22, off=57} } },
  WarpedForest = { base="warped_base", specks="warped_specks", seed=37,
    patches = { {tex="warped_red", col=Color3.fromRGB(112,36,34), scale=40, thr=0.22, off=0} } },
}
M.CFG = CFG

local function tex(parent, id, face, s, ou, ov, z, name)
  local t = Instance.new("Texture"); t.Name = name or "Texture"; t.Texture = id; t.Face = face
  t.StudsPerTileU = s; t.StudsPerTileV = s; t.OffsetStudsU = ou or 0; t.OffsetStudsV = ov or 0; t.ZIndex = z or 1
  t.Parent = parent; return t
end
M.tex = tex

-- split a big box part into a grid of cells; cell edges listed explicitly. keeps side textures only on the outer boundary.
local function chop(p, xs, zs, cfg, rng, holder)
  local base, sp = TEX:GetAttribute(cfg.base), TEX:GetAttribute(cfg.specks)
  local cy, sy = p.Position.Y, p.Size.Y
  local x0, x1 = p.Position.X - p.Size.X/2, p.Position.X + p.Size.X/2
  local z0, z1 = p.Position.Z - p.Size.Z/2, p.Position.Z + p.Size.Z/2
  local n = 0
  for i = 1, #xs - 1 do
    for j = 1, #zs - 1 do
      local a, b, c, d = xs[i], xs[i+1], zs[j], zs[j+1]
      local q = p:Clone()
      for _, ch in ipairs(q:GetChildren()) do
        if ch:IsA("Texture") then
          local f = ch.Face
          local keep = (f == Enum.NormalId.Bottom)
            or (f == Enum.NormalId.Left and math.abs(a - x0) < 0.01) or (f == Enum.NormalId.Right and math.abs(b - x1) < 0.01)
            or (f == Enum.NormalId.Front and math.abs(c - z0) < 0.01) or (f == Enum.NormalId.Back and math.abs(d - z1) < 0.01)
          if not keep then ch:Destroy() end
        end
      end
      q.Size = Vector3.new(b - a, sy, d - c)
      q.CFrame = CFrame.new((a + b)/2, cy, (c + d)/2)
      q.Name = p.Name .. "Cell"
      tex(q, base, Enum.NormalId.Top, 8, 0, 0, 1, "Base")
      tex(q, sp, Enum.NormalId.Top, 64, rng:NextInteger(0, 63), rng:NextInteger(0, 63), 2, "Specks")
      q.Parent = holder; n += 1
    end
  end
  p:Destroy()
  return n
end

local function zcuts(z0, z1, rng)
  local t, z = {z0}, z0
  while z1 - z > 72 do z += (rng:NextNumber() < 0.5 and 56 or 64); table.insert(t, z) end
  table.insert(t, z1); return t
end

local function swapTop(p, cfg, rng, specks)
  for _, ch in ipairs(p:GetChildren()) do
    if ch:IsA("Texture") and ch.Face == Enum.NormalId.Top then ch:Destroy() end
  end
  tex(p, TEX:GetAttribute(cfg.base), Enum.NormalId.Top, 8, 0, 0, 1, "Base")
  if specks then tex(p, TEX:GetAttribute(cfg.specks), Enum.NormalId.Top, 64, rng:NextInteger(0,63), rng:NextInteger(0,63), 2, "Specks") end
end

function M.floors(zoneName)
  local cfg = CFG[zoneName]; local A = workspace.Areas[zoneName]
  local rng = Random.new(cfg.seed)
  local G = A.Ground
  local fl = G:FindFirstChild("Floor")
  local cells = 0
  if fl then
    local z0, z1 = fl.Position.Z - fl.Size.Z/2, fl.Position.Z + fl.Size.Z/2
    local x0, x1 = fl.Position.X - fl.Size.X/2, fl.Position.X + fl.Size.X/2   -- -130 .. 32
    local xs = {x0, x1 - 112, x1 - 56, x1}
    local holder = Instance.new("Folder"); holder.Name = "FloorCells"
    cells += chop(fl, xs, zcuts(z0, z1, rng), cfg, rng, holder)
    holder.Parent = G
  end
  task.wait()
  local shelves = A:FindFirstChild("Shelves")
  for _, top in ipairs(shelves and shelves:GetChildren() or {}) do
    if top.Name == "Top" and top:IsA("BasePart") then
      local z0, z1 = top.Position.Z - top.Size.Z/2, top.Position.Z + top.Size.Z/2
      local x0, x1 = top.Position.X - top.Size.X/2, top.Position.X + top.Size.X/2
      local xs = top.Position.X > 0 and {x0, x0 + 56, x0 + 112, x1} or {x0, x1 - 112, x1 - 56, x1}
      local holder = Instance.new("Folder"); holder.Name = "TopCells"
      cells += chop(top, xs, zcuts(z0, z1, rng), cfg, rng, holder)
      holder.Parent = shelves
      task.wait()
    end
  end
  local swapped = 0
  for _, p in ipairs(G:GetChildren()) do
    if p.Name == "FloorR" then swapTop(p, cfg, rng, true); swapped += 1 end
  end
  task.wait()
  for i, p in ipairs(A.Walls:GetDescendants()) do
    if p:IsA("BasePart") and (p.Name:find("Rim") or p.Name == "Drip") then
      swapTop(p, cfg, rng, p.Name ~= "Drip"); swapped += 1
    end
    if i % 800 == 0 then task.wait() end
  end
  return ("cells %d, swapped %d"):format(cells, swapped)
end

-- world-space noise patches on the canyon floor (x -60..60), skipping the river
function M.patches(zoneName)
  local cfg = CFG[zoneName]; local A = workspace.Areas[zoneName]
  local G = A.Ground
  local old = G:FindFirstChild("Patches"); if old then old:Destroy() end
  local z0, z1 = 1e9, -1e9
  for _, c in ipairs(G.FloorCells:GetChildren()) do z0 = math.min(z0, c.Position.Z - c.Size.Z/2); z1 = math.max(z1, c.Position.Z + c.Size.Z/2) end
  -- river extent per 4-stud row
  local river = {}
  for _, p in ipairs(G:GetChildren()) do
    if p.Name == "RiverBed" or p.Name == "Lava" or p.Name == "SculkStream" then
      local a, b = p.Position.X - p.Size.X/2 - 4, p.Position.X + p.Size.X/2 + 4
      for z = math.floor((p.Position.Z - p.Size.Z/2 - z0)/4) - 1, math.ceil((p.Position.Z + p.Size.Z/2 - z0)/4) + 1 do
        local r = river[z]; if r then r[1] = math.min(r[1], a); r[2] = math.max(r[2], b) else river[z] = {a, b} end
      end
    end
  end
  local X0, NX, NZ = -60, 30, math.floor((z1 - z0)/4)
  local grid = {}
  local seed = cfg.seed * 13.37
  for j = 0, NZ - 1 do
    local row = {}; grid[j] = row
    local wz = z0 + j*4 + 2
    local r = river[j]
    for i = 0, NX - 1 do
      local wx = X0 + i*4 + 2
      local v = 0
      if not (r and wx > r[1] and wx < r[2]) then
        for k, pc in ipairs(cfg.patches) do
          local s = pc.scale
          local n = math.noise(wx/s, wz/s, seed + pc.off) + 0.45*math.noise(wx/(s*0.4), wz/(s*0.4), seed + pc.off + 9.1) + 0.2*math.noise(wx/(s*0.15), wz/(s*0.15), seed + pc.off + 3.3)
          if n > pc.thr then v = k break end
        end
      end
      row[i] = v
    end
  end
  -- greedy rectangles
  local folder = Instance.new("Folder"); folder.Name = "Patches"
  local used, n = {}, 0
  for j = 0, NZ - 1 do used[j] = {} end
  local pending = Instance.new("Folder")
  for j = 0, NZ - 1 do
    for i = 0, NX - 1 do
      local v = grid[j][i]
      if v > 0 and not used[j][i] then
        local w = 1
        while i + w < NX and grid[j][i+w] == v and not used[j][i+w] do w += 1 end
        local h = 1
        local ok = true
        while ok and j + h < NZ do
          for ii = i, i + w - 1 do if grid[j+h][ii] ~= v or used[j+h][ii] then ok = false break end end
          if ok then h += 1 end
        end
        for jj = j, j + h - 1 do for ii = i, i + w - 1 do used[jj][ii] = true end end
        local pc = cfg.patches[v]
        local p = Instance.new("Part")
        p.Name = "Patch"; p.Anchored = true; p.CanCollide = false; p.CanTouch = false; p.CanQuery = false; p.CastShadow = false
        p.Material = Enum.Material.SmoothPlastic; p.Color = pc.col
        p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
        p.Size = Vector3.new(w*4, 0.2, h*4)
        p.CFrame = CFrame.new(X0 + i*4 + w*2, -23.9, z0 + j*4 + h*2)
        tex(p, TEX:GetAttribute(pc.tex), Enum.NormalId.Top, 8, 0, 0, 1, "Base")
        tex(p, TEX:GetAttribute(cfg.specks), Enum.NormalId.Top, 64, math.random(0,63), math.random(0,63), 2, "Specks")
        p.Parent = pending; n += 1
        if n % 300 == 0 then pending.Parent = folder; pending = Instance.new("Folder"); pending.Name = "P"; task.wait() end
      end
    end
  end
  pending.Name = "P"; pending.Parent = folder
  folder.Parent = G
  return ("patches %d over %dx%d cells"):format(n, NX, NZ)
end
return M
