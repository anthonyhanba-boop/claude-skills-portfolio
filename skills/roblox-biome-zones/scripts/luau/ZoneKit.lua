-- ZoneKit (ModuleScript in ServerStorage): builds one stretch of the throw canyon. Studs: X across, Y up, Z down the course.
--   K.HW = 60   half-width of the canyon floor (floor x -60..60, the throw path)
--   K.XO = 130  outer x of the canyon walls; K.FY = -24 floor top
--   walls step up in two tiers on each side: T1 top y 16 (x ~60..130), T2 top y 28 (x ~88..130), with ragged "Drip" lips
--   K.segment also lays Floor (+ Body + 3 Under slabs) and invisible Bounds walls at x +-130..132
-- Attributes on THIS ModuleScript hold image ids: SHADE (56-stud shade overlay, see biome_textures.py --shade) and each
-- theme's cliff tiles (e.g. SST / SSTRIM). Themes added later can pass ids directly (K.addTheme).
-- In Edit mode require() a CLONE (require caches the old module): local c=ms:Clone() c.Parent=ms.Parent local K=require(c) c:Destroy()
local K={}
local me=script
K.HW,K.XO,K.FY=60,130,-24
local N=Enum.NormalId
K.SIDES={N.Front,N.Back,N.Left,N.Right}
K.rng=Random.new(os.clock()*1000)
local T=function(k) return me:GetAttribute(k) end
K.THEMES={
 desert={floor="rbxassetid://110712862180641",floorTint=Color3.fromRGB(236,206,150),floorCol=Color3.fromRGB(238,216,150),low=T("SST"),rim=T("SSTRIM"),lowCol=Color3.fromRGB(214,176,118),name="Stone"},
 jungle={floor="rbxassetid://89104251276076",floorCol=Color3.fromRGB(72,160,42),low=T("CLAY"),rim=T("CLAYRIM"),lowCol=Color3.fromRGB(200,114,50),name="Clay"},
 cherry={floor="rbxassetid://86154857294186",floorCol=Color3.fromRGB(112,198,46),low=T("DIRT"),rim=T("DIRTRIM"),lowCol=Color3.fromRGB(140,90,48),name="Dirt"},
}
-- register a theme at runtime: K.addTheme("mesa", {floor=<8-stud floor base id>, floorCol=Color3, floorTint=Color3|nil,
--   low=<cliff tile id>, rim=<cliff rim tile id>, lowCol=Color3 (cliff body colour), name="Mesa" (part-name suffix)})
function K.addTheme(key, th) K.THEMES[key] = th return th end
function K.block(parent,name,x0,y0,z0,x1,y1,z1,color)
  local p=Instance.new("Part") p.Name=name p.Anchored=true p.TopSurface=0 p.BottomSurface=0 p.Material=Enum.Material.SmoothPlastic
  p.Size=Vector3.new(x1-x0,y1-y0,z1-z0) p.Position=Vector3.new((x0+x1)/2,(y0+y1)/2,(z0+z1)/2) p.Color=color p.Parent=parent return p
end
function K.floorTex(p,th,faces)
  for _,f in ipairs(faces) do local t=Instance.new("Texture") t.Texture=th.floor t.Face=f t.StudsPerTileU=8 t.StudsPerTileV=8 if th.floorTint then t.Color3=th.floorTint end t.Parent=p end
end
function K.natTex(p,img,faces,rim)
  for _,f in ipairs(faces) do
    local t=Instance.new("Texture") t.Texture=img t.Face=f t.StudsPerTileU=32 t.StudsPerTileV=32
    t.OffsetStudsU=K.rng:NextInteger(0,31) t.OffsetStudsV=rim and 0 or K.rng:NextInteger(0,31) t.Parent=p
    local o=Instance.new("Texture") o.Name="Shade" o.Texture=T("SHADE") o.Face=f o.StudsPerTileU=56 o.StudsPerTileV=56
    o.OffsetStudsU=K.rng:NextInteger(0,13)*4 o.OffsetStudsV=K.rng:NextInteger(0,13)*4 o.ZIndex=2 o.Parent=p
  end
end
local function folder(m,n) local f=m:FindFirstChild(n) or Instance.new("Folder") f.Name=n f.Parent=m return f end
K.folder=folder
-- one zone stretch [z0,z1). opts: endWall, river={cx=..}
function K.segment(m,z0,z1,th,opts)
  opts=opts or {}
  local HW,XO,FY=K.HW,K.XO,K.FY local rng=K.rng
  local G=folder(m,"Ground") local W=folder(m,"Walls") local B=folder(m,"Bounds")
  local river=opts.river
  if river then
    local fl=K.block(G,"Floor",-XO,FY-8,z0,HW-28,FY,z1,th.floorCol) K.floorTex(fl,th,{N.Top}) K.natTex(fl,th.rim,{N.Left},true)
    local z=z0 local cx=river.cx
    while z<z1 do local w=math.min(16,z1-z)
      local a=K.block(G,"FloorR",HW-28,FY-8,z,cx-9,FY,z+w,th.floorCol) K.floorTex(a,th,{N.Top}) K.natTex(a,th.low,{N.Right})
      local b=K.block(G,"FloorR",cx+9,FY-8,z,XO,FY,z+w,th.floorCol) K.floorTex(b,th,{N.Top}) K.natTex(b,th.low,{N.Left}) K.natTex(b,th.rim,{N.Right},true)
      local bed=K.block(G,"RiverBed",cx-9,FY-8,z,cx+9,FY-4,z+w,Color3.fromRGB(104,76,50))
      local t=Instance.new("Texture") t.Texture="rbxassetid://137058047508059" t.Face=N.Top t.StudsPerTileU=8 t.StudsPerTileV=8 t.Parent=bed
      local wt=K.block(G,"Water",cx-9,FY-4,z,cx+9,FY-1.2,z+w,Color3.fromRGB(56,150,200)) wt.Transparency=0.25 wt.CanCollide=false wt.Reflectance=0.08
      z+=w cx=math.clamp(cx+rng:NextInteger(-1,1)*2,40,48)
    end
    river.cx=cx
  else
    local fl=K.block(G,"Floor",-XO,FY-8,z0,XO,FY,z1,th.floorCol) K.floorTex(fl,th,{N.Top}) K.natTex(fl,th.rim,{N.Left,N.Right},true)
  end
  local bd=K.block(G,"Body",-XO,FY-16,z0,XO,FY-8,z1,th.lowCol) K.natTex(bd,th.low,{N.Left,N.Right,N.Bottom})
  for i,s in ipairs({{6,-48,-40},{14,-56,-48},{28,-62,-56}}) do
    local u=K.block(G,"Under"..i,-XO+s[1],s[2],z0,XO-s[1],s[3],opts.endWall and z1-s[1] or z1,th.lowCol)
    K.natTex(u,th.low,{N.Left,N.Right,N.Bottom,N.Back})
  end
  if opts.endWall then K.natTex(fl or bd,th.low,{}) end
  local function drips(axis,f,s,a0,a1,topY)
    local function piece(u0,u1,y0,y1)
      local p if axis=="z" then p=K.block(W,"Drip",u0,y0,math.min(f,f+s),u1,y1,math.max(f,f+s),th.floorCol)
      else p=K.block(W,"Drip",math.min(f,f+s),y0,u0,math.max(f,f+s),y1,u1,th.floorCol) end
      p.CanCollide=false p.CanQuery=false p.CanTouch=false K.floorTex(p,th,{N.Front,N.Back,N.Left,N.Right,N.Top,N.Bottom})
    end
    piece(a0,a1,topY-2,topY)
    local u=a0 while u<a1-1 do local w=rng:NextInteger(1,2)*2 if u+w>a1 then w=a1-u end
      local L=({0,1,2,2,3,4})[rng:NextInteger(1,6)] if L>0 then piece(u,u+w,topY-2-L,topY-2) end u+=w end
  end
  local function seg(name,x0,y0,zz0,x1,y1,zz1)
    local d=K.block(W,name.."_"..th.name,x0,y0,zz0,x1,y1-8,zz1,th.lowCol) K.natTex(d,th.low,K.SIDES)
    local r=K.block(W,name.."_Rim",x0,y1-8,zz0,x1,y1,zz1,th.floorCol) K.natTex(r,th.rim,K.SIDES,true) K.floorTex(r,th,{N.Top})
  end
  local ZE1=opts.endWall and z1-16 or z1
  for _,s in ipairs({1,-1}) do
    local z=z0
    while z<ZE1 do local w=({16,24,32})[rng:NextInteger(1,3)] if z+w>ZE1 then w=ZE1-z end
      local o1=({0,0,4})[rng:NextInteger(1,3)] local o2=({0,4,8})[rng:NextInteger(1,3)]
      local f1,f2=HW+o1,HW+28+o2
      if s>0 then seg("T1",f1,FY,z,XO,16,z+w) seg("T2",f2,16,z,XO,28,z+w) else seg("T1",-XO,FY,z,-f1,16,z+w) seg("T2",-XO,16,z,-f2,28,z+w) end
      drips("x",s*f1,-s,z,z+w,16) drips("x",s*f2,-s,z,z+w,28) z+=w
    end
    task.wait()
  end
  if opts.endWall then
    seg("End1",-XO,FY,z1-16,XO,16,z1) seg("End2",-XO,16,z1-8,XO,28,z1)
    drips("z",z1-16,-1,-HW-4,HW+4,16) drips("z",z1-8,-1,-HW-36,HW+36,28)
  end
  for _,w in ipairs({{-XO-2,-XO},{XO,XO+2}}) do local p=K.block(B,"Wall",w[1],FY,z0,w[2],120,z1,Color3.new(1,1,1)) p.Transparency=1 p.CanQuery=false p.CastShadow=false end
end
-- open a zone's end wall so the next zone continues
function K.openEnd(m,zEnd)
  for _,p in ipairs(m.Walls:GetChildren()) do
    if p:IsA("BasePart") then
      if p.Name:match("^End") then p:Destroy()
      elseif p.Name=="Drip" and p.Size.X>p.Size.Z and p.Position.Z>zEnd-20 then p:Destroy() end
    end
  end
  for _,p in ipairs(m.Walls:GetChildren()) do if p:IsA("BasePart") and (p.Name:match("^T%d") or (p.Name=="Drip" and p.Size.Z>8)) then
    local ze=p.Position.Z+p.Size.Z/2 if math.abs(ze-(zEnd-16))<0.1 then p.Size=Vector3.new(p.Size.X,p.Size.Y,p.Size.Z+16) p.Position=p.Position+Vector3.new(0,0,8) end end end
  for _,p in ipairs(m.Ground:GetChildren()) do if p.Name:match("^Under") then
    local zb=p.Position.Z+p.Size.Z/2 if zb<zEnd then local z0=p.Position.Z-p.Size.Z/2 p.Size=Vector3.new(p.Size.X,p.Size.Y,zEnd-z0) p.Position=Vector3.new(p.Position.X,p.Position.Y,(z0+zEnd)/2) end end end
end
-- prop scatter
function K.scatterer(m,sources)
  local rp=RaycastParams.new() rp.FilterType=Enum.RaycastFilterType.Include rp.FilterDescendantsInstances={m.Ground,m.Walls}
  local placed={}
  local function get(n) for _,s in ipairs(sources) do local nd=s:FindFirstChild(n.."_Node") if nd then return nd:FindFirstChildWhichIsA("MeshPart") end end end
  local function hit(x,z) return workspace:Raycast(Vector3.new(x,120,z),Vector3.new(0,-240,0),rp) end
  local function flatTop(x,z,rad) local r=hit(x,z) if not r or r.Instance.Name=="Drip" or r.Instance.Name=="Water" then return nil end local h=r.Position.Y
    for _,o in ipairs({{rad,0},{-rad,0},{0,rad},{0,-rad}}) do local r2=hit(x+o[1],z+o[2]) if not r2 or r2.Instance.Name=="Water" or math.abs(r2.Position.Y-h)>0.25 then return nil end end return h end
  local S={}
  function S.put(f,n,x,z,s,hmin,hmax,gap,collide,yaw)
    local src=get(n) local v=src.Size local r=math.max(v.X,v.Z)*0.5*s*(gap or 1)
    for _,q in ipairs(placed) do local dx,dz=q[1]-x,q[2]-z if dx*dx+dz*dz<(q[3]+r)^2 then return nil end end
    local h=flatTop(x,z,math.max(1,r*0.35)) if not h or h<hmin or h>hmax then return nil end
    local p=src:Clone() p:SetAttribute("Prop",n) p.Name=n p.Size=p.Size*s p.Anchored=true p.Color=Color3.new(1,1,1)
    p.CanCollide=collide or false p.CanTouch=false p.CanQuery=false if p.Size.Magnitude<5 then p.CastShadow=false end
    p.CFrame=CFrame.new(x,h+p.Size.Y/2,z)*CFrame.Angles(0,math.rad(yaw or K.rng:NextNumber(0,360)),0) p.Parent=f
    placed[#placed+1]={x,z,r} return p
  end
  function S.scatter(f,count,xr,zr,hmin,hmax,tbl,s0,s1,gap,sign)
    local n,t=0,0
    while n<count and t<count*25 do t+=1
      local side=sign or (K.rng:NextNumber()<0.5 and -1 or 1)
      if S.put(f,tbl[K.rng:NextInteger(1,#tbl)],side*K.rng:NextNumber(xr[1],xr[2]),K.rng:NextNumber(zr[1],zr[2]),K.rng:NextNumber(s0,s1),hmin,hmax,gap) then n+=1 end
      if t%80==0 then task.wait() end
    end return n
  end
  S.get=get
  return S
end
return K
