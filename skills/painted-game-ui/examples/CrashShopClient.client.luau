--!strict
-- CrashShopClient (StarterPlayerScripts): the Robux SHOP as its own painted window.
-- Art: all ours (shopart/kit.py + icons.py), ids in Catalog.shopArt. Layout + motion spec: SHOP_SPEC.md / gh_research FINDINGS.
-- Opened by ThrowHUD.OpenCrashShop (the Gear case SHOP tab, the HUD Shop square, OpenCrashWorks("Robux")).
-- The client only asks Roblox to show a purchase prompt; every grant happens on the server (ProcessReceipt / pass check).
-- Prices always come from Roblox. An id of 0 means "not created yet" and shows SOON. Nothing is crossed out or invented.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local MarketplaceService = game:GetService("MarketplaceService")
local GuiService = game:GetService("GuiService")
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local player = Players.LocalPlayer
local config = require(ReplicatedStorage:WaitForChild("CrashWorks"):WaitForChild("Catalog")) :: any
local Action = ReplicatedStorage:WaitForChild("ThrowRemotes"):WaitForChild("Action") :: RemoteEvent
local playerGui = player:WaitForChild("PlayerGui") :: PlayerGui
local throwHud = playerGui:WaitForChild("ThrowHUD") :: ScreenGui
local ART = config.shopArt

local INK = Color3.fromRGB(24, 22, 38)
local WHITE = Color3.new(1, 1, 1)
local YELLOW = Color3.fromRGB(255, 226, 60)
local LIME = Color3.fromRGB(156, 255, 74)
local heavy = Font.new("rbxasset://fonts/families/BuilderSans.json", Enum.FontWeight.ExtraBold, Enum.FontStyle.Italic)
local W, H = 1024, 736 -- design size = the painted frame

---------------------------------------------------------------- helpers
local function obj(kind: string, parent: Instance?, props: { [string]: any }): any
	local o = Instance.new(kind)
	for k, v in props do (o :: any)[k] = v end
	o.Parent = parent
	return o
end
local px = UDim2.fromOffset
local function comma(n: number): string
	local s = tostring(math.floor(n))
	local out = s:reverse():gsub("(%d%d%d)", "%1,"):reverse()
	return (out:gsub("^,", ""))
end
local function motionOK(): boolean
	return GuiService.ReducedMotionEnabled ~= true
end
local function tween(o: Instance, t: number, goal: { [string]: any }, style: Enum.EasingStyle?, dir: Enum.EasingDirection?): Tween
	local tw = TweenService:Create(o, TweenInfo.new(t, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out), goal)
	tw:Play()
	return tw
end
-- text with the role-based ink stroke (FINDINGS: pill 2, generic 2.6, button 3, banner 3.5, title 4)
local function label(parent: Instance, name: string, text: string, x: number, y: number, w: number, h: number, size: number, stroke: number, color: Color3?, align: Enum.TextXAlignment?): TextLabel
	local t = obj("TextLabel", parent, { Name = name, BackgroundTransparency = 1, Position = px(x, y), Size = px(w, h), Text = text, RichText = true,
		FontFace = heavy, TextSize = size, TextColor3 = color or WHITE, TextXAlignment = align or Enum.TextXAlignment.Center, ZIndex = 6 })
	obj("UIStroke", t, { Color = INK, Thickness = stroke, LineJoinMode = Enum.LineJoinMode.Round })
	return t
end
local function image(parent: Instance, name: string, img: string, x: number, y: number, w: number, h: number, z: number?): ImageLabel
	return obj("ImageLabel", parent, { Name = name, BackgroundTransparency = 1, Image = img, Position = px(x, y), Size = px(w, h), ZIndex = z or 4, ScaleType = Enum.ScaleType.Fit })
end
-- item art: own image, or a cell of the gear sheet
local function itemArt(parent: Instance, i: any, x: number, y: number, s: number, z: number): ImageLabel
	local img = image(parent, "Art", "", x, y, s, s, z)
	if i.image then
		img.Image = i.image
	else
		local cols = i.sheet == 1 and 6 or 4
		local cell = i.sheet == 1 and 160 or 240
		img.Image = config.images[i.sheet + 1]
		img.ImageRectOffset = Vector2.new((i.art % cols) * cell, math.floor(i.art / cols) * cell)
		img.ImageRectSize = Vector2.new(cell, cell)
	end
	return img
end

---------------------------------------------------------------- window
local gui = obj("ScreenGui", playerGui, { Name = "CrashShopHUD", ResetOnSpawn = false, IgnoreGuiInset = true, ZIndexBehavior = Enum.ZIndexBehavior.Sibling, DisplayOrder = 8, Enabled = false })
local shade = obj("TextButton", gui, { Name = "Shade", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(10, 10, 22), BackgroundTransparency = 0.45, Text = "", AutoButtonColor = false, Selectable = false })
local window = obj("Frame", gui, { Name = "Window", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = px(W, H), BackgroundTransparency = 1 })
local fit = obj("UIScale", window, { Name = "Fit" })
local pop = obj("Frame", window, { Name = "Pop", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
local popScale = obj("UIScale", pop, { Name = "PopScale" })
-- warm halo behind the frame
local halo = image(pop, "Halo", ART.glow, -150, -120, W + 300, H + 260, 0)
halo.ScaleType = Enum.ScaleType.Stretch
halo.ImageColor3 = Color3.fromRGB(255, 168, 40)
halo.ImageTransparency = 0.35
local frame = image(pop, "Frame", ART.frame, 0, 0, W, H, 1)
frame.ScaleType = Enum.ScaleType.Stretch

-- title on the painted plate (plate spans x 100..505, y 15..107)
local title = label(pop, "Title", "CRASH SHOP", 150, 22, 340, 78, 58, 4, WHITE)
title.ZIndex = 8
obj("UIGradient", title, { Rotation = 90, Color = ColorSequence.new(Color3.fromRGB(255, 255, 255), Color3.fromRGB(255, 226, 120)) })
local badge = image(pop, "TitleIcon", ART.warn, 40, -14, 104, 104, 9)
badge.Rotation = -10

-- GEAR (back to the gear case) and X
local function button(parent: Instance, name: string, art: string, x: number, y: number, w: number, h: number, z: number): (ImageButton, UIScale)
	local b = obj("ImageButton", parent, { Name = name, BackgroundTransparency = 1, Image = art, ScaleType = Enum.ScaleType.Slice, SliceCenter = Rect.new(48, 40, 208, 74),
		AnchorPoint = Vector2.new(0.5, 0.5), Position = px(x + w / 2, y + h / 2), Size = px(w, h), ZIndex = z, AutoButtonColor = false })
	local s = obj("UIScale", b, { Name = "Press" })
	local hover = false
	local function settle() tween(s, 0.12, { Scale = hover and 1.05 or 1 }, Enum.EasingStyle.Back) end
	b.MouseEnter:Connect(function() hover = true tween(s, 0.08, { Scale = 1.05 }) end)
	b.MouseLeave:Connect(function() hover = false tween(s, 0.08, { Scale = 1 }) end)
	b.SelectionGained:Connect(function() hover = true tween(s, 0.08, { Scale = 1.05 }) end)
	b.SelectionLost:Connect(function() hover = false tween(s, 0.08, { Scale = 1 }) end)
	b.MouseButton1Down:Connect(function() tween(s, 0.05, { Scale = 0.92 }) end)
	b.MouseButton1Up:Connect(settle)
	b.Activated:Connect(settle)
	return b, s
end
local close = button(pop, "Close", ART.btnRed, 936, -8, 92, 84, 12)
label(close, "X", "X", 0, -4, 92, 84, 50, 4).ZIndex = 13
local gearBack = button(pop, "Gear", ART.btnSteel, 540, 52, 150, 58, 8)
label(gearBack, "Text", "GEAR", 0, 0, 150, 54, 30, 3).ZIndex = 9

-- decor stickers that break the frame
local DUMMY_X, DUMMY_Y = W - 52, 330
local dummy = image(pop, "Dummy", ART.dummy, DUMMY_X, DUMMY_Y, 150, 150, 9)
dummy.Rotation = -8
local coneL = image(pop, "ConeL", ART.cone, -44, 600, 120, 120, 9)
coneL.Rotation = -10
local coneR = image(pop, "ConeR", ART.cone, 940, 612, 104, 104, 9)
coneR.Rotation = 12
local beaconGlow = image(pop, "BeaconGlow", ART.glow, 940, 150, 140, 140, 8)
beaconGlow.ImageColor3 = Color3.fromRGB(255, 170, 30)
local beacon = image(pop, "Beacon", ART.beacon, 975, 112, 70, 120, 9)
beacon.AnchorPoint = Vector2.new(0.5, 0)
beacon.Position = px(1010, 112)

-- the scrolling well (painted well spans x 48..976, y 118..688)
local store = obj("ScrollingFrame", pop, { Name = "Store", Position = px(58, 126), Size = px(908, 556), BackgroundTransparency = 1, BorderSizePixel = 0,
	ScrollBarThickness = 8, ScrollBarImageColor3 = Color3.fromRGB(255, 200, 40), CanvasSize = px(0, 0), ScrollingDirection = Enum.ScrollingDirection.Y,
	ElasticBehavior = Enum.ElasticBehavior.Always, ZIndex = 3, ClipsDescendants = true, Selectable = false })

---------------------------------------------------------------- shop building blocks
local spinning: { { img: ImageLabel, speed: number } } = {}
local cards: { UIScale } = {}
local prices: { [string]: number } = {}
local productPrices: { [string]: number } = {}
local build: () -> ()

local function card(name: string, x: number, y: number, w: number, h: number, face: string): (Frame, ImageLabel)
	local holder = obj("Frame", store, { Name = name, Position = px(x + w / 2, y + h / 2), AnchorPoint = Vector2.new(0.5, 0.5), Size = px(w, h), BackgroundTransparency = 1, ZIndex = 3 })
	table.insert(cards, obj("UIScale", holder, { Name = "Cascade" }))
	local shadow = obj("Frame", holder, { Name = "Shadow", Position = px(0, 7), Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(6, 6, 14), BackgroundTransparency = 0.35, ZIndex = 2 })
	obj("UICorner", shadow, { CornerRadius = UDim.new(0, 16) })
	local rim = obj("Frame", holder, { Name = "Rim", Size = UDim2.fromScale(1, 1), BackgroundColor3 = INK, ZIndex = 3 })
	obj("UICorner", rim, { CornerRadius = UDim.new(0, 16) })
	local f = obj("ImageLabel", holder, { Name = "Face", Position = px(4, 4), Size = UDim2.new(1, -8, 1, -8), Image = face, ScaleType = Enum.ScaleType.Crop,
		BackgroundTransparency = 1, ZIndex = 3, ClipsDescendants = true })
	obj("UICorner", f, { CornerRadius = UDim.new(0, 13) })
	obj("UIStroke", f, { ApplyStrokeMode = Enum.ApplyStrokeMode.Border, Color = Color3.fromRGB(255, 214, 70), Thickness = 3 })
	return holder, f
end
local function rays(parent: Instance, cx: number, cy: number, size: number, transparency: number, speed: number)
	local r = image(parent, "Rays", ART.rays, cx - size / 2, cy - size / 2, size, size, 3)
	r.ImageTransparency = transparency
	table.insert(spinning, { img = r, speed = speed })
	local g = image(parent, "Glow", ART.glow, cx - size * 0.32, cy - size * 0.32, size * 0.64, size * 0.64, 3)
	g.ImageTransparency = 0.25
end
local function shine(face: ImageLabel)
	local band = obj("Frame", face, { Name = "Shine", Size = UDim2.fromScale(1, 1), BackgroundColor3 = WHITE, BackgroundTransparency = 0, ZIndex = 5 })
	local g = obj("UIGradient", band, { Rotation = 30, Offset = Vector2.new(-1, 0),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.42, 1), NumberSequenceKeypoint.new(0.5, 0.55),
			NumberSequenceKeypoint.new(0.58, 1), NumberSequenceKeypoint.new(1, 1) }) })
	task.spawn(function()
		while band.Parent do
			if gui.Enabled and motionOK() then
				g.Offset = Vector2.new(-1, 0)
				tween(g, 0.7, { Offset = Vector2.new(1, 0) }, Enum.EasingStyle.Quad, Enum.EasingDirection.InOut)
			end
			task.wait(3.2)
		end
	end)
end
local function soon(b: GuiObject)
	-- lihfolk-ignore: findfirstchild-chain (nil-checked on the next line)
	local s = b:FindFirstChild("Press") :: UIScale?
	if not s or not motionOK() then return end
	local x0 = b.Position
	for _, dx in { -5, 5, -3, 3, 0 } do
		b.Position = x0 + px(dx, 0)
		task.wait(0.04)
	end
	b.Position = x0
end
-- price pill: green with our glyph + price, yellow OWNED, steel SOON
local function price(parent: Instance, x: number, y: number, w: number, h: number, amount: number?, status: string?, onPress: (GuiObject) -> ())
	local art = if status == "OWNED" or status == "EQUIPPED" then ART.btnYellow elseif status == "EQUIP" then ART.btnGreen elseif amount then ART.btnGreen else ART.btnSteel
	local b = button(parent, "Price", art, x, y, w, h, 7)
	local text = status or (amount and comma(amount)) or "SOON"
	if amount and not status then
		local g = image(b, "Glyph", ART.glyph, 0, 0, h * 0.62, h * 0.62, 8)
		g.AnchorPoint = Vector2.new(0, 0.5)
		local t = label(b, "Amount", text, 0, 0, w, h - 6, math.floor(h * 0.6), 3)
		t.ZIndex = 8
		-- centre glyph + number together
		task.defer(function()
			local tw = t.TextBounds.X
			local gw = h * 0.62
			local total = gw + 6 + tw
			g.Position = UDim2.new(0.5, -total / 2, 0.5, -3)
			t.Position = px((w - total) / 2 + gw + 6 - (w - tw) / 2, 0)
		end)
	else
		label(b, "Amount", text, 0, 0, w, h - 6, math.floor(h * (status and 0.5 or 0.56)), 3).ZIndex = 8
	end
	b.Activated:Connect(function() onPress(b) end)
	return b
end
local function header(y: number, text: string)
	local ribbon = obj("ImageLabel", store, { Name = "Header_" .. text, BackgroundTransparency = 1, Image = ART.ribbon, ScaleType = Enum.ScaleType.Slice,
		SliceCenter = Rect.new(60, 20, 452, 56), Position = px(454 - 190, y), Size = px(380, 60), ZIndex = 4 })
	label(ribbon, "Text", text, 0, -2, 380, 56, 32, 3.5).ZIndex = 5
	-- hazard tape runs out to both edges, a beacon hangs at each end
	for side = -1, 1, 2 do
		local tape = obj("Frame", store, { Name = "Tape", BorderSizePixel = 0, BackgroundColor3 = WHITE, ZIndex = 3,
			Position = px(side < 0 and 24 or 644, y + 22), Size = px(240, 16), Rotation = side * -1.5 })
		local kp = {}
		local n = 8
		for k = 0, n - 1 do
			local c = if k % 2 == 0 then Color3.fromRGB(255, 200, 30) else Color3.fromRGB(34, 30, 42)
			table.insert(kp, ColorSequenceKeypoint.new(k / n, c))
			table.insert(kp, ColorSequenceKeypoint.new(math.min(1, (k + 1) / n - 0.001), c))
		end
		kp[#kp] = ColorSequenceKeypoint.new(1, kp[#kp].Value)
		obj("UIGradient", tape, { Color = ColorSequence.new(kp), Rotation = 0 })
		obj("UIStroke", tape, { Color = INK, Thickness = 3 })
		local b = image(store, "Beacon", ART.beacon, side < 0 and 6 or 870, y + 14, 34, 58, 5)
		b.Rotation = side * 6
	end
end

---------------------------------------------------------------- state
local function owned(id: string): boolean
	return player:GetAttribute("Own_" .. id) == true
end
local function buyPass(key: string): (GuiObject) -> ()
	return function(b: GuiObject)
		local id = config.passes[key] or 0
		if owned(key) then return end
		if id <= 0 or not prices[key] then task.spawn(soon, b) return end
		MarketplaceService:PromptGamePassPurchase(player, id)
	end
end
local function passState(key: string): (number?, string?)
	if owned(key) then return nil, "OWNED" end
	local id = config.passes[key] or 0
	if id <= 0 then return nil, nil end
	return prices[key], nil
end

---------------------------------------------------------------- layout
build = function()
	for _, c in store:GetChildren() do if c:IsA("GuiObject") then c:Destroy() end end
	table.clear(spinning)
	table.clear(cards)
	local CW = 880
	local X0 = 14
	local y = 22

	-- HERO: starter pack (orange, rays, shine, crate breaking the corner)
	local sp = config.starter
	local hero, heroFace = card("Hero", X0, y, CW, 236, ART.cardOrange)
	rays(heroFace, 118, 116, 420, 0.35, 20)
	shine(heroFace)
	local crate = image(hero, "Crate", ART.starter, -26, -34, 236, 236, 6)
	crate.Rotation = -6
	label(hero, "Title", '<font color="#FFFFFF">STARTER</font> PACK', 214, 8, 420, 56, 44, 3.5, YELLOW, Enum.TextXAlignment.Left)
	local pill = obj("Frame", hero, { Name = "OneTime", Position = px(CW - 176, 16), Size = px(158, 38), BackgroundColor3 = Color3.fromRGB(20, 12, 30), BackgroundTransparency = 0.25, ZIndex = 6 })
	obj("UICorner", pill, { CornerRadius = UDim.new(1, 0) })
	label(pill, "Text", "ONE TIME!", 0, 0, 158, 38, 22, 2, YELLOW).ZIndex = 7
	local tileFaces = { ART.cardBlue, ART.cardMagenta, ART.cardPurple, ART.cardGreen }
	local tiles: { { art: any, text: string } } = {}
	for _, id in sp.items do
		local it = config.byId[id]
		if it then table.insert(tiles, { art = it, text = string.upper(it.name) }) end
	end
	table.insert(tiles, { art = { image = ART.cash_m }, text = "$" .. comma(sp.cash) })
	for k, t in tiles do
		local tx = 218 + (k - 1) * 146
		local tile = obj("ImageLabel", hero, { Name = "Tile" .. k, Position = px(tx, 60), Size = px(136, 104), Image = tileFaces[(k - 1) % 4 + 1], ScaleType = Enum.ScaleType.Crop,
			BackgroundTransparency = 1, ZIndex = 5 })
		obj("UICorner", tile, { CornerRadius = UDim.new(0, 12) })
		obj("UIStroke", tile, { ApplyStrokeMode = Enum.ApplyStrokeMode.Border, Color = INK, Thickness = 3.5 })
		itemArt(tile, t.art, 26, 0, 84, 6)
		local l = label(tile, "Name", t.text, 2, 74, 132, 28, 19, 2.6)
		l.TextScaled = true
		obj("UITextSizeConstraint", l, { MaxTextSize = 19 })
	end
	local hp, hs = passState("starter")
	price(hero, 218, 172, 300, 56, hp, hs, buyPass("starter"))
	label(hero, "Line", "Once per account.\nYours forever.", 538, 172, 320, 52, 21, 2.4, WHITE, Enum.TextXAlignment.Left)
	y += 236 + 26

	-- GAMEPASSES
	header(y, "GAMEPASSES")
	y += 60 + 18
	local passes = {
		{ key = "x2cash", face = ART.cardOrange, art = ART.x2cash, a = "2X", b = "CASH", line = 'Earn <font color="#9CFF4A">2x</font> cash every throw!' },
		{ key = "x2str", face = ART.cardBlue, art = ART.x2str, a = "2X", b = "STRENGTH", line = 'Train <font color="#9CFF4A">2x</font> faster, throw further!' },
	}
	for k, p in passes do
		local px0 = X0 + (k - 1) * (CW / 2 + 8)
		local w = CW / 2 - 8
		local holder, face = card("Pass_" .. p.key, px0, y, w, 176, p.face)
		rays(face, 92, 92, 300, 0.4, k % 2 == 0 and -20 or 20)
		local art = image(holder, "Art", p.art, -22, -20, 190, 190, 6)
		art.Rotation = p.key == "x2str" and -14 or -4
		local pt = label(holder, "Title", p.a .. ' <font color="#FFE23C">' .. p.b .. "</font>", 170, 10, w - 184, 56, 46, 3.5, WHITE, Enum.TextXAlignment.Left)
		pt.TextScaled = true
		obj("UITextSizeConstraint", pt, { MaxTextSize = 46 })
		local line = label(holder, "Line", p.line, 172, 62, w - 186, 30, 21, 2.4, WHITE, Enum.TextXAlignment.Left)
		line.TextWrapped = true
		local pp, ps = passState(p.key)
		price(holder, 172, 104, w - 196, 56, pp, ps, buyPass(p.key))
	end
	y += 176 + 26

	-- CASH (developer products; the server grants in ProcessReceipt)
	header(y, "CASH")
	y += 60 + 18
	local best, bestRate = nil :: string?, 0
	for _, pk in config.packs do
		local pr = productPrices[pk.id]
		if pr and pr > 0 and pk.cash / pr > bestRate then best, bestRate = pk.id, pk.cash / pr end
	end
	local packFaces = { ART.cardGreen, ART.cardBlue, ART.cardPurple }
	for k, pk in config.packs do
		local w = (CW - 24) / 3
		local holder, face = card("Pack_" .. pk.id, X0 + (k - 1) * (w + 12), y, w, 250, packFaces[k])
		rays(face, w / 2 - 4, 112, 300 + k * 30, k == 3 and 0.2 or 0.45, k % 2 == 0 and -20 or 20)
		if k == 3 then shine(face) end
		local s = ({ 132, 152, 176 })[k]
		image(holder, "Art", pk.image, w / 2 - s / 2, 128 - s / 2 - 6, s, s, 6)
		label(holder, "Amount", "+" .. comma(pk.cash) .. ' <font color="#FFE23C">CASH</font>', 8, 8, w - 16, 44, 32, 3.5)
		local pid = config.products[pk.id] or 0
		price(holder, 16, 184, w - 32, 56, if pid > 0 then productPrices[pk.id] else nil, nil, function(b)
			if pid <= 0 or not productPrices[pk.id] then task.spawn(soon, b) return end
			MarketplaceService:PromptProductPurchase(player, pid)
		end)
		if best == pk.id then
			local tag = obj("Frame", holder, { Name = "BestValue", AnchorPoint = Vector2.new(0.5, 0.5), Position = px(w - 34, 2), Size = px(132, 36), Rotation = 10,
				BackgroundColor3 = Color3.fromRGB(236, 46, 52), ZIndex = 8 })
			obj("UICorner", tag, { CornerRadius = UDim.new(0, 8) })
			obj("UIStroke", tag, { ApplyStrokeMode = Enum.ApplyStrokeMode.Border, Color = INK, Thickness = 3 })
			label(tag, "Text", "BEST VALUE", 0, 0, 132, 36, 20, 2.4).ZIndex = 9
		end
	end
	y += 250 + 26

	-- TRAILS (Robux passes you equip)
	local trails = {}
	for _, i in config.items do
		if i.group == "Robux" and i.tag == "Trail" then table.insert(trails, i) end
	end
	if #trails > 0 then
		header(y, "TRAILS")
		y += 60 + 18
		local trailFaces = { ART.cardMagenta, ART.cardPurple, ART.cardBlue }
		for k, i in trails do
			local w = (CW - 24) / 3
			local holder, face = card("Trail_" .. i.id, X0 + (k - 1) * (w + 12), y, w, 228, trailFaces[(k - 1) % 3 + 1])
			rays(face, w / 2 - 4, 92, 300, 0.45, k % 2 == 0 and -20 or 20)
			-- the trail itself: a ribbon in its colours, ink outlined
			local cols = config.trailColors[i.id] or { YELLOW, LIME }
			local ribbon = obj("Frame", holder, { Name = "Ribbon", AnchorPoint = Vector2.new(0.5, 0.5), Position = px(w / 2, 96), Size = px(w * 0.7, 30), Rotation = -16,
				BackgroundColor3 = WHITE, ZIndex = 6 })
			obj("UICorner", ribbon, { CornerRadius = UDim.new(1, 0) })
			obj("UIStroke", ribbon, { ApplyStrokeMode = Enum.ApplyStrokeMode.Border, Color = INK, Thickness = 4 })
			local kp = {}
			for c = 1, #cols do table.insert(kp, ColorSequenceKeypoint.new((c - 1) / math.max(1, #cols - 1), cols[c])) end
			if #kp == 1 then table.insert(kp, ColorSequenceKeypoint.new(1, cols[1])) end
			obj("UIGradient", ribbon, { Color = ColorSequence.new(kp) })
			itemArt(holder, i, w / 2 + 50, 34, 64, 7)
			label(holder, "Title", string.upper(i.name), 8, 132, w - 16, 40, 28, 3)
			local own = owned(i.id)
			local status = if player:GetAttribute("CW_Trail") == i.id then "EQUIPPED" elseif own then "EQUIP" else nil
			local p = if not own and (config.passes[i.id] or 0) > 0 then prices[i.id] else nil
			price(holder, 16, 166, w - 32, 52, p, status, function(b)
				if own then Action:FireServer("cwequip", i.id) return end
				buyPass(i.id)(b)
			end)
		end
		y += 228 + 26
	end
	store.CanvasSize = px(0, y)
end

---------------------------------------------------------------- purchase reveal (rays burst + pop + tap to claim)
local reveal = obj("TextButton", gui, { Name = "Reveal", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(12, 8, 24), BackgroundTransparency = 0.3,
	Text = "", AutoButtonColor = false, Visible = false, ZIndex = 50 })
local revealBox = obj("Frame", reveal, { Name = "Box", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = px(600, 600), BackgroundTransparency = 1, ZIndex = 50 })
local revealScale = obj("UIScale", revealBox, {})
local burst = image(revealBox, "Rays", ART.rays, -100, -120, 800, 800, 51)
burst.ImageColor3 = Color3.fromRGB(255, 214, 90)
burst.ImageTransparency = 0.15
local burstGlow = image(revealBox, "Glow", ART.glow, 60, 40, 480, 480, 52)
burstGlow.ImageColor3 = Color3.fromRGB(255, 236, 160)
local revealArt = image(revealBox, "Art", "", 160, 110, 280, 280, 53)
local revealArtScale = obj("UIScale", revealArt, {})
local revealTitle = label(revealBox, "Title", "", 0, 400, 600, 70, 56, 4, YELLOW)
revealTitle.ZIndex = 54
local revealSub = label(revealBox, "Sub", "TAP TO CLAIM", 0, 470, 600, 40, 28, 3)
revealSub.ZIndex = 54
local revealing = false
local function showReveal(art: string, text: string)
	revealing = true
	revealArt.Image = art
	revealTitle.Text = text
	reveal.Visible = true
	gui.Enabled = true
	revealScale.Scale = 1
	if motionOK() then
		revealArtScale.Scale = 0
		revealTitle.TextTransparency = 1
		tween(revealArtScale, 0.35, { Scale = 1 }, Enum.EasingStyle.Back)
		task.delay(0.15, function() tween(revealTitle, 0.2, { TextTransparency = 0 }) end)
		-- confetti: chunky gold and lime squares burst out and fall
		for n = 1, 18 do
			-- lihfolk-ignore: paid-random-no-policy (math.random only scatters confetti; nothing sold is random)
			local c = obj("Frame", revealBox, { Name = "Confetti", AnchorPoint = Vector2.new(0.5, 0.5), Position = px(300, 250), Size = px(16, 16), Rotation = math.random(0, 90),
				BackgroundColor3 = n % 3 == 0 and LIME or (n % 3 == 1 and YELLOW or Color3.fromRGB(255, 120, 60)), ZIndex = 55 })
			obj("UIStroke", c, { Color = INK, Thickness = 2.5 })
			local a = math.rad(n * 20 + math.random(-8, 8))
			local d = math.random(170, 280)
			tween(c, 0.45, { Position = px(300 + math.cos(a) * d, 250 + math.sin(a) * d * 0.8), Rotation = c.Rotation + 180 }, Enum.EasingStyle.Quart)
			task.delay(0.45, function()
				if c.Parent then tween(c, 0.6, { Position = c.Position + px(0, 160), BackgroundTransparency = 1 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In) end
			end)
			task.delay(1.2, function() c:Destroy() end)
		end
	else
		revealArtScale.Scale = 1
		revealTitle.TextTransparency = 0
	end
end
reveal.Activated:Connect(function()
	if not revealing then return end
	revealing = false
	if motionOK() then
		tween(revealScale, 0.16, { Scale = 0.6 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		task.wait(0.16)
	end
	reveal.Visible = false
	if not window.Visible then gui.Enabled = false end
end)

---------------------------------------------------------------- open / close
-- lihfolk-ignore: findfirstchild-chain (nil-checked on the next line)
local blur = Lighting:FindFirstChild("CrashShopBlur") :: BlurEffect?
if not blur then blur = obj("BlurEffect", Lighting, { Name = "CrashShopBlur", Size = 0, Enabled = false }) end
local isOpen = false
local openToken = 0
local function layout()
	local v = gui.AbsoluteSize
	if v.X < 2 then return end
	fit.Scale = math.clamp(math.min(v.X * 0.92 / (W + 120), v.Y * 0.9 / (H + 40)), 0.3, 1.2)
end
local function close_()
	if not isOpen then return end
	isOpen = false
	openToken += 1
	local run = openToken
	local b = blur :: BlurEffect
	if motionOK() then
		tween(popScale, 0.16, { Scale = 0.88 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		tween(b, 0.16, { Size = 0 })
		task.wait(0.16)
	end
	if run ~= openToken then return end
	window.Visible = false
	shade.Visible = false
	b.Enabled = false
	gui.Enabled = reveal.Visible
end
local function open()
	openToken += 1
	build()
	layout()
	store.CanvasPosition = Vector2.zero
	gui.Enabled = true
	window.Visible = true
	shade.Visible = true
	local b = blur :: BlurEffect
	b.Enabled = true
	if isOpen then return end
	isOpen = true
	if not motionOK() then popScale.Scale = 1 b.Size = 12 return end
	popScale.Scale = 0.86
	tween(popScale, 0.32, { Scale = 1 }, Enum.EasingStyle.Back)
	b.Size = 0
	tween(b, 0.3, { Size = 14 })
	-- cards cascade in (0.4 -> 1, Back Out, 0.04 s stagger)
	for n, s in cards do
		s.Scale = 0.4
		local holder = s.Parent :: GuiObject
		holder.Visible = false
		task.delay(0.04 * (n - 1) + 0.08, function()
			holder.Visible = true
			tween(s, 0.35, { Scale = 1 }, Enum.EasingStyle.Back)
		end)
	end
	if UserInputService.GamepadEnabled then
		local first = store:FindFirstChild("Price", true)
		if first and first:IsA("GuiObject") then GuiService.SelectedObject = first end
	end
end
close.Activated:Connect(close_)
shade.Activated:Connect(close_)
gearBack.Activated:Connect(function()
	close_()
	local ev = throwHud:FindFirstChild("OpenCrashWorks")
	if ev and ev:IsA("BindableEvent") then ev:Fire("Gear") end
end)
UserInputService.InputBegan:Connect(function(input)
	if isOpen and (input.KeyCode == Enum.KeyCode.Escape or input.KeyCode == Enum.KeyCode.ButtonB) then close_() end
end)
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(layout)

-- lihfolk-ignore: findfirstchild-chain (nil-checked on the next line)
local openEvent = throwHud:FindFirstChild("OpenCrashShop") :: BindableEvent?
if not openEvent then openEvent = obj("BindableEvent", throwHud, { Name = "OpenCrashShop" }) end
;(openEvent :: BindableEvent).Event:Connect(open)
-- the throw HUD hides the rail while holding / flying: the shop closes with it
throwHud:GetAttributeChangedSignal("RailShown"):Connect(function()
	if throwHud:GetAttribute("RailShown") == false then close_() end
end)

---------------------------------------------------------------- idle motion (one loop: rays, decor bob/swing, halo pulse)
RunService.Heartbeat:Connect(function(dt)
	if not gui.Enabled then return end
	if reveal.Visible then burst.Rotation += 30 * dt end
	if not (isOpen and motionOK()) then return end
	local t = os.clock()
	for _, s in spinning do s.img.Rotation += s.speed * dt end
	dummy.Position = px(DUMMY_X, DUMMY_Y + math.sin(t * 2.2) * 6)
	dummy.Rotation = -8 + math.sin(t * 1.6) * 3
	beacon.Rotation = math.sin(t * 1.8) * 9
	beaconGlow.ImageTransparency = 0.35 + 0.3 * (0.5 + 0.5 * math.sin(t * 6))
	badge.Rotation = -10 + math.sin(t * 1.6) * 3
	halo.ImageTransparency = 0.4 + 0.08 * math.sin(t * 1.4)
	coneL.Rotation = -10 + math.sin(t * 1.1) * 1.5
end)

---------------------------------------------------------------- live data: prices, ownership, purchases
local function refresh() if isOpen then build() end end
player.AttributeChanged:Connect(function(a)
	if a:sub(1, 4) == "Own_" or a == "CW_Trail" then refresh() end
end)
for key, id in config.passes do
	if id > 0 then
		task.spawn(function()
			local ok, info = pcall(MarketplaceService.GetProductInfoAsync, MarketplaceService, id, Enum.InfoType.GamePass)
			if ok and info.IsForSale and info.PriceInRobux then prices[key] = info.PriceInRobux refresh() end
		end)
	end
end
for key, id in config.products do
	if id > 0 then
		task.spawn(function()
			local ok, info = pcall(MarketplaceService.GetProductInfoAsync, MarketplaceService, id, Enum.InfoType.Product)
			if ok and info.PriceInRobux then productPrices[key] = info.PriceInRobux refresh() end
		end)
	end
end
local REVEAL_TEXT = { x2cash = "2X CASH UNLOCKED!", x2str = "2X STRENGTH UNLOCKED!", starter = "STARTER PACK UNLOCKED!" }
MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(p, id, ok)
	if p ~= player or not ok then return end
	for key, pass in config.passes do
		if pass == id then
			local item = config.byId[key]
			if item and item.tag ~= "Pass" then Action:FireServer("cwequip", key) end
			local art = ART[key] or (item and item.image)
			if art then showReveal(art, REVEAL_TEXT[key] or (string.upper(item and item.name or key) .. " UNLOCKED!")) end
		end
	end
end)
MarketplaceService.PromptProductPurchaseFinished:Connect(function(userId, id, ok)
	if userId ~= player.UserId or not ok then return end
	for key, pid in config.products do
		local pk = config.packById[key]
		if pid == id and pk then showReveal(pk.image, "+" .. comma(pk.cash) .. " CASH!") end
	end
end)
-- Studio-only hook so the reveal can be checked without a real purchase
if RunService:IsStudio() then
	local hook = obj("BindableEvent", gui, { Name = "TestReveal" })
	hook.Event:Connect(function(key: string)
		local pk = config.packById[key]
		if pk then showReveal(pk.image, "+" .. comma(pk.cash) .. " CASH!") else showReveal(ART[key] or ART.x2cash, REVEAL_TEXT[key] or "UNLOCKED!") end
	end)
end
window.Visible = false
shade.Visible = false
