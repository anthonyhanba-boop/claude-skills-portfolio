--!nocheck
-- Export every script in a Roblox place file (.rbxl / .rbxlx) to Rojo-style files plus a
-- sourcemap.json built from the real instance tree, so luau-lsp resolves require() exactly.
-- Only scripts and their ancestors are written; parts, meshes and the rest of the map are skipped.
--
-- Usage: lune run export_place.luau <place.rbxl> <out_dir> [--skip Pattern ...]
--   --skip takes Lua patterns matched against instance names; a match skips that whole subtree
--   (default skips "^Backup_" so ServerStorage backup copies don't drown the report).

local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")

local args = process.args
local placePath, outDir = args[1], args[2]
if not placePath or not outDir then
	print("usage: lune run export_place.luau <place.rbxl> <out_dir> [--skip Pattern ...]")
	process.exit(2)
end

local skips = {}
local i = 3
while i <= #args do
	if args[i] == "--skip" and args[i + 1] then
		table.insert(skips, args[i + 1])
		i += 2
	else
		i += 1
	end
end
if #skips == 0 then
	skips = { "^Backup_" }
end

local SERVICES = {
	"Workspace", "ReplicatedFirst", "ReplicatedStorage", "ServerScriptService", "ServerStorage",
	"StarterGui", "StarterPack", "StarterPlayer", "Lighting", "SoundService", "Teams", "Chat",
	"TextChatService", "MaterialService",
}
local SUFFIX = { Script = ".server.luau", LocalScript = ".client.luau", ModuleScript = ".luau" }

local game = roblox.deserializePlace(fs.readFile(placePath))

local function skipped(inst)
	for _, p in skips do
		if string.find(inst.Name, p) then
			return true
		end
	end
	return false
end

local function isScript(inst)
	return SUFFIX[inst.ClassName] ~= nil
end

-- does this subtree contain any script (respecting skips)?
local hasScriptCache = {}
local function hasScript(inst)
	local cached = hasScriptCache[inst]
	if cached ~= nil then
		return cached
	end
	local result = false
	if not skipped(inst) then
		if isScript(inst) then
			result = true
		else
			for _, c in inst:GetChildren() do
				if hasScript(c) then
					result = true
					break
				end
			end
		end
	end
	hasScriptCache[inst] = result
	return result
end

local function safe(name)
	local n = string.gsub(name, '[<>:"/\\|%?%*%c]', "_")
	n = string.gsub(n, "^[%s%.]+", "")
	n = string.gsub(n, "[%s%.]+$", "")
	if n == "" then
		n = "_"
	end
	return string.sub(n, 1, 80)
end

local count, bytes = 0, 0
local index = {}

local function scriptChildren(inst)
	local out = {}
	for _, c in inst:GetChildren() do
		if hasScript(c) then
			table.insert(out, c)
		end
	end
	return out
end

local function export(inst, dir, studioPath)
	local node = { name = inst.Name, className = inst.ClassName }
	local kids = scriptChildren(inst)
	local used = {}
	local function uniq(name)
		local base, k, n = name, 2, name
		while used[string.lower(n)] do
			n = base .. "~" .. k
			k += 1
		end
		used[string.lower(n)] = true
		return n
	end

	if isScript(inst) then
		local file
		if #kids > 0 then
			fs.writeDir(outDir .. "/" .. dir)
			file = dir .. "/init" .. SUFFIX[inst.ClassName]
		else
			file = dir .. SUFFIX[inst.ClassName]
		end
		local src = inst.Source or ""
		fs.writeFile(outDir .. "/" .. file, src)
		count += 1
		bytes += #src
		node.filePaths = { file }
		index[file] = studioPath
	elseif #kids > 0 then
		fs.writeDir(outDir .. "/" .. dir)
	end

	if #kids > 0 then
		if isScript(inst) then
			fs.writeDir(outDir .. "/" .. dir)
		end
		node.children = {}
		for _, c in kids do
			table.insert(node.children, export(c, dir .. "/" .. uniq(safe(c.Name)), studioPath .. "." .. c.Name))
		end
	end
	return node
end

if fs.isDir(outDir) then
	fs.removeDir(outDir)
end
fs.writeDir(outDir)

local root = { name = "Game", className = "DataModel", children = {} }
for _, svcName in SERVICES do
	local ok, svc = pcall(function()
		return game:GetService(svcName)
	end)
	if ok and svc and hasScript(svc) then
		table.insert(root.children, export(svc, svcName, "game." .. svcName))
	end
end

fs.writeFile(outDir .. "/sourcemap.json", serde.encode("json", root))
fs.writeFile(outDir .. "/studio_index.json", serde.encode("json", index, true))
print(string.format("exported %d scripts (%d KB) to %s; skipped subtrees matching: %s", count, bytes // 1024, outDir,
	table.concat(skips, ", ")))
