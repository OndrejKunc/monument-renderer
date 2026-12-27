"""Headless Bullet bake for the Berlin wall, started by abbey_break.py.

Only computes rigid-body trajectories. Rendering stays in Monument. Coordinates
are in the film's Y-up frame, including gravity; Blender's camera is unused.
"""
def bake(source,destination):
    import bpy
    from mathutils import Vector, Quaternion
    import numpy as np
    raw=np.load(source)
    parts=raw['centres']
    hulls=np.split(raw['points'],np.cumsum(raw['counts'])[:-1])
    start=raw['starts']
    fps=int(raw['fps'])
    first=float(raw['zero'])
    total=int(raw['length'])
    linear=raw['impulse']
    angular=raw['spin']
    mass=raw['masses']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.gravity=(.0,-9.81,.0)
    s.render.fps=fps
    s.render.fps_base=1.
    s.frame_start=1
    s.frame_end=total
    bpy.ops.rigidbody.world_add()
    world=s.rigidbody_world
    world.time_scale=1.
    world.substeps_per_frame=6
    world.solver_iterations=18
    world.use_split_impulse=True
    world.point_cache.frame_start=1
    world.point_cache.frame_end=total
    actors=[]
    def create(name,center,vertices,active=True):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(vertices.tolist(),[],[])
        body=bpy.data.objects.new(name,mesh)
        s.collection.objects.link(body)
        body.location=Vector(center)
        bpy.context.view_layer.objects.active=body
        body.select_set(True)
        bpy.ops.rigidbody.object_add(type='ACTIVE' if active else 'PASSIVE')
        body.select_set(False)
        rigid=body.rigid_body
        rigid.collision_shape='CONVEX_HULL' if active else 'BOX'
        rigid.use_margin=True
        rigid.collision_margin=.0014
        rigid.restitution=.102
        rigid.friction=.744
        return body
    # Ground plane and two rigid abutments beyond the kerf.
    cube=np.asarray([[x,y,z] for x in (-.5,.5) for y in (-.5,.5) for z in (-.5,.5)])
    create('roadway',(.0,-.741,.0),cube*[30.,1.482,28.],False)
    for k in (-1.,1.):
        create('corner',(k*6.701,1.658,.0),cube*[3.799,3.319,.2],False)
    for i,origin in enumerate(parts):
        body=create(f'Concrete {i}',origin,hulls[i]-origin)
        actors.append(body)
        rigid=body.rigid_body
        rigid.mass=float(mass[i])
        rigid.linear_damping=.087
        rigid.angular_damping=.197
        body.rotation_mode='QUATERNION'
        wake=int(round((float(start[i])-first)*fps))+1
        rigid.kinematic=True
        rigid.keyframe_insert(data_path='kinematic',frame=1)
        rigid.kinematic=False
        rigid.keyframe_insert(data_path='kinematic',frame=wake)
        velocity=Vector(linear[i])
        omega=Vector(angular[i])
        axis=omega.normalized()
        for df in (-4,-3,-2,-1):
            # A brief ramp through the failing joint transfers momentum
            # to Bullet before the broken section is freely simulated.
            t=(df+4)*(.5+.25*min(2,df+4))/fps
            body.location=Vector(origin)+velocity*t
            body.rotation_quaternion=Quaternion(axis,omega.length*t)
            body.keyframe_insert(data_path='location',frame=wake+df)
            body.keyframe_insert(data_path='rotation_quaternion',frame=wake+df)
    poses=np.zeros((total,len(parts),7),dtype=np.float32)
    for j in range(total):
        s.frame_set(1+j)
        deps=bpy.context.evaluated_depsgraph_get()
        for i,body in enumerate(actors):
            loc,rot,_=body.evaluated_get(deps).matrix_world.decompose()
            poses[j,i,:3]=loc[:]
            poses[j,i,3:]=[rot.x,rot.y,rot.z,rot.w]
    np.savez_compressed(destination,poses=poses)
    print(f'{len(actors)} fragments, {total} frames at {fps} Hz')

if __name__=='__main__':
    import sys
    bake(*sys.argv[sys.argv.index('--')+1:])
