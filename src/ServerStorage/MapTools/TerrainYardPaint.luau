-- paints a base yard: sand near roads/buildings, grass elsewhere (rects in base coords {x,y,w,l}; world X=P.X+x, Z=P.Z-y)
return function(P,W,L,R)
 local T=workspace.Terrain; local M=Enum.Material; local cnt={}
 local function dist(x,y) local d=1e9
  for _,r in R do local dx=math.max(math.abs(x-r[1])-r[3]/2,0); local dy=math.max(math.abs(y-r[2])-r[4]/2,0); local v=math.sqrt(dx*dx+dy*dy); if v<d then d=v end end
  return d end
 local y0,y1=P.Y-16,P.Y+8
 for cx=-W/2,W/2-1,128 do for cz=-L/2,L/2-1,128 do
  local x1=math.min(cx+128,W/2); local z1=math.min(cz+128,L/2)
  local reg=Region3.new(Vector3.new(P.X+cx,y0,P.Z-z1),Vector3.new(P.X+x1,y1,P.Z-cz)):ExpandToGrid(4)
  local mats,occ=T:ReadVoxels(reg,4); local sz=mats.Size; local mn=reg.CFrame.Position-reg.Size/2
  for i=1,sz.X do for k=1,sz.Z do
   local wx=mn.X+(i-.5)*4; local wz=mn.Z+(k-.5)*4; local bx=wx-P.X; local by=P.Z-wz
   if math.abs(bx)<=W/2 and math.abs(by)<=L/2 then
    local m
    if W/2-math.abs(bx)<8 or L/2-math.abs(by)<8 then m=M.Grass else
     local d=dist(bx,by); local wob=math.noise(wx/23,wz/23,.3)*3
     if d<1 or d+wob<3 then m=M.Sandstone elseif d+wob<7 then m=M.Ground elseif math.noise(wx/60,wz/60,1.7)>.25 then m=M.LeafyGrass else m=M.Grass end
    end
    for j=1,sz.Y do local cur=mats[i][j][k]
     if occ[i][j][k]>0 and cur~=M.Water and cur~=M.Air then mats[i][j][k]=m; cnt[m.Name]=(cnt[m.Name] or 0)+1 end end
   end
  end end
  T:WriteVoxels(reg,4,mats,occ); task.wait()
 end end
 return cnt
end