"""Run from repo root with blender -b -t 5 -P tools/render.py"""
import bpy as b, math, os, sys
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=12
s.cycles.use_denoising=False
s.render.resolution_percentage=100
s.render.image_settings.file_format='WEBP'
s.render.image_settings.quality=73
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
def resistor(x,y,z):
 part(x,y,z,2.4,6.6,2.4,tan,.95)
 for i,m in enumerate([red,red,mat('874520'),gold]):part(x,y-2+i*1.35,z,2.48,.42,2.48,m,.18)
def lamp(x,y,z,m):
 disk(x,y,z+2,5,4,m)
 part(x,y,z+4,5,5,5,m,0,'sphere')
 disk(x,y,z+.25,5.6,.6,m)
 for i in [-1,1]:disk(x+i*1.27,y,z-2,.48,5,silver)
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
for start,y,names in [(-30,-24,list(range(8))),(-8,-24,[8,9,10,11,12,13,'G','REF','SDA','SCL']),(-30,24,['A5','A4','A3','A2','A1','A0']),(-12,24,['Vin','G','G','5V','3V','RST','IO','-'])]:
 for i,n in enumerate(names):
  x=start+i*2.54
  pins[n]=(x,y,10)
  part(x,y,6,2.54,2.6,8,black,.12)
  part(x,y,10.02,1.25,1.25,.1,grey)
  label(x,y*.88,1.91,str(n),1.25)
stage=2
sensor(-4.19,-24,10)
stage=3
lamp(22,-28,23,red)
wire(silver,(20.73,-28,21),(18,-28,14),(4.73,-24,12),(4.73,-24,10),r=.25)
resistor(23,-22,14)
wire(silver,(23.27,-28,21),(23,-17,18),(23,-19,14),r=.25)
wire(silver,(23,-25,14),(17,-25,12),(7.24,-24,10),r=.25)
stage=4
part(46,-11,8,16,13,12,black,1)
wire(black,(52,-11,8),(67,-11,8),(80,25,5),(100,70,4),r=2)

stage=40
part(-17,15,28,54,2,24,black,1)
for i,t in enumerate(['SERIAL MONITOR     115200','94 cm   [####......]   CLEAR','52 cm   [#######...]   TRACK','16 cm   [#########.]   ALERT']):
 label(-17,13.9,35-i*4.6,t,2.7,[white,green,yellow,red][i],True)
stage=5
part(0,-62,0,165,55,9,white,1)
part(0,-62,4.51,164,4,.1,grey)
for y in [-85,-39]:
 for j,m in [(-1,red),(1,navy)]:
  part(0,y+j*4,4.55,159,.35,.1,m)
  for i in range(60):
   if i%6!=5:part((i-29.5)*2.54,y+j*1.27,4.54,1.18,1.18,.1,grey)
for i in range(63):
 x=(i-31)*2.54
 for j in [-1,1]:
  for k in range(5):part(x,-62+j*(3.81+k*2.54),4.54,1.25,1.25,.1,grey)
  if (i+1)%5==0:label(x,-62+j*16,4.6,str(i+1),1.5,grey)
stage=6
sensor(52.07,-72.16,5)
for i,(pin,m) in enumerate([('5V',red),(3,yellow),(2,green),('G',black)]):
 a,h,k=pins[pin]
 x=48.26+i*2.54
 wire(m,(a,h,k),(a,h,16),(x,-39,19+i),(x,-67,5))
stage=7
part(-34,-62,13,32,32,11,black,.6)
label(-34,-78.1,13,'1088AS',3,white,True)
for i in range(8):
 for j in range(8):
  x,y=-48+i*4,-48-j*4
  disk(x,y,18.55,3.38,.2,grey)
  stage=13
  if j%2==0 and i<6:disk(x,y,18.8,3.32,.4,lit)
  stage=7
rows=[9,14,8,12,1,7,2,5]
cols=[13,3,4,10,6,11,15,16]
for i,pin in enumerate(rows+cols):
 stage=8 if i<8 else 9
 x=-34.29+((pin-1 if pin<=8 else 16-pin)-3.5)*2.54
 y=-74.7 if pin<=8 else -49.3
 a,h,k=pins[i+4 if i<10 else 'A'+str(i-10)]
 if i>=8:
  rx=-76.2+(i-8)*2.54
  edge=-79-i*.22 if pin<=8 else -45+i*.22
  wire(black,(x,y,5),(x,edge,7),(rx,edge,10),(rx,y,5))
  resistor(rx,-62,7)
  wire(silver,(rx,-67,5),(rx,-62,7),(rx,-57,5),r=.23)
  x,y=rx,(-49.3 if pin<=8 else -74.7)
 way=[(-56-i*.95,-52,17)] if pin<=8 else []
 if i<8:
  way+= [(x,-82 if pin<=8 else -42,10)]
 wire([yellow,green,navy,red][i%4],(a,h,k),(a,h,16+i%4),*way,(x,y,5))
for i,m in enumerate([green,yellow,red]):
 stage=10+i
 x=1.27+10.16*i
 lamp(x,-69,9,mat('ffaf03',0,3) if i==1 else m)
 resistor(x+1.27,-62,7)
 wire(silver,(x+1.27,-67,5),(x+1.27,-62,7),(x+1.27,-57,5),r=.23)
 if i==0:
  wire(black,pins[1],(-27,-24,20),(-10,-40,16),(2.54,-49.3,5))
 else:
  wire(black,(x-8.89,-51.84,5),(x-4,-51,9),(x+1.27,-49.3,5))
 pin=rows[i]
 y=-72.16 if pin<=8 else -51.84
 a=-34.29+((pin-1 if pin<=8 else 16-pin)-3.5)*2.54
 edge=-81 if pin<=8 else -43
 wire(m,(a,y,5),(a,edge,7),(-13,edge,11),(x-1.27,-74.7,5))
b.ops.object.camera_add()
cam=s.camera=b.context.object
cam.data.type='ORTHO'
cam.data.clip_end=1000
for loc,power,size in [((-80,-95,155),400000,115),((85,40,120),280000,90)]:
 b.ops.object.light_add(type='AREA',location=loc)
 o=b.context.object
 o.data.energy=power
 o.data.size=size
 o.rotation_euler=(Vector((0,-40,0))-o.location).to_track_quat('-Z','Y').to_euler()
stage=1
floor=mat('151d27')
floor.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=0
part(0,0,-6,1000,1000,2,floor)
for step in [13,*range(1,13)]:
 if os.getenv('STEPS') and str(step) not in os.environ['STEPS'].split(','):continue
 for o in s.objects:
  n=o.get('stage',1)
  o.hide_render=n>step or (step>=5 and n in (2,3,4) and not(step==13 and n==4))
  if n==40:o.hide_render=step!=4
 target=Vector((0,-41,6) if step>=5 else (0,-6,9))
 cam.location=target+Vector((56,-171,163) if step>=5 else (34,-152,144))
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.ortho_scale=206 if step>=5 else 119
 s.render.resolution_x,s.render.resolution_y=(1440,990) if step==13 else (960,646)
 s.render.filepath=os.path.abspath('site/steps/step-%02d.webp'%step)
 b.ops.render.render(write_still=True)
 if step==13:
  import shutil
  shutil.copyfile(s.render.filepath,'site/sentry.webp')
