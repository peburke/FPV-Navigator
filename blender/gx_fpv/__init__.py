bl_info = {"name":"RadioMaster FPV", "author":"Peter / Codex","version":(1,1,0),"blender":(5,2,0),"category":"3D View"}
import bpy, math, time, ctypes, os, struct, sys, traceback
from mathutils import Vector as V, Quaternion as Q
import bmesh
from mathutils.bvhtree import BVHTree
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'driver'))
try:
    import hid
finally:
    sys.path.pop(0)

def find_radio(hid):
    # EdgeTX Classic uses a common USB ID but a model-specific product name.
    for vid, pid, source in ((0x1209, 0x4F54, 'EdgeTX USB'),
                             (0x303A, 0x1001, 'TinyUSB wireless')):
        for info in hid.enumerate(vid, pid):
            if info.get('usage_page') != 1 or info.get('usage') not in (4, 5):
                continue
            # The ESP32 USB ID is also used by unrelated devices.
            if vid == 0x303A and info.get('product_string') != 'RadioMaster Wireless Joystick':
                continue
            return info['path'], source
    raise OSError('Connect EdgeTX USB or ELRS dongle')


def decode_classic(data):
    # Some EdgeTX builds append a one-byte battery reading (e.g. Boxer).
    if len(data) not in (19, 20):
        raise OSError('Select Classic Joystick mode')
    packet = bytes(data)
    axes = struct.unpack_from('<8H', packet, 3)
    if max(axes) > 2048:
        raise OSError('Expected Classic axes (0-2048)')
    return int.from_bytes(packet[:3], 'little'), [x / 1024 - 1 for x in axes]


class Quad:
    geometry_dirty=True
    surfaces=None
    contact=''
    contact_until=0
    def refresh_meshes(self):
        graph=bpy.context.evaluated_depsgraph_get()
        visible=[o for o in bpy.context.view_layer.objects
                 if o.type=='MESH' and o.visible_get(viewport=self.space)]
        keys=tuple(o.as_pointer() for o in visible)
        if not self.geometry_dirty and keys==getattr(self,'keys',None): return
        surfaces=[]
        for obj in visible:
            evaluated=obj.evaluated_get(graph)
            bm=bmesh.new()
            try:
                bm.from_mesh(evaluated.data)
                if not bm.faces: continue
                bm.transform(evaluated.matrix_world)
                surfaces.append((obj.name,BVHTree.FromBMesh(bm)))
            finally:
                bm.free()
        self.keys=keys
        self.surfaces=surfaces
        self.geometry_dirty=False

    def travel(self,h):
        # The flight position is the bottom of a spherical hull.
        radius=self.scale*.018
        offset=V((0,0,radius))
        count=max(1,math.ceil(self.vel.length*h/(radius*.4)))
        for _ in range(count):
            self.pos+=self.vel*(h/count)
            for iteration in range(4):
                changed=False
                for name,tree in self.surfaces:
                    center=self.pos+offset
                    point,normal,face,d=tree.find_nearest(center,radius)
                    if point is None or d>=radius: continue
                    if d>radius*1e-5:
                        normal=(center-point).normalized()
                    elif self.vel.dot(normal)>0:
                        normal.negate()
                    self.pos+=normal*(radius*1.0001-d)
                    incoming=self.vel.dot(normal)
                    if incoming<0:
                        self.vel-=normal*incoming
                    if normal.z>.85:
                        self.vel*=math.exp(-6*h/count)
                    self.contact=name
                    self.contact_until=time.monotonic()+.55
                    changed=True
                if not changed: break
            if self.pos.z<=0: break
    device=None
    active=False
    status='Stopped'
    retry=0
    def start(self,area):
        if self.active: self.stop()
        self.area=area
        self.space=s=area.spaces.active
        self.r=r=s.region_3d
        self.saved=(r.view_perspective,r.view_location.copy(),r.view_distance,r.view_rotation.copy(),s.lens,s.clip_start)
        self.scale=max(.1,r.view_distance)
        right=r.view_rotation@V((1,0,0))
        self.heading=math.atan2(right.y,right.x)
        self.origin=r.view_location-Q((0,0,1),self.heading)@V((0,self.scale,0))
        self.origin.z=0
        self.active=True
        self.geometry_dirty=True
        self.high=False
        self.last=time.monotonic()
        self.reset()
    def reset(self):
        self.contact_until=0
        self.pos=self.origin.copy()
        self.vel=V()
        self.q=Q((0,0,1),self.heading)
        self.armed=False
        self.status='Lower throttle to start'
        self.draw(False)
    def draw(self,flat):
        r=self.r
        r.view_perspective='PERSP'
        self.space.lens=48
        self.space.clip_start=min(self.saved[5],self.scale*.002)
        r.view_rotation=self.q@Q((1,0,0),math.radians(90 if flat else 100))
        r.view_distance=self.scale
        r.view_location=self.pos+V((0,0,.018*self.scale))+r.view_rotation@V((0,0,-self.scale))
        r.update()
        self.area.tag_redraw()
    def disconnect(self):
        if self.device: self.device.close()
        self.device=None
        self.armed=False
    def stop(self):
        self.surfaces=None
        self.geometry_dirty=True
        self.active=False
        self.disconnect()
        self.status='Stopped'
        try:
            r=self.r
            r.view_perspective,r.view_location,r.view_distance,r.view_rotation,self.space.lens,self.space.clip_start=self.saved
            r.update()
            self.area.tag_redraw()
        except (ReferenceError,AttributeError,RuntimeError): pass
    def read(self,now):
        if not self.device:
            if now<self.retry: return None
            self.retry=now+1
            path,self.source=find_radio(hid)
            self.device=hid.device()
            self.device.open_path(path)
            self.device.set_nonblocking(1)
            self.received=now
            self.axes=None
        for _ in range(128):
            data=self.device.read(64)
            if not data: break
            _,self.axes=decode_classic(data)
            self.received=now
        if now-self.received>.15:
            self.armed=False
            if now-self.received>2: self.disconnect()
            return None
        return self.axes
    def advance(self,a,dt):
        high=a[5]>.5
        if high and not self.high: self.reset()
        self.high=high
        if high or a[4]>.5:
            self.status='Reset - lower switch 6' if high else 'Paused by switch 5'
            return
        t=(a[0]+1)/2
        if t<.04: self.armed=True
        if not self.armed:
            self.status='Lower throttle to start'
            return
        self.refresh_meshes()
        dt*=.175 if abs(a[4])<=.5 else .7
        def curve(x): return math.copysign((max(0,abs(x)-.08)/.92)**1.5,x)
        rates=V((-320*curve(a[2]),320*curve(a[1]),-220*curve(a[3])))
        steps=max(1,math.ceil(dt/.005))
        h=dt/steps
        g=self.scale*1.6
        for _ in range(steps):
            if rates.length and (self.pos.z>0 or t>.48):
                self.q=self.q@Q(rates.normalized(),math.radians(rates.length*h))
                self.q.normalize()
            self.vel+=(self.q@V((0,0,4*g*t*t))-V((0,0,g))-self.vel*(.38+.24*self.vel.length/self.scale))*h
            self.travel(h)
            if self.pos.z<=0:
                self.pos.z=0
                self.vel=V()
                right=self.q@V((1,0,0))
                self.q=Q((0,0,1),math.atan2(right.y,right.x))
        self.status='Acro   Z %.2f   Throttle %.0f%%'%(self.pos.z,100*t)
        if time.monotonic()<self.contact_until:
            self.status='Contact: '+self.contact
        self.draw(abs(a[5])<=.5)

quad=Quad()
def tick():
    if not quad.active: return .15
    try:
        now=time.monotonic()
        dt=min(.05,now-quad.last)
        quad.last=now
        if not any(quad.area==a and a.type=='VIEW_3D' for w in bpy.context.window_manager.windows for a in w.screen.areas):
            quad.stop()
            return .15
        a=quad.read(now)
        pid=ctypes.c_ulong()
        user=ctypes.windll.user32
        user.GetForegroundWindow.restype=ctypes.c_void_p
        user.GetWindowThreadProcessId(ctypes.c_void_p(user.GetForegroundWindow()),ctypes.byref(pid))
        if not a: quad.status='Waiting for radio'
        elif pid.value!=os.getpid(): quad.status='Paused - focus Blender'
        else: quad.advance(a,dt)
        quad.area.tag_redraw()
    except OSError as exc:
        quad.disconnect()
        quad.status=str(exc)
    except Exception:
        traceback.print_exc()
        quad.stop()
    return .016

class GX_OT_toggle(bpy.types.Operator):
    bl_idname='view3d.gx_flight'
    bl_label='Toggle FPV'
    def execute(self,context):
        if quad.active: quad.stop()
        else: quad.start(context.area)
        return {'FINISHED'}
class GX_OT_reset(bpy.types.Operator):
    bl_idname='view3d.gx_reset'
    bl_label='Reset to ground'
    def execute(self,context):
        if quad.active: quad.reset()
        return {'FINISHED'}
class GX_PT_radio(bpy.types.Panel):
    bl_label='RadioMaster Acro'
    bl_idname='GX_PT_radio'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='FPV'
    def draw(self,context):
        l=self.layout
        l.operator('view3d.gx_flight',text='Stop and restore view' if quad.active else 'Start FPV')
        if quad.active: l.operator('view3d.gx_reset')
        if quad.device: l.label(text=quad.source)
        l.label(text=quad.status)
        l.label(text='5   Normal / Slow / Pause')
        l.label(text='6   Tilt / Level / Reset')

@bpy.app.handlers.persistent
def before_load(*args):
    if quad.active: quad.stop()
classes=(GX_OT_toggle,GX_OT_reset,GX_PT_radio)
@bpy.app.handlers.persistent
def mesh_changed(scene,graph):
    if quad.active and any(isinstance(u.id,(bpy.types.Mesh,bpy.types.Object))
                           and (u.is_updated_geometry or u.is_updated_transform)
                           for u in graph.updates):
        quad.geometry_dirty=True

def register():
    bpy.app.handlers.depsgraph_update_post.append(mesh_changed)
    for c in classes: bpy.utils.register_class(c)
    bpy.app.handlers.load_pre.append(before_load)
    bpy.app.timers.register(tick,persistent=True)
def unregister():
    bpy.app.handlers.depsgraph_update_post.remove(mesh_changed)
    before_load()
    bpy.app.handlers.load_pre.remove(before_load)
    if bpy.app.timers.is_registered(tick): bpy.app.timers.unregister(tick)
    for c in reversed(classes): bpy.utils.unregister_class(c)
