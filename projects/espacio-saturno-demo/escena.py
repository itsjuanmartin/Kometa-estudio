"""Atravesar los anillos de Saturno. Cycles por CPU, todo procedural.
python3 escena.py --out DIR (--frames 0,60 | --range a b) [--scale 1.0] [--threads 4]
Tramos: A acercamiento · B dentro del anillo (1 u = 1 m) · C anillos de canto"""
import bpy, sys, os, math, argparse, numpy as np
from mathutils import Vector
ap=argparse.ArgumentParser(); ap.add_argument('--out',required=True); ap.add_argument('--frames'); ap.add_argument('--range',nargs=2,type=int)
ap.add_argument('--scale',type=float,default=1); ap.add_argument('--threads',type=int,default=4); ap.add_argument('--spp',type=int,default=16)
a=ap.parse_args(); FPS=24; CUT1,CUT2,END=144,312,456
frames=[int(x) for x in a.frames.split(',')] if a.frames else list(range(*a.range))
rng=np.random.default_rng(7)
def smooth(x): x=np.clip(x,0,1); return x*x*x*(x*(6*x-15)+10)
def fbm1(n,octs,rough=.55,seed=1):
    r=np.random.default_rng(seed); y=np.zeros(n); amp=1
    for o in octs: y+=amp*np.interp(np.linspace(0,o,n),np.arange(o+1),r.uniform(-1,1,o+1)); amp*=rough
    return y
def img(name,arr):
    h,w,_=arr.shape; im=bpy.data.images.new(name,w,h,alpha=True,float_buffer=True); im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(arr.astype(np.float32).ravel()); im.update(); im.pack(); return im
# --- texturas
R0,R1=66.9,137.0
def ring_tex(n=8192):
    r=np.linspace(R0,R1,n); f=fbm1(n,[20,60,170,480,1300,3500],.72,3); g=fbm1(n,[9,40,130,400,1500],.7,5)
    al=np.interp(r,[66.9,74.4,74.6,91.8,92.1,99,104,117.4,117.6,117.9,121.9,122.2,133.3,133.4,133.75,133.8,136.7,136.8],[.01,.03,.14,.26,.72,.82,.97,.95,.9,.07,.12,.66,.6,.03,.03,.58,.5,0])
    al=np.clip(al*(1+.30*f*np.where(al>.8,.45,1)),0,.985)
    b=np.interp(r,[67,92,93,104,117,118,122,137],[.35,.45,.72,.86,.9,.45,.66,.6])*(1+.17*g)
    c=np.stack([b*1.0,b*.885,b*.73,al],-1); return np.clip(c,0,1)[None]
def noise2(w,h,cx,cy,seed):
    r=np.random.default_rng(seed).uniform(-1,1,(cy+1,cx)); x=np.arange(w)*cx/w; y=np.arange(h)*cy/h
    xi=x.astype(int); yi=y.astype(int); fx=x-xi; fy=(y-yi)[:,None]; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy); x1=(xi+1)%cx
    A=r[yi][:,xi]*(1-fx)+r[yi][:,x1]*fx; B=r[yi+1][:,xi]*(1-fx)+r[yi+1][:,x1]*fx; return A*(1-fy)+B*fy
def saturn_tex(w=4096,h=2048):
    v=np.linspace(0,1,h)[:,None]*np.ones((1,w))
    warp=sum(noise2(w,h,cx,cy,i)*am for i,(cx,cy,am) in enumerate([(10,40,.0035),(28,90,.002),(80,200,.0011),(200,420,.0006)]))
    q=np.clip(v+warp,0,1); band=fbm1(4096,[14,34,80,190,420],.62,11); b=np.interp(q,np.linspace(0,1,4096),band)
    lat=np.abs(q-.5)*2; base=np.array([.56,.35,.16]); pale=np.array([.84,.62,.34]); grey=np.array([.30,.33,.30])
    k=np.clip(.56+.5*b,0,1)[...,None]; c=base*(1-k)+pale*k; p=smooth((lat-.62)/.33)[...,None]*.7; c=c*(1-p)+grey*p
    c*=(1+.05*noise2(w,h,300,700,9))[...,None]; return np.concatenate([np.clip(c,0,1),np.ones((h,w,1))],-1)
# --- escena
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
S.render.engine='CYCLES'; C=S.cycles; C.device='CPU'; C.samples=a.spp; C.use_adaptive_sampling=True; C.adaptive_threshold=.05
C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.max_bounces=3; C.diffuse_bounces=2; C.glossy_bounces=1; C.transmission_bounces=1; C.transparent_max_bounces=6
C.caustics_reflective=C.caustics_refractive=False
S.render.threads_mode='FIXED'; S.render.threads=a.threads; S.render.use_persistent_data=True
S.render.resolution_x=int(720*a.scale); S.render.resolution_y=int(1280*a.scale); S.render.fps=FPS
S.render.use_motion_blur=True; S.render.motion_blur_shutter=.4; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.35
S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=96
class NT:
    def __init__(s,t): s.t=t
    def n(s,ty,**k):
        x=s.t.nodes.new(ty)
        for q,v in k.items():
            if q[0]=='i' and q[1:].isdigit(): x.inputs[int(q[1:])].default_value=v
            else: setattr(x,q,v)
        return x
    def l(s,o,i): s.t.links.new(o,i)
def mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; m.node_tree.nodes.clear(); t=NT(m.node_tree); return m,t,t.n('ShaderNodeOutputMaterial')
def ob(name,data,m=None):
    o=bpy.data.objects.new(name,data); S.collection.objects.link(o)
    if m: data.materials.append(m)
    return o
def mesh(name,v,f,smooth_=True):
    m=bpy.data.meshes.new(name); m.from_pydata(v,[],f); m.polygons.foreach_set('use_smooth',[smooth_]*len(m.polygons)); m.update(); return m
root=bpy.data.objects.new('root',None); S.collection.objects.link(root)
# planeta
m,t,o=mat('saturno'); tx=t.n('ShaderNodeTexImage',image=img('sat',saturn_tex())); uv=t.n('ShaderNodeUVMap'); d=t.n('ShaderNodeBsdfDiffuse'); lw=t.n('ShaderNodeLayerWeight',i0=.25)
mx=t.n('ShaderNodeMixRGB',i2=(.62,.46,.28,1)); mu=t.n('ShaderNodeMath',operation='MULTIPLY',i1=.55)
t.l(uv.outputs[0],tx.inputs[0]); t.l(lw.outputs[1],mu.inputs[0]); t.l(mu.outputs[0],mx.inputs[0]); t.l(tx.outputs[0],mx.inputs[1]); t.l(mx.outputs[0],d.inputs[0]); t.l(d.outputs[0],o.inputs[0])
bpy.ops.mesh.primitive_uv_sphere_add(segments=256,ring_count=128,radius=60.27); sat=bpy.context.object; sat.scale=(1,1,.902); sat.data.materials.append(m); sat.data.polygons.foreach_set('use_smooth',[True]*len(sat.data.polygons)); sat.parent=root
# anillo
N=720; ang=np.linspace(0,2*np.pi,N,endpoint=False); rad=[R0,80,95,110,125,R1]; v=[(r*math.cos(q),r*math.sin(q),0) for r in rad for q in ang]
f=[(i*N+j,(i+1)*N+j,(i+1)*N+(j+1)%N,i*N+(j+1)%N) for i in range(len(rad)-1) for j in range(N)]
m,t,o=mat('anillo'); co=t.n('ShaderNodeTexCoord'); ln=t.n('ShaderNodeVectorMath',operation='LENGTH'); mr=t.n('ShaderNodeMapRange',i1=R0,i2=R1); cb=t.n('ShaderNodeCombineXYZ',i1=.5)
tx=t.n('ShaderNodeTexImage',image=img('ring',ring_tex()),extension='EXTEND'); d=t.n('ShaderNodeBsdfDiffuse'); tl=t.n('ShaderNodeBsdfTranslucent'); ms=t.n('ShaderNodeMixShader',i0=.3); tr=t.n('ShaderNodeBsdfTransparent'); mm=t.n('ShaderNodeMixShader')
fade=t.n('ShaderNodeMath',operation='MULTIPLY',i1=1.0); geo=t.n('ShaderNodeNewGeometry'); gl=t.n('ShaderNodeVectorMath',operation='LENGTH'); fm=t.n('ShaderNodeMapRange',i1=-2,i2=-1)
t.l(co.outputs['Object'],ln.inputs[0]); t.l(ln.outputs['Value'],mr.inputs[0]); t.l(mr.outputs[0],cb.inputs[0]); t.l(cb.outputs[0],tx.inputs[0])
for s_ in (d,tl): t.l(tx.outputs[0],s_.inputs[0])
t.l(d.outputs[0],ms.inputs[1]); t.l(tl.outputs[0],ms.inputs[2]); t.l(geo.outputs['Position'],gl.inputs[0]); t.l(gl.outputs['Value'],fm.inputs[0]); t.l(tx.outputs[1],fade.inputs[0]); t.l(fm.outputs[0],fade.inputs[1])
t.l(fade.outputs[0],mm.inputs[0]); t.l(tr.outputs[0],mm.inputs[1]); t.l(ms.outputs[0],mm.inputs[2]); t.l(mm.outputs[0],o.inputs[0])
ring=ob('anillo',mesh('anillo',v,f),m); ring.parent=root
# cielo
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; t=NT(W.node_tree); t.t.nodes.clear(); co=t.n('ShaderNodeTexCoord'); bgs=[]
o=t.n('ShaderNodeOutputWorld'); add=t.n('ShaderNodeMixRGB',blend_type='ADD',i0=1)
for i,(sc,th,g) in enumerate([(130,.045,9),(55,.028,26)]):
    vo=t.n('ShaderNodeTexVoronoi',i2=float(sc)); mr=t.n('ShaderNodeMapRange',i1=th*1.6,i2=0.0,i3=0.0,i4=float(g)); po=t.n('ShaderNodeMath',operation='MULTIPLY'); sp=t.n('ShaderNodeSeparateColor'); p2=t.n('ShaderNodeMath',operation='POWER',i1=5.0)
    t.l(co.outputs['Generated'],vo.inputs[0]); t.l(vo.outputs['Distance'],mr.inputs[0]); t.l(vo.outputs['Color'],sp.inputs[0]); t.l(sp.outputs[0],p2.inputs[0]); t.l(mr.outputs[0],po.inputs[0]); t.l(p2.outputs[0],po.inputs[1]); t.l(po.outputs[0],add.inputs[1+i])
bg=t.n('ShaderNodeBackground'); blk=t.n('ShaderNodeBackground',i0=(.012,.012,.016,1)); lp=t.n('ShaderNodeLightPath'); mw=t.n('ShaderNodeMixShader'); t.l(add.outputs[0],bg.inputs[0]); t.l(lp.outputs['Is Camera Ray'],mw.inputs[0]); t.l(blk.outputs[0],mw.inputs[1]); t.l(bg.outputs[0],mw.inputs[2]); t.l(mw.outputs[0],o.inputs[0])
W.cycles.sampling_method='NONE'
sun=ob('sol',bpy.data.lights.new('sol','SUN')); sun.data.energy=3.5; sun.data.angle=.002; sun.rotation_euler=(-Vector((-.80,-.62,.42))).to_track_quat('-Z','Y').to_euler()
# hielo (tramo B)
ice=[]
if any(CUT1<=f<CUT2 for f in frames):
    m,t,o=mat('hielo'); d=t.n('ShaderNodeBsdfPrincipled'); nz=t.n('ShaderNodeTexNoise',i2=2.2,i3=8.0,i4=.65); co=t.n('ShaderNodeTexCoord'); cr=t.n('ShaderNodeValToRGB'); bp=t.n('ShaderNodeBump',i0=.7,i1=.25)
    cr.color_ramp.elements[0].position=.34; cr.color_ramp.elements[0].color=(.40,.27,.17,1); cr.color_ramp.elements[1].position=.62; cr.color_ramp.elements[1].color=(.80,.84,.90,1); d.inputs['Roughness'].default_value=.42
    t.l(co.outputs['Object'],nz.inputs[0]); t.l(nz.outputs[0],cr.inputs[0]); t.l(cr.outputs[0],d.inputs[0]); t.l(nz.outputs[0],bp.inputs['Height']); t.l(bp.outputs[0],d.inputs['Normal']); t.l(d.outputs[0],o.inputs[0])
    from mathutils import noise as mn
    bank=bpy.data.collections.new('banco')
    for k in range(8):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1); r=bpy.context.object; off=Vector((k*13.1,k*7.7,3)); st=Vector(rng.uniform(.65,1.15,3))
        for vv in r.data.vertices:
            p=vv.co.normalized(); h=1+.42*mn.noise(p*1.1+off)+.2*mn.noise(p*2.6+off)+.09*abs(mn.noise(p*6+off))+.035*mn.noise(p*15+off)-.22*max(0,.32-mn.voronoi(p*1.7+off)[0][0])/.32
            vv.co=Vector((p.x*st.x,p.y*st.y,p.z*st.z))*h
        r.data.polygons.foreach_set('use_smooth',[True]*len(r.data.polygons)); r.data.materials.append(m)
        for c in r.users_collection: c.objects.unlink(r)
        bank.objects.link(r)
    n=420000; rr=340*np.sqrt(rng.random(n)); th=rng.uniform(0,2*np.pi,n); s=np.clip(.16*(rng.random(n)**(-1/2.1)),.16,4.2); z=np.clip(rng.normal(0,2.6,n),-5,5)
    p=np.stack([rr*np.cos(th),rr*np.sin(th),z],1); hyp=np.hypot(p[:,0],p[:,1]+22); keep=hyp>s*1.5+2.0; p,s=p[keep],s[keep]; n=len(p)
    me=bpy.data.meshes.new('pts'); me.vertices.add(n); me.vertices.foreach_set('co',p.ravel())
    q=me.attributes.new('esc','FLOAT','POINT'); q.data.foreach_set('value',s); q=me.attributes.new('rot','FLOAT_VECTOR','POINT'); q.data.foreach_set('vector',rng.uniform(0,6.28,(n,3)).ravel())
    q=me.attributes.new('idx','INT','POINT'); q.data.foreach_set('value',rng.integers(0,8,n))
    po=ob('hielo',me); ng=bpy.data.node_groups.new('inst','GeometryNodeTree'); ng.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry'); ng.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry'); t=NT(ng)
    gi=t.n('NodeGroupInput'); go=t.n('NodeGroupOutput'); ip=t.n('GeometryNodeInstanceOnPoints'); ci=t.n('GeometryNodeCollectionInfo'); ci.inputs[0].default_value=bank; ci.inputs[1].default_value=True; ci.inputs[2].default_value=True; ip.inputs['Pick Instance'].default_value=True
    def at(nm,ty): x=t.n('GeometryNodeInputNamedAttribute',data_type=ty); x.inputs[0].default_value=nm; return x.outputs[0]
    t.l(gi.outputs[0],ip.inputs['Points']); t.l(ci.outputs[0],ip.inputs['Instance']); t.l(at('idx','INT'),ip.inputs['Instance Index']); t.l(at('rot','FLOAT_VECTOR'),ip.inputs['Rotation']); t.l(at('esc','FLOAT'),ip.inputs['Scale']); t.l(ip.outputs[0],go.inputs[0])
    po.modifiers.new('g','NODES').node_group=ng; ice=[po]
cam=ob('cam',bpy.data.cameras.new('cam')); S.camera=cam; cam.data.sensor_fit='VERTICAL'; cam.data.clip_end=1e7; cam.rotation_mode='QUATERNION'
def lerp(p,q,k): return Vector(p).lerp(Vector(q),float(k))
def pose(f):
    x=f/FPS; sh=Vector((mn_(x,1),mn_(x,2),mn_(x,3)))
    if f<CUT1:
        k=f/CUT1; e=1-(1-k)**1.0; e=.25*k+.75*k**2.3
        # curva Bézier hasta casi tocar el anillo B
        P=[Vector(p) for p in ((-60,-400,150),(-30,-260,120),(25,-150,45),(8,-106,1.0))]; u=1-e
        pos=P[0]*u**3+P[1]*3*u*u*e+P[2]*3*u*e*e+P[3]*e**3; tgt=lerp((0,0,-6),(0,-88,-3.2),smooth((k-.35)/.65)); return pos,tgt,.62+.18*k,.0+.12*math.sin(k*3),sh*.0008
    if f<CUT2:
        k=(f-CUT1)/(CUT2-CUT1); u=np.interp(k,[0,.3,.5,.7,1],[0,.36,.5,.62,1]); u=.5*u+.5*(k); z=62-u*108
        pos=Vector((0,-22-3*math.cos(k*3),z)); dn=np.interp(k,[0,.35,.62,1],[-.95,-.55,-.05,.42]); return pos,pos+Vector((.12*math.sin(k*2.5),1,dn)),.95,.10*math.sin(k*4),sh*.006
    k=(f-CUT2)/(END-CUT2); e=smooth(k*.92+.04); el=(1-smooth(k/.72))*.20; d=330+70*e; az=-.42+.35*e
    pos=Vector((d*math.sin(az)*math.cos(el),-d*math.cos(az)*math.cos(el),-d*math.sin(el))); return pos,Vector((0,0,0)),.68,.36*(1-.25*e),sh*.0005
def mn_(x,s): return math.sin(x*5.1+s*2)+.5*math.sin(x*11.3+s*5)+.25*math.sin(x*23.7+s)
def place(f,key):
    pos,tgt,fov,roll,sh=pose(f); from mathutils import Quaternion
    q=((tgt-pos).normalized()+sh).to_track_quat('-Z','Y')@Quaternion((0,0,1),roll)
    cam.location=pos; cam.rotation_quaternion=q; cam.data.angle=fov
    cam.keyframe_insert('location',frame=key); cam.keyframe_insert('rotation_quaternion',frame=key)
os.makedirs(a.out,exist_ok=True)
for f in frames:
    B=CUT1<=f<CUT2; path=f'{a.out}/f{f:04d}.jpg'
    if os.path.exists(path) and not a.frames: continue
    cam.animation_data_clear(); place(f,f+1); place(f+.45,f+2)
    root.scale=(1000,)*3 if B else (1,)*3; root.location=(0,104000,0) if B else (0,0,0); fm.inputs[1].default_value=170 if B else -2; fm.inputs[2].default_value=330 if B else -1
    for i in ice: i.hide_render=not B
    cam.data.clip_start=.05 if B else .01; S.frame_set(f+1); S.render.filepath=path; bpy.ops.render.render(write_still=True)
