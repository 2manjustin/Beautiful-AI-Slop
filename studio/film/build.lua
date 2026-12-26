-- builds the shot named in _G.SHOT; keeps handles in _G.EP so that later calls can step frames.
-- One place holds several shots: ServerStorage.Shots[ID] lists which stored blocks the shot needs, ServerStorage.Blobs holds every block once.
local SS=game.ServerStorage local E=game:GetService("EncodingService") local A=game:GetService("AssetService") local H=game:GetService("HttpService") local MA=Enum.MeshAttribute
local REF=game:GetService("HttpService"):JSONDecode(SS.Shots:FindFirstChild(_G.SHOT).Value) local function data(n) local f=REF[n] and SS.Blobs:FindFirstChild(REF[n]) if not f then return nil end local c=f:GetChildren() table.sort(c,function(a,b) return a.Name<b.Name end) local t={} for i,v in c do t[i]=v.Value end return E:DecompressBuffer(E:Base64Decode(buffer.fromstring(table.concat(t))),Enum.CompressionAlgorithm.Zstd) end
-- the shot before this one: let go of the camera, free its meshes and pictures
if _G.EP then local o=_G.EP _G.EP=nil if o.conn then o.conn:Disconnect() end for _,x in {"Set","Rig"} do local f=workspace:FindFirstChild(x) if f then f:Destroy() end end for _,r in o.res do pcall(function() r:Destroy() end) end end
local res={} local function own(x) res[#res+1]=x return x end
local t0=os.clock() local J=H:JSONDecode(buffer.tostring(data("scene"))) local G={J=J,glow={},parts={},data=data,res=res} _G.EP=G
for _,x in {"Set","Rig"} do local o=workspace:FindFirstChild(x) if o then o:Destroy() end end
local W=Instance.new("Folder") W.Name="Set" local f32=buffer.readf32
local function cfs(b,i) local o=i*48 local t=table.create(12) for k=0,11 do t[k+1]=f32(b,o+k*4) end return CFrame.new(unpack(t)) end G.cfs=cfs
local imgs={} local function img(k) if not imgs[k] then local i=J.images[k+1] local e=own(A:CreateEditableImage({Size=Vector2.new(i.w,i.hh)})) e:WritePixelsBuffer(Vector2.zero,Vector2.new(i.w,i.hh),data("i"..k)) imgs[k]=e end return imgs[k] end
local flat={} local function grey(v) local k=math.clamp(math.round(v*50),0,50) if not flat[k] then local e=own(A:CreateEditableImage({Size=Vector2.new(4,4)})) local b=buffer.create(64) for i=0,15 do buffer.writeu32(b,i*4,0xff000000+math.round(k*5.1)*0x010101) end e:WritePixelsBuffer(Vector2.zero,Vector2.new(4,4),b) flat[k]=e end return flat[k] end
local C=Content.fromObject local pal
local function look(p,d) local maps
 if d.pal then maps={ColorMap=C(img(J.pal[1])),RoughnessMap=C(img(J.pal[2])),MetalnessMap=C(img(J.pal[3]))}
 elseif d.imgseq then local i=J.images[d.imgseq[1]+1] local e=own(A:CreateEditableImage({Size=Vector2.new(i.w,i.hh)})) d.live=e d.now=-1 maps={ColorMap=C(e),RoughnessMap=C(grey(d.rough or .5))} d.sz=Vector2.new(i.w,i.hh)
 else maps={ColorMap=C(img(d.img)),RoughnessMap=C(grey(d.rough or .5)),MetalnessMap=C(grey(d.metal or 0))} end
 if d.lit or d.emit and d.emit>.03 then maps.EmissiveMask=C(grey(1)) end
 local s=A:CreateSurfaceAppearanceAsync(maps) if d.emit and d.emit>.03 then if d.bulb then s.EmissiveStrength=d.bulb s.EmissiveTint=Color3.new(d.btint[1]^(1/2.2),d.btint[2]^(1/2.2),d.btint[3]^(1/2.2)) else s.EmissiveStrength=d.emit G.glow[#G.glow+1]={s,d.emit} end end if d.lit then s.EmissiveStrength=.8 end if d.blend then s.AlphaMode=Enum.AlphaMode.Transparency end s.Parent=p return s end
G.seqdata={}
for k,d in J.parts do if string.find(d.name,"_shown") then d.rough=1 end local b=data("m"..(k-1)) local n,t=d.nv,d.nt local P,N,U,T=table.create(n),table.create(n),table.create(n),table.create(t)
 for i=0,n-1 do local o=i*12 P[i+1]=Vector3.new(f32(b,o),f32(b,o+4),f32(b,o+8)) o+=n*12 N[i+1]=Vector3.new(f32(b,o),f32(b,o+4),f32(b,o+8)) o=n*24+i*8 U[i+1]=Vector2.new(f32(b,o),f32(b,o+4)) end
 if d.half then for _,s in {-1,1} do for j=1,3 do P[#P+1]=Vector3.new(d.half[1]*s,d.half[2]*s,d.half[3]*s) end end end
 local m=own(A:CreateEditableMesh()) local vi,ni,ui=m:BatchAdd(MA.Vertex,P),m:BatchAdd(MA.Normal,N),m:BatchAdd(MA.UV,U) local TN,TU={},{} local u16,o=buffer.readu16,n*32
 for i=0,t-1 do local a,b2,c=u16(b,o+i*6)+1,u16(b,o+i*6+2)+1,u16(b,o+i*6+4)+1 T[i+1]={vi[a],vi[b2],vi[c]} TN[i+1]={ni[a],ni[b2],ni[c]} TU[i+1]={ui[a],ui[b2],ui[c]} end
 if d.half then for j=0,1 do T[#T+1]={vi[n+j*3+1],vi[n+j*3+2],vi[n+j*3+3]} TN[#TN+1]={ni[1],ni[1],ni[1]} TU[#TU+1]={ui[1],ui[1],ui[1]} end for j=1,6 do table.remove(vi) end end
 local f=m:BatchAdd(MA.Face,T) m:BatchSetFaceAttributes(f,TN) m:BatchSetFaceAttributes(f,TU)
 local p=A:CreateMeshPartAsync(C(m),{CollisionFidelity=Enum.CollisionFidelity.Box,RenderFidelity=Enum.RenderFidelity.Precise}) p.Name=d.name p.Anchored=true p.CanCollide=false p.CanQuery=false p.CanTouch=false p.Locked=true p.Material=Enum.Material.SmoothPlastic p.Color=Color3.new(1,1,1)
 local c0=CFrame.new(unpack(d.center)) local r={p=p,d=d,c0=c0} if d.mov then local cb=data("c"..(k-1)) r.cf=cb p.CFrame=cfs(cb,0)*c0 elseif d.cf0 then p.CFrame=CFrame.new(unpack(d.cf0))*c0 else p.CFrame=c0 end
 r.t0=d.alpha and 1-d.alpha or (d.blend and d.emit and .02) or 0 p.Transparency=r.t0
 if d.emit and d.emit>=1.24 and not d.img and not d.bulb then p.Material=Enum.Material.Neon local q=d.rgb local mx=math.max(q[1],q[2],q[3],1e-3) local function g(x) return math.clamp((x/mx)^(1/2.2),0,1) end p.Color=Color3.new(g(q[1]),g(q[2]),g(q[3])) p.CastShadow=false else r.sa=look(p,d) end
 if not pcall(function() p.DoubleSided=true end) then G.oneside=true end if d.blend or d.noshadow then p.CastShadow=false end
 if d.dframes then r.m,r.vi,r.ni=m,vi,ni end p.Parent=W G.parts[k]=r if k%12==0 then task.wait() end end
W.Parent=workspace G.cam=data("cam") G.dcache={}
function G.step(f) -- f counts from 0
 for k,r in G.parts do local d=r.d if r.cf then r.p.CFrame=cfs(r.cf,f)*r.c0 end if type(d.hidden)=="table" then r.p.Transparency=d.hidden[f+1]==1 and 1 or r.t0 end
  if d.live and d.imgseq[f+1]~=d.now then d.now=d.imgseq[f+1] local x=G.seqdata[d.now] or data("i"..d.now) G.seqdata[d.now]=x d.live:WritePixelsBuffer(Vector2.zero,d.sz,x) end end
 if J.deform[f+1]>0 then local b=data("f"..f) local o,i16,i8=0,buffer.readi16,buffer.readi8 local L=buffer.len(b)
  while o<L do local r=G.parts[buffer.readu32(b,o)+1] o+=4 local n,s=r.d.nv,r.d.dscale local P,N=table.create(n),table.create(n) for i=0,n-1 do local q=o+i*6 P[i+1]=Vector3.new(i16(b,q)*s,i16(b,q+2)*s,i16(b,q+4)*s) end o+=n*6 for i=0,n-1 do local q=o+i*3 N[i+1]=Vector3.new(i8(b,q),i8(b,q+1),i8(b,q+2))/127 end o+=n*3 o+=(-o)%4 r.m:BatchSetValues(r.vi,P) r.m:BatchSetValues(r.ni,N) end end
 local c=workspace.CurrentCamera c.CameraType=Enum.CameraType.Scriptable c.FieldOfView=type(J.vfov)=="table" and J.vfov[f+1] or J.vfov G.want=cfs(G.cam,f) G.fov=c.FieldOfView c.CFrame=G.want c.Focus=c.CFrame*CFrame.new(0,0,-J.focus[f+1]) end
-- lights: one lamp per Blender lamp
local R=Instance.new("Folder") R.Name="Rig" R.Parent=workspace G.lamps={}
for _,l in J.lights do local p=Instance.new("Part") p.Anchored=true p.CanCollide=false p.Transparency=1 p.CastShadow=false p.Locked=true p.CanQuery=false p.Size=Vector3.one*.05 p.Name=l.name local v=Vector3.new(unpack(l.pos)) local dir=Vector3.new(unpack(l.dir)) p.CFrame=CFrame.lookAt(v,v+dir,math.abs(dir.Y)>.99 and Vector3.xAxis or Vector3.yAxis) local q
 if l.type=="POINT" then q=Instance.new("PointLight") else q=Instance.new("SpotLight") q.Face=Enum.NormalId.Front q.Angle=l.type=="SPOT" and math.min(l.spot,175) or 150 end q.Range=l.who and math.min(60,(v-Vector3.new(unpack(l.wc))).Magnitude+math.min(l.wr,2.6)*.9) or 60 q.Brightness=0 q.Shadows=l.type~="POINT" and not l.who q.Color=Color3.new(l.color[1]^(1/2.2),l.color[2]^(1/2.2),l.color[3]^(1/2.2)) q.Parent=p p.Parent=R G.lamps[#G.lamps+1]=q end
local L=game.Lighting L:ClearAllChildren() L.ClockTime=0 L.Brightness=0 L.GlobalShadows=true L.EnvironmentDiffuseScale=0 L.EnvironmentSpecularScale=1 L.OutdoorAmbient=Color3.new() L.Ambient=Color3.new(.3,.3,.3) L.ExposureCompensation=0
-- somebody using the PC can move Studio's camera: hold it where the shot wants it, count how often it was moved
G.moved=0 function G.hold() local c=workspace.CurrentCamera if G.want and (not c.CFrame:FuzzyEq(G.want,1e-3) or math.abs(c.FieldOfView-G.fov)>.01) then G.moved+=1 c.CameraType=Enum.CameraType.Scriptable c.FieldOfView=G.fov c.CFrame=G.want return true end end
G.step(0) G.conn=workspace.CurrentCamera:GetPropertyChangedSignal("CFrame"):Connect(G.hold) print("SHOT",_G.SHOT,"TWO-SIDED",not G.oneside,"BUILT",#G.parts,"parts",#G.lamps,"lamps",os.clock()-t0,"s")
