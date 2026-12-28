"""Anatomy, costume and blocking for the citizens on the avenue.

Bind pose faces local +Z, distances in metres. Only the principals get the
close inserts (carved collars, filigree, articulated fingers). Other citizens
share a small library of bodies across the distance bands. The material tag
describes the finish, the integer part of vertex AO identifies the bone.
"""
from functools import lru_cache
from math import cos,sin,pi,tau
import numpy as np
from scipy.interpolate import CubicSpline
from monument.geometry import ball, rim, ribbon, surface, join, mat
from monument.space import T,S,X,Y,Z,v,unit
from vesper_cloth import gown,sleeve,SLEEVE

GILT=mat('f3b35d',.768,.313,0,.27,362)
NACRE=mat('906454',.037,.518,0,.18,363)
BOOT=mat('3a2831',.103,.442,0,.19,364)
PEARL=mat('fad084',.16,.33,.41,.13,367)
VELUM=mat('834253',.019,.551,0,.29,368)
THROAT,HEAD,SHIN,HAND,CLASP=2,3,5,7,8

def xyz(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),-1)

def curve(points,n):
    p=v(points)
    return CubicSpline(np.linspace(0,1,len(p)),p)(np.linspace(0,1,n))

def rings(x,y,z,tex=None):
    """Stitched circumference with a separate UV seam."""
    p=surface(x,y,z,uv=tex)
    normals=p.data[:,3:6].reshape(*np.broadcast_shapes(x.shape,y.shape,z.shape),3)
    normals[:,0]=normals[:,-1]=unit(normals[:,0]+normals[:,-1])
    return p

def section(profile,n):
    # Height, radius, depth and forward offset.
    h,w,d,b=v(profile).T[:,:,None]
    t=np.linspace(-pi,pi,n+1)
    return rings(w*np.sin(t),h,b+d*np.cos(t))

# Viewed from within the procession. A tall, swept-back cranium rises
# out of a ribbed neck. Never build a face, an eye or a mouth in this set.
SHELL=mat('353539',.147,.403,0,.16,371)
CHITIN=mat('413933',.129,.441,0,.217,366)

def gauss(t):
    return np.exp(-t*t)

def head(add,lod,style):
    # The long axis is inclined towards the camera from the nape up.
    # Sections are cut perpendicular to that axis, with a planar keel
    # tapering continuously to the silhouette of the crown.
    n=[10,24,53,113][lod]
    m=[9,14,30,69][lod]
    reach=[.383,.293,.311,.329,.261][style]
    high=[.357,.397,.344,.316,.399][style]
    broad=[1.007,.951,.887,1.073,.966][style]
    bevel=[.0,.027,.033,.016,.028][style]
    def scalp(t,a,raise_by=0.):
        x0=np.maximum(.0,np.sin(pi*t))
        fall=x0**.61*(1.296-.654*t)
        keel=gauss((abs(a)-pi)/.283)
        steps=np.cos(18.*a+2.17*t)+.43*np.sin(39.*a-13.7*t)
        radius=(.131+.016*keel+.0017*steps)*broad*fall+raise_by
        x=radius*np.sin(a)*(1.-.061*np.cos(a))
        d=(.141+.013*keel+.0017*steps)*fall+raise_by
        h=1.711+high*(1.-(1.-t)**1.331)+.581*d*np.cos(a)+bevel*fall
        z=.087-reach*(t**1.36)+.864*d*np.cos(a)-.038*fall
        # A family resemblance, with differences in the size and sweep
        # of the three subtly projecting crests along the crown.
        end=gauss((t-.97)/.217)
        ridge0=gauss((abs(a)-2.69)/.373)
        ridge1=gauss((abs(a)-1.713)/.446)
        tip=fall*end*(ridge0+.47*ridge1)
        h+=tip*(.073+.041*np.cos(style*1.713))
        z-=tip*(.031+.037*np.sin(style*.713))
        x*=1.+.139*ridge1*end
        return xyz(x,h,z)
    a=np.linspace(-pi,pi,n+1)
    t=np.linspace(.00011,.99989,m+1)[:,None]
    p=scalp(t,a)
    add(rings(*np.moveaxis(p,-1,0)),SHELL,HEAD,.71+.217*t+.017*np.cos(13.*a))
    throat=section([(1.48,.117,.103,.026),(1.58,.116,.107,.027),(1.644,.087,.096,.037),
                    (1.711,.077,.089,.056),(1.756,.073,.079,.047),(1.796,.067,.041,.039)],n)
    add(throat,CHITIN,THROAT,.691)
    if not lod:return
    # A ribbed high collar covers the base, opening out towards the mantle.
    add(section([(1.569,.161,.14,.006),(1.621,.149,.143,.01),(1.656,.124,.119,.021),
                 (1.681,.117,.119,.021),(1.693,.103,.113,.039)],n),SLEEVE,THROAT,.877)
    for y,r,d,b in [(1.61,.156,.151,.009),(1.68,.117,.123,.021)]:
        add(rim(.037,n,6).place(T(0,y,b)@S(r,.163,d)),GILT,THROAT)
    u=np.linspace(.0,1.,m+1)
    # A pair of continuous, overlapping swept plates. No separate horns,
    # free tips, spines or antennae. Movement is in the neck and shoulders.
    for side in (-1,1):
        for r in range(1 if lod==1 else 3):
            along=.113+.127*r+(.847-.139*r)*u
            sweep=1.04+.391*r+(1.576-.373*r)*u**.77+.063*np.sin(pi*u+style)
            half=(.413-.039*r)*np.sin(pi*u)**.581
            b=np.linspace(-1.,1.,[2,5,8,14][lod])[:,None]
            arch=np.sin(pi*u)**.417
            layer=scalp(along[None,:],side*(sweep+side*b*half),
                        arch*(.011+.022*(1.-b*b))+.00141)
            add(surface(*np.moveaxis(layer,-1,0),flip=True),CHITIN if r!=1 else SHELL,HEAD,.91)
            if lod>=2:
                border=scalp(along,side*(sweep+half),arch*.011+.00171)
                add(ribbon(border,.00026+arch*(.0041 if r==0 else .0021),7),GILT if r!=1 else SHELL,HEAD,.941)
                if lod==3:
                    for tick in (.467,.623,.761):
                        line=scalp(along,side*(sweep+half*tick),arch*(.011+.022*(1.-tick*tick))+.002)
                        add(ribbon(line,.00036+.0009*arch,5),GILT if tick==.467 and r==0 else SHELL,HEAD)
    # Each raised ridge is grown from the same head surface. The crossed
    # shell layers must all taper to the same point where they meet it.
    # This also leaves a single, uninterrupted line against the backlight.
    if lod>=2:
        for side in (-1,1):
            counts=(5,4,3,6,4)
            count=counts[style]
            for j in range(count):
                f=j/max(count-1,1)
                a0=.671+1.197*f
                a1=2.89-.213*f
                start=.076+.049*j
                stop=.997-.021*f
                t=start+(stop-start)*u
                s=(1.-(1.-u)**1.353)
                a=side*(a0+(a1-a0)*s-.131*np.sin(1.73*pi*u+.61*style))
                core=np.sin(pi*u)**.73
                thickness=.00171+(.0147-.0041*f)*core
                middle=scalp(t,a,core*(.013+.011*f))
                add(ribbon(middle,thickness,9 if lod==2 else 13),SHELL,HEAD,.819)
                if lod==3:
                    for m0 in (-1,1):
                        angle=a+side*m0*core*(.059-.017*f)
                        strand=scalp(t,angle,core*(.024+.007*f))
                        add(ribbon(strand,.00053+.0023*core,6),
                            CHITIN if (j+m0)%4 else GILT,HEAD,.83)
    # A fluted sagittal plate, wrapping the back of the cranium rather
    # than a separate ball above it. Vertices share the skull parametrisation.
    t=.123+.875*u
    r=np.linspace(-1.,1.,[3,9,17,41][lod])[:,None]
    flare=np.sin(pi*u)**.581
    width=(.267+.097*np.sin(pi*u+.619*style))*flare
    flute=(.011+.016*gauss(r/.361)+.0053*np.cos(r*6.7*pi+u))
    height=flare*flute*(1.-r*r)
    plate=scalp(t,pi+r*width,.001+height)
    add(surface(*np.moveaxis(plate,-1,0)),CHITIN,HEAD,.827+.073*np.cos(6.7*r*pi+u))
    if lod>=2:
        for side in (-1,1):
            # A row of overhanging ridges at the base is older and longer
            # than the tightly packed lamellae near the crown.
            for j in range(9 if lod==3 else 5):
                f=j/(8. if lod==3 else 4.)
                radius=(.0057-.0013*f)*np.sin(pi*u)**.513+.00037
                path=.137+.51*f+u*(.173-.031*f)
                base=pi-(.737-.331*f)*(1.-u**1.49)-.276
                lip=scalp(path,base*side,.0041+.0041*(1.-u))
                add(ribbon(lip,radius,7),CHITIN,HEAD,.726+.07*f)
                if lod==3 and j%2==style%2:
                    vein=scalp(path,base*side,.0041+.0041*(1.-u)+radius*.93)
                    add(ribbon(vein,.273*radius,6),GILT,HEAD,.841)
            # Tiny perforations and an asymmetric ear clasp help each
            # foreground silhouette read as a different individual.
            if side==(-1 if style%2 else 1):
                at=scalp(np.array(.361),side*1.711,.031)
                add(ball(15,9).place(T(at)@S(.012,.014,.017)),GILT,HEAD,.761)
                add(rim(.093,27,6).place(T(at)@T(.0037*side,-.027,0)@Z(1.431)@S(.031,.021,.017)),GILT,HEAD,.851)
    spine=scalp(.061+.933*u,np.full_like(u,pi),.004+.023*np.sin(pi*u)**.579)
    add(ribbon(spine,.0009+.006*flare,9),SHELL,HEAD,.887)
    if lod>=2:
        # Vertebral scales bridge the recessed gap from the back of the
        # head to the collar. Each plate is itself a rounded cross-section.
        for j in range(8):
            f=j/7.
            y=1.654+.143*f
            z=-.076-.024*np.sin(f*pi)-.086*f**2.473
            w=.071-.016*f+.0041*np.sin(f*9.17+style)
            arc=np.linspace(-1.,1.,n//2)
            line=xyz(w*arc,y+.019*arc*arc+.0041*np.sin(arc*4.37+f),z+.033*arc*arc-.0041*np.cos(9.*arc+f))
            add(ribbon(line,.013-.003*abs(arc),10),CHITIN,THROAT,.743)
            add(ball(14,8).place(T(0,y,z*.41)@S(.049,.041,.067+.033*f)),SHELL,THROAT,.769)
            add(ribbon(line+v([.0,.004,-.011]),.0017-.001*abs(arc),6),GILT if j%3==style%3 else SHELL,THROAT)
        for k in (-1,1):
            p=curve([[.063*k,1.565,-.097],[.093*k,1.62,-.09],[.084*k,1.694,-.047],
                     [.074*k,1.771,-.067],[.061*k,1.827,-.106]],27)
            add(ribbon(p,.0051,8),GILT,THROAT)
        for j in range(6):
            add(rim(.029,n,6).place(T(0.,1.679+.016*j,.031+j*.003)@X(-.11)
                                     @S(.087-.001*j,.098,.103)),CHITIN,THROAT,.817)
    if lod==3:
        # A hairline of reflected gold cut into each side of the keel.
        for k in (-1,1):
            for j in range(3):
                arc=.116+.829*u
                off=.047+.021*j+.091*np.sin(pi*u)
                p=scalp(arc,(pi-off)*k,.007-.001*j)
                add(ribbon(p,.0013+.0007*np.sin(pi*u),6),GILT if j==0 else CHITIN,HEAD)
            for j in range(11):
                x=.071+.011*j
                where=scalp(np.array(.197+.053*j),np.array((pi-x)*k),.008)
                add(ball(7,4).place(T(where)@S(.0031)),GILT,HEAD)

SCUTE=mat('4b3b38',.107,.419,0,.24,368)
JADE=mat('1e4942',.24,.217,0,.17,362)
HAND_MATERIAL={'skin':NACRE,'nail':VELUM,'scale':SCUTE,'metal':GILT,'jade':JADE}

def free_hand(add,lod,k,style):
    from vesper_hand import specimen,relaxed,distant_hand
    if lod==1:
        add(relaxed(distant_hand(),k,style),NACRE,HAND,.817)
        return
    for mesh,key,ao in specimen(lod-2):
        add(relaxed(mesh,k,style),HAND_MATERIAL[key],HAND,.931*ao)


def limbs(add,lod,style,role):
    for k in (-1,1):
        n=[5,7,13,30][lod]
        if lod:
            sleeve(add,lod,style,k)
            if k==role:
                joining_hand(add,k)
            else:
                free_hand(add,lod,k,style)
        ankle=T(.104*k,0,0)
        if lod:
            greave=section([( .044,.063,.071,-.011),(.144,.061,.071,.0),(.221,.049,.051,.0),
                            (.379,.071,.076,.0),(.591,.067,.067,.0),(.801,.076,.071,.0)],n)
            add(greave.place(ankle),BOOT,SHIN)
        shoe=section([(.002,.065,.132,.068),(.019,.079,.154,.073),(.046,.081,.157,.066),
                      (.079,.073,.131,.044),(.124,.064,.067,.011)],n)
        add(shoe.place(ankle),BOOT,SHIN)
        if lod>=2:
            for y in (.127,.164):
                add(rim(.061,19,5).place(ankle@T(y=y)@S(.067,.091,.072)),GILT,SHIN)

def joining_hand(add,k):
    """Both palms use one bind space. Flip the near hand about its long
    axis to bring the two sets of fingers into their opposing grooves.
    """
    from vesper_hand import specimen
    place=T(k*INSET,.93,0.)@S(k,1,k)
    for mesh,key,ao in specimen(2):
        add(mesh.place(place),HAND_MATERIAL[key],CLASP,.947*ao)


@lru_cache(None)
def citizen(lod,style,role=0):
    batches={}
    def add(shape,material,bone,ao=1.):
        if not lod and bone in (HEAD,THROAT):
            # Foreshortening from the high crane hides the nape. Extend
            # the distant proxy but preserve the crown and throat join.
            p=shape.data[:,:3]
            weight=1. if bone==HEAD else np.clip((p[:,1]-1.51)/.221,0.,1.)
            p[:,1]+=(.146+.027*style)*weight
            if bone==HEAD:
                p[:,1]+=.21*np.maximum(.0,p[:,1]-1.93)
                p[:,2]+=.19*np.minimum(.0,p[:,2])
        # AO never crosses an integer, even after camera interpolation.
        shape.data[:,8]=bone+np.clip(v(ao).reshape(-1),.01,.98)
        batches.setdefault(material,[]).append(shape)
    gown(add,lod,style)
    head(add,lod,style)
    limbs(add,lod,style,role)
    return [(join(*parts),material) for material,parts in batches.items()]

def aerial_crowd(cast,rng):
    """Small groups and single travellers share a drifting open aisle.

    Work at the midpoint of the move. Keep a little more room for robes
    in the walking direction and test the closest pass over the entire
    take. The lamp plinths begin at 5.72 m from the centre of the road.
    """
    half=1.63
    for side in (-1,1):
        bins={}
        placed=0
        for _ in range(4600):
            if placed>=423:
                break
            centre=rng.uniform(-206.,6.)
            if rng.random()<.211+.211*sin(.313*centre+2.17*side):
                continue
            x0=side*rng.uniform(.763,5.003)
            speed=1.344+.11*sin(.193*centre+.713*x0)+rng.uniform(-.041,.041)
            angle=pi+rng.uniform(-.039,.039)
            for i in range(int(rng.integers(1,5))):
                x,z=x0,centre
                if i:
                    # An irregular arc about a companion, with a bias
                    # towards side-by-side pairs on a short stagger.
                    azimuth=rng.uniform(-.681,.681)+pi*(i%2)
                    x+=rng.uniform(1.,1.363)*cos(azimuth)
                    z+=rng.uniform(1.141,1.83)*sin(azimuth)
                if side*x>5.037 or side*x<.713+.107*sin(.197*z+side):
                    continue
                size=rng.uniform(.817,1.077)
                width=rng.uniform(.873,1.047)
                speed_i=speed+rng.uniform(-.037,.037)
                angle_i=angle+rng.uniform(-.014,.014)
                vx=speed_i*sin(angle_i)
                vz=speed_i*cos(angle_i)
                cell=int(z//3.)
                def clear(other):
                    px,pz,pvx,pvz,psize=other
                    dx,dz=(x-px)/1.011,(z-pz)/1.317
                    ax,az=(vx-pvx)/1.011,(vz-pvz)/1.317
                    t=min(half,max(-half,-(dx*ax+dz*az)/(ax*ax+az*az+1.e-9)))
                    return (dx+ax*t)**2+(dz+az*t)**2>(.5*(size+psize))**2
                if not all(clear(other) for dz in (-1,0,1) for other in bins.get(cell+dz,())):
                    continue
                bins.setdefault(cell,[]).append((x,z,vx,vz,size))
                cast(x-half*vx,z-half*vz,size,width,angle_i,speed_i,
                     int(rng.integers(0,5)),rng.random())
                placed+=1


# Lanes are allocated in metres. Members of one travelling group keep
# a common world velocity despite different proportions and stride lengths.
INSET=.576
ORIGIN=5.
SPEED=1.354
@lru_cache(3)
def blocking(wide,leaving):
    rng=np.random.default_rng(591)
    groups={}
    close=[]
    def cast(x,z,size,width,angle,velocity,style,palette,role=0):
        distance=7.1-z
        lod=(3 if role else 2 if distance<10.5 else 1 if distance<33. else 0)
        if wide:lod=0 if distance>31. else 1
        if not lod:style=style%2
        key=lod,style,(role if leaving else 0),role
        poses,actors=groups.setdefault(key,([],[]))
        poses.append(T(x,0,z)@Y(angle)@S(width*size,size,size))
        # On departure one foot starts in the middle of stance, and the
        # other halfway through swing. Both are exactly under the hips.
        start=.2865*tau if leaving else .273
        phase=(start if role>0 else start+pi) if role else rng.uniform(0,tau)
        actors.append((phase,velocity/size,rng.random(),palette))
        if lod>=2:
            close.append((x,z,angle,size,phase,velocity,role))
    if wide:
        aerial_crowd(cast,rng)
        return groups,[]
    for k in (-1,1):
        cast(INSET*k,ORIGIN if leaving or k>0 else ORIGIN-.241,1.,1.,
             pi,SPEED,0 if k>0 else 1,.19 if k>0 else .761,k)
    for k in (-1,1):
        for lane in range(3 if leaving else 5):
            lane_x=.559+1.092*lane
            if leaving and lane==2:lane_x-=.161
            # Every silhouette walks away from us, including the side lanes.
            z=(2.53 if not lane else rng.uniform(6.41,9.13))
            if not leaving and lane==0:lane_x=.817
            if not leaving and lane==1:lane_x=1.813
            if leaving:z=2.81-1.11*lane-.46*k
            speed=rng.uniform(1.11,1.58)
            if leaving:speed=1.382+.041*lane
            if not lane:speed=SPEED
            end=-27. if leaving else -126.
            while z>end:
                count=int(rng.integers(1,5))
                for j in range(count):
                    size=rng.uniform(.814,1.071)
                    # Keep an open sightline behind the hands while the
                    # pair are the only travellers pausing to turn.
                    outward=(.681-.117*k)*np.clip((z+11.)/8.,.0,1.) if leaving else .0
                    x=k*(lane_x+outward+rng.uniform(-.094,.083))
                    angle=pi+rng.uniform(-.039,.039)
                    cast(x,z,size,rng.uniform(.86,1.066),angle,speed+rng.uniform(-.037,.044),
                         int(rng.integers(0,5)),rng.random())
                    z-=rng.uniform(1.59,2.184)
                z-=rng.uniform(.417,3.8 if leaving else 2.67)
    def depth(row):
        x,z,ang,size,phase,speed,role=row
        return z+speed*3.1*cos(ang)-.431*abs(x)
    return groups,sorted(close,key=depth,reverse=True)[:12]

def people(s,wide=False,leaving=False):
    groups,_=blocking(wide,leaving)
    for (lod,style,hand,role),(poses,actors) in groups.items():
        for mesh,material in citizen(lod,style,hand):
            s.add(mesh,poses,material[:8]+(role,style,lod,INSET),extra=actors)

def footfalls(c,leaving=False):
    # The wet pass keeps one contact disc for each planted sole as well
    # as the true sun shadow. No foreground lamps are active on these takes.
    _,close=blocking(False,leaving)
    feet=[]
    for x,z,angle,size,phase,speed,role in close:
        if c.aux[2,1]>.5 and not role: continue
        time=c.aux[5,0] if role else c.aux[2,0]
        beat=phase+time*(4.127+1.009*speed/size)
        if role and leaving:beat=-beat
        feet.extend((x+speed*time*sin(angle),z+speed*time*cos(angle),beat,
                     size if cos(angle)>0 else -size))
    feet+=[0.]*(48-len(feet))
    c.light=[feet[j:j+8] for j in range(0,48,8)]

def first_steps(u):
    """Integral of a smoothstep acceleration from rest."""
    a=.313
    b=.432
    t=min(1.,max(0.,(u-a)/(b-a)))
    clock=4.*((b-a)*t**3*(1.-.5*t)+max(0.,u-b))
    return clock,t*t*(3.-2.*t)
