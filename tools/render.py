"""Run from repo root with blender -b -t 5 -P tools/render.py"""
import bpy as b, math, os, sys
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=16
s.cycles.use_denoising=False
s.render.resolution_percentage=100
s.render.image_settings.file_format='WEBP'
s.render.image_settings.quality=86
s.world=b.data.worlds.new('Studio')
s.world.color=(.24,.27,.34)
s.view_settings.view_transform='AgX'
def mat(hexcode,metal=0,glow=0):
 m=b.data.materials.new(hexcode)
 m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 c=tuple((v/255)**2.2 for v in bytes.fromhex(hexcode))+(1,)
 for k,v in [('Base Color',c),('Metallic',metal),('Roughness',.32),('Emission Color',c),('Emission Strength',glow)]:p.inputs[k].default_value=v
 return m
black,blue,white,grey,navy,red,green,yellow,tan=[mat(c) for c in '151923 027498 ebede7 575d66 1751ad ec3036 11bf74 fdb726 dcb37d'.split()]
silver=mat('cad4db',.8)
gold=mat('e5aa49',.65)
lit=mat('ff3215',0,6)
stage=1
cache={}
def attach(o,m):
 o.data.materials.append(m)
 o['stage']=stage
 return o
def part(x,y,z,w,h,d,m,r=0,kind='box'):
 key=(w,h,d,m,r,kind)
 if key in cache:
  o=cache[key].copy()
  s.collection.objects.link(o)
 else:
  if kind=='box':b.ops.mesh.primitive_cube_add(size=1)
  elif kind=='disc':b.ops.mesh.primitive_cylinder_add(vertices=40,radius=.5,depth=1)
  else:b.ops.mesh.primitive_uv_sphere_add(radius=.5)
  o=b.context.object
  o.scale=(w,h,d)
  b.ops.object.transform_apply(location=False,rotation=False,scale=True)
  if r:
   mod=o.modifiers.new('Edges','BEVEL')
   mod.width=r
   mod.segments=3
  attach(o,m)
  cache[key]=o
 o.location=(x,y,z)
 o['stage']=stage
 return o
def disk(x,y,z,w,h,m,front=False):
 o=part(x,y,z,w,w,h,m,.07,'disc')
 if front:o.rotation_euler.x=math.pi/2
 return o
def label(x,y,z,txt,size,m=white,front=False):
 c=b.data.curves.new('Print','FONT')
 c.body=txt
 c.size=size
 c.align_x='CENTER'
 c.align_y='CENTER'
 o=b.data.objects.new(txt,c)
 s.collection.objects.link(o)
 o.location=(x,y,z)
 if front:o.rotation_euler.x=math.pi/2
 attach(o,m)
 return o
def wire(m,*pts,r=.5):
 c=b.data.curves.new('Lead','CURVE')
 c.dimensions='3D'
 c.bevel_depth=r
 c.bevel_resolution=3
 sp=c.splines.new('BEZIER')
 sp.bezier_points.add(len(pts)-1)
 for p,v in zip(sp.bezier_points,pts):
  p.co=v
  p.handle_left_type=p.handle_right_type='AUTO'
 o=b.data.objects.new('Lead',c)
 s.collection.objects.link(o)
 attach(o,m)
def sensor(x,y,z):
 part(x,y,z+14,45,1.6,20,navy,.6)
 for i in [-1,1]:
  for off,w,h,m in [(-6,16,11,silver),(-11.6,14,.4,black),(-12,12,.5,grey),(-12.4,9,.4,black)]:
   disk(x+i*13,y+off,z+14,w,h,m,True)
  for j in range(-4,5):
   part(x+i*13+j*.9,y-12.65,z+14,.16,.15,8-abs(j)*.8,silver)
   part(x+i*13,y-12.65,z+14+j*.9,8-abs(j)*.8,.15,.16,silver)
  for j in [-1,1]:disk(x+i*20,y-.9,z+14+j*8,2,.3,gold,True)
 for i in range(4):disk(x+(i-1.5)*2.54,y,z+2,.65,6,gold)
 label(x,y-.88,z+20,'HC-SR04',1.65,white,True)
 label(x,y-.88,z+5,'Vcc  Trig  Echo  Gnd',1.12,white,True)
# USB on right, digital sockets nearest camera
part(0,0,1,69,53,1.7,blue,1)
part(30,-11,8,17,12,12,silver,.65)
part(38.55,-11,8,.2,10,9,black)
part(38.7,-11,8,.3,7,3,white)
part(30,18,7,15,9,10,black,.7)
for y in [13,20]:disk(15,y,6,6,8,silver)
part(-11,12,4,36,9,4,black,.5)
label(-11,12,6.1,'ATMEGA328P-PU',2,grey)
for i in range(14):
 for y in [7,17]:part(-27.5+i*2.54,y,3,.6,2,2,silver)
for x,y in [(15,-7),(8,12),(-27,-9),(6,-13)]:
 part(x,y,2.6,6,6,1.4,black,.25)
 for j in range(5):part(x+j-2,y,2.2,.45,8,.5,silver)
for i in range(12):
 for y in [-16,4]:part(-26+2.54*i,y,2.3,1.6,.85,.7,silver)
for x,y in [(-30,20),(-30,-20),(20,21),(19,-20)]:
 disk(x,y,1.9,3.8,.3,silver)
 disk(x,y,2.1,3,.3,black)
label(-9,-5,1.91,'UNO',8)
label(-9,-10,1.91,'ARDUINO  R3',2)
part(29,-21,3,6,6,2,silver)
disk(29,-21,5,3,2,red)
pins={}
for start,y,names in [(-30,-24,list(range(8))),(-8.156,-24,[8,9,10,11,12,13,'G','REF','SDA','SCL']),(-30,24,['A5','A4','A3','A2','A1','A0']),(-12,24,['Vin','G','G','5V','3V','RST','IO','-'])]:
 for i,n in enumerate(names):
  x=start+i*2.54
  pins[n]=(x,y,10)
  part(x,y,6,2.54,2.6,8,black,.12)
  part(x,y,10.02,1.25,1.25,.1,grey)
  label(x,y*.88,1.91,str(n),1.25)
mint=mat('8cffd2',0,1)
amber=mat('ffc354',0,1)
ink=mat('0c1926')
stage=2
sensor(pins[8][0]+3.81,-24,10)
def laser(x,y,z):
 part(x,y,z+12,15,1.6,22,black,.5)
 part(x,y-1.6,z+1.6,7.62,2.4,2.6,black,.2)
 for i,t in enumerate(['S','o','-']):
  u=x+(i-1)*2.54
  part(u,y-1.6,z-1.9,.63,.63,5.5,gold)
  label(u,y-.85,z+4.4,t,2.15,white,True)
 for j in [-1,1]:
  disk(x+j*5.7,y-.9,z+8,3,.2,gold,True)
  disk(x+j*5.7,y-1,z+8,2,.2,black,True)
 label(x,y-.88,z+7,'KY-008',1.65,white,True)
 part(x,y-1.6,z+13,8,2,5,grey,.4)
 disk(x,y-4,z+18,6.3,14,gold)
 disk(x,y-4,z+25.15,5.1,.4,black)
 disk(x,y-4,z+25.5,2.6,.4,red)
stage=3
laser(pins[6][0],-22.4,19)
stage=5
laser(-46,-13,6)
stage=4
part(46,-11,8,16,13,12,black,1)
wire(black,(52,-11,8),(62,-11,8),(65,22,3),(58,45,1.3),(51,45,1.3),r=1.8)
part(12,48,1,78,40,2,silver,1)
for j in range(4):
 for i in range(14):part(-19+i*4.8,46+j*4,2.2,4,3.4,.4,black,.18)
part(12,35,2.1,26,10,.4,grey,.3)
part(12,68,24,78,2,46,silver,1)
part(12,66.8,24,75,.5,43,ink,.2)
for i,(t,m) in enumerate([('SERIAL MONITOR   /   115200',white),('18.0 cm [#################...]',mint),('[FAST STROBE]',amber)]):
 label(12,66.4,38-i*9,t,4,m,True)
part(11,-16,3,2,1.5,1,amber)
stage=1
floor=mat('101a25')
floor.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=0
part(0,0,-6,1000,1000,2,floor)
b.ops.object.camera_add()
cam=s.camera=b.context.object
cam.data.type='ORTHO'
cam.data.clip_end=1000
for loc,power,size in [((-80,-95,155),400000,115),((85,40,120),280000,90)]:
 b.ops.object.light_add(type='AREA',location=loc)
 o=b.context.object
 o.data.energy=power
 o.data.size=size
 o.rotation_euler=(Vector((0,-10,0))-o.location).to_track_quat('-Z','Y').to_euler()
# Labels are parallel to the image plane. Leaders go to the actual sockets.
for step in [2,3,1,4,5]:
 if os.getenv('STEPS') and str(step) not in os.environ['STEPS'].split(','):continue
 stage=10+step
 a={1:1,2:.54,3:.54,4:.59,5:.72}[step]
 if step<4:
  for i,t in enumerate(['S','NC','-','VCC','TRIG','ECHO','GND'],5):
   if step==2 and i<8 or step==3 and i>7:continue
   x=pins[i][0]
   color=amber if i<8 else mint
   part(x,-25.34,6,2.32,.15,6,color,.06)
   part(x,-24,10.05,2.25,2.25,.04,color)
   part(x,-24,10.1,1.45,1.45,.08,black)
   if step==3:
    for k in range(4):disk(x,-24,10.7+k,.18,.5,amber)
   u=({1:-8,2:-4.346,3:-14.76}[step]+(i-{1:8,2:9.5,3:6}[step])*{1:8.8,2:13,3:15}[step])
   y=-25.4-10*math.sin(a)
   z=3-10*math.cos(a)
   # Place overlay toward camera so it clears the studio floor.
   y-=15*math.cos(a)
   z+=15*math.sin(a)
   wire(color,(x,-25.5,3),(x,-26.5,3),(u,y,z),r=.085)
   for j,txt in enumerate(['D'+str(i),t]):
    off=2.3+j*3.4
    tag=label(u,y-off*math.sin(a),z-off*math.cos(a),txt,3.05 if j==0 else 2.25,color)
    tag.rotation_euler.x=math.pi/2-a
 for o in s.objects:
  n=o.get('stage',1)
  o.hide_render=n not in [1,stage,step] and not(n==2 and step in [4,5])
 target=Vector({1:(-3,-7,4),2:(-4,-23,12),3:(-12,-23,14),4:(13,18,19),5:(-5,0,9)}[step])
 cam.location=target+Vector((0 if step<4 else 42,-180,180*math.tan(a)))
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.ortho_scale={1:99,2:77,3:83,4:149,5:113}[step]
 s.render.resolution_x,s.render.resolution_y=(1440,1080)
 s.render.filepath=os.path.abspath('site/sentry.webp' if step==5 else 'site/steps/step-%02d.webp'%step)
 b.ops.render.render(write_still=True)
