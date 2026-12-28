"""A traverse across the lip of an eroded basin. All ground is 3D geometry.

Two continuous patches share the light azimuth. The skyline extends far
outside the close sun shadow map, so cast the low Sun along the terrain
before upload. Vertex UVs store solar clearance and local concavity,
not coordinates for a repeated colour tile.
"""
from functools import lru_cache
import cv2
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, spline_filter
from scipy.interpolate import PchipInterpolator
from alps_land import normal_map, grad
from form import I, T, S, Y, Z, X, Shape, ball, mat, normals, surface, v, unit

SUN=(-.916,.282,-.286)
ASH=mat("7c7877",.014,.894,0,.0,1461)
FAR=mat("8d8783",.014,.879,0,.0,1462)
BRECCIA=mat("5e5c5a",.031,.904,0,.0,1463)

def noise(seed,x,z):
    # A different basis for every octave. The extra coordinate displacements
    # scatter the tributaries around islands of resistant material.
    rng=np.random.default_rng(seed)
    cache=rng.standard_normal((683,727),dtype="f")
    # A lookup table with 32 subtexel phases leaves terraces on long
    # slopes. Evaluate the cubic at the full fractional coordinate. A
    # centimetre of height error matters when grazing the terrain.
    coefficients=spline_filter(cache,order=3,output='f',mode='grid-wrap')
    cell=np.maximum(np.gradient(x[0])[None,:],np.gradient(z[:,0])[:,None])
    count=0
    def layer(period,aspect=1.,dx=.0,dz=.0):
        nonlocal count
        count+=1
        angle=seed*.113+count*2.399963
        a,b=np.cos(angle)/period,np.sin(angle)/period
        xx,zz=x+dx,z+dz
        a,b=np.float32(a),np.float32(b)
        coord=[v((a*zz-b*xx)*aspect-count*17.98),v(a*xx+b*zz+count*31.4)]
        signal=map_coordinates(coefficients,coord,order=3,prefilter=False,mode='grid-wrap')
        # Leave frequencies the local triangles cannot represent to the
        # grain shader. The spacing on the near apron is non-uniform.
        return signal*grad(.91,2.1,period/(cell*max(1.,aspect)))
    return layer

def pits(xx,zz,height,num,seed,low,high,focus=(),distortion=.0):
    """Weathered primary and secondary impacts. Age widens the rim and
    infills the basin. Perturb both distance and ejecta in polar space."""
    rng=np.random.default_rng(seed)
    for i in range(-len(focus),num):
        cx,cz,r=focus[i] if i<0 else (rng.uniform(xx[0],xx[-1]),rng.uniform(zz[0],zz[-1]),
                                       min(high,low*(1+rng.pareto(1.86))))
        if r<.0027*(6.-cz):continue
        xa,xb=np.searchsorted(xx,[cx-2*r,cx+2*r])
        za,zb=np.searchsorted(zz,[cz-2*r,cz+2*r])
        if xb-xa<4 or zb-za<4:continue
        x=(xx[None,xa:xb]-cx)/r
        z=(zz[za:zb,None]-cz)/r
        angle=np.arctan2(z,x)
        age=rng.uniform(.09,.76) if i>=0 else .19
        az=rng.uniform(-3.,3.)
        flute=np.sin(5*angle+az)+.49*np.sin(13*angle+az*3)+.26*np.sin(29*angle-az)
        d=np.hypot(x,z)*(1.+.025*flute+.017*np.sin(2*angle+az))
        if not np.isscalar(distortion):
            d+=.017*distortion[za:zb,xa:xb]*grad(.27,.8,d)
        floor=np.clip(1.-d**2,0.,1.)
        width=.124+age*.276
        terrace=np.exp(-((d-1.)/width)**2)
        falloff=np.exp(-np.maximum(.0,d-1.)*4.9)*grad(.87,1.08,d)*grad(2.,1.4,d)
        rays=np.maximum(0.,np.sin(29*angle+az)+.8*np.sin(17*angle-az)+.44*flute)
        height[za:zb,xa:xb]+=r*(1.-age)*((.067+.013*flute)*terrace+
                    (.039+.018*rays)*falloff-(.286-.091*age)*floor**1.37)

def solar_clearance(x,z,h,dmin,dmax,steps,stones=False):
    """Signed slope between the sun and the highest intervening ridge.

    Interpolate this continuous field, then integrate the solar disc
    per fragment. Clipping visibility to binary values on a sparse mesh
    quantizes every shadow boundary to a row of terrain vertices.
    """
    sx,sy,sz=np.array(SUN)/np.hypot(SUN[0],SUN[2])
    ix,iz=np.arange(len(x)),np.arange(len(z))
    span=np.maximum(abs(sx)*np.gradient(x)[None,:],abs(sz)*np.gradient(z)[:,None])
    clearance=np.full_like(h,2.)
    if stones:
        ridge=np.full_like(h,2.)
        inverse=np.zeros_like(h)
    forward=np.empty_like(h)
    for d in np.geomspace(dmin,dmax,steps):
        u,w=np.meshgrid(v(np.interp(x+d*sx,x,ix)),v(np.interp(z+d*sz,z,iz)))
        cv2.remap(h,u,w,cv2.INTER_LINEAR,dst=forward,borderMode=cv2.BORDER_REPLICATE)
        # Inside one cell use the actual tangent normal. The small
        # height bias keeps interpolation error off grazing flats.
        slope=(h-forward+.071*span)/np.float32(d)
        np.minimum(clearance,slope,out=clearance)
        if stones and d>.61:
            # A large rock can break the shadow on the floor. Retain the
            # range to the distant occluder, then test each point on the
            # rock at its own elevation. The local map handles contacts.
            np.copyto(inverse,np.float32(1./d),where=slope<ridge)
            np.minimum(ridge,slope,out=ridge)
    if stones:
        return clearance+np.float32(sy),np.stack((h,ridge+np.float32(sy),inverse),axis=-1)
    return clearance+np.float32(sy),None

def reflected_light(x,z,h,n,clearance,near,far):
    """Approximate first bounce from the opposite sunlit crater wall.

    Integrate the projected *visible* band above the previous horizon
    along each bearing. The increment in sine of elevation represents
    solid angle, so nearby stones do not get counted at every distance.
    """
    sx,_,sz=-np.array(SUN)/np.hypot(SUN[0],SUN[2])
    ix,iz=np.arange(len(x)),np.arange(len(z))
    direct=grad(-.019,.021,clearance)*np.maximum(0.,np.sum(n*v(SUN),axis=-1))
    source=np.stack((h,gaussian_filter(direct,1.63)),axis=-1)
    sample=np.empty_like(source)
    energy=np.zeros_like(h)
    # Stagger the radii of successive bearings. A source may span
    # several bearings while only occupying one or two depth samples.
    for angle,offset in [(-1.15,.88),(-.38,1.09),(.38,.971),(1.15,1.17)]:
        a=v(sx*np.cos(angle)-sz*np.sin(angle))
        b=v(sz*np.cos(angle)+sx*np.sin(angle))
        tangent=n[:,:,0]*a+n[:,:,2]*b
        # Start at the tangent plane of the receiver. Sample the cosine
        # halfway through each newly visible band of the crater wall.
        seen=-tangent/np.hypot(n[:,:,1],tangent)
        for d in np.geomspace(near,far,11)*offset:
            u,w=np.meshgrid(v(np.interp(x+d*a,x,ix)),v(np.interp(z+d*b,z,iz)))
            cv2.remap(source,u,w,cv2.INTER_LINEAR,dst=sample,borderMode=cv2.BORDER_REPLICATE)
            slope=(sample[:,:,0]-h)*np.float32(1./d)
            inv=1./np.sqrt(1.+slope*slope)
            elevation=slope*inv
            mid=.5*(seen+elevation)
            facing=np.maximum(0.,tangent*np.sqrt(1.-mid*mid)+n[:,:,1]*mid)
            energy+=np.maximum(0.,elevation-seen)*facing*sample[:,:,1]
            np.maximum(seen,elevation,out=seen)
    return gaussian_filter(energy,2.45)*np.float32(.765/np.pi)

def bed(x,z,h,dmin,dmax,steps,contact,stones=False):
    clearance,light=solar_clearance(x,z,h,dmin,dmax,steps,stones)
    # Ambient occlusion on stones, terraced scarp edges and talus.
    pocket=.67*(gaussian_filter(h,2.1)-h)+.18*(gaussian_filter(h,6.)-h)
    uv=np.stack((clearance,np.tanh(pocket*contact)),axis=-1)
    n=normal_map(h,z,x)
    mesh=surface(x[None,:],h,z[:,None],n,uv=uv,flip=True)
    # This projected irradiance travels with the ground in the spare
    # ambient channel. It has no camera-dependent component.
    bounce=reflected_light(x,z,h,n,clearance,2.71*dmin,.97*dmax)
    mesh.data[:,8]=bounce.ravel()
    return mesh,light

@lru_cache(1)
def scarp():
    xx=np.linspace(-179.,134.,1741,dtype='f')
    zz=np.linspace(-282.,-26.,739,dtype='f')
    x,z=np.meshgrid(xx,zz)
    detail=noise(117,x,z)
    a=detail(22.,1.47)
    b=detail(14.5,1.19)
    u=x+2.86*a+1.379*b
    w=z+2.16*b-.867*a
    # Offset, partially buried rings. The far wall catches sunlight to the
    # right of the Earth. Another lip below it casts a sharp, diagonal shadow.
    h=-8.23+1.47*a
    for px,pz,rx,rz,rise,width in (
            (35.,-43.,169.,181.,24.4,.15),(-37.,-98.,107.,59.,15.4,.19),
            (7.,-17.,97.,77.,11.3,.19),(-51.,-61.,34.,24.,6.1,.24)):
        r=np.hypot((u-px)/rx,(w-pz)/rz)
        ridge=np.exp(-np.abs((r-1.)/width)**1.39)
        h+=ridge*rise*(.964+.092*a+.066*b+.147*np.sin(.052*u+.023*w))
    for cx,cz,rx,rz,rise in [(-82.,-139.,34.,29.,11.),(8.,-154.,27.,26.,6.),
                             (101.,-164.,47.,23.,16.),(-43.,-107.,28.,14.,7.)]:
        h+=rise*np.exp(-np.hypot((u-cx)/rx,(w-cz)/rz)**1.51)
    # Talus fans are finer and smoother than exposed, fractured headwalls.
    rock=grad(-3.,17.,h)
    relief=np.zeros_like(h)
    for size,amplitude in [(11.,3.18),(5.,1.4),(2.3,.649),(1.2,.302),(.58,.14),(.32,.058)]:
        q=detail(size,1.24,.39*relief+.72*b,-.461*relief+.53*a)
        relief+=amplitude*(.737-abs(q))
    h+=relief*(.37+.817*rock)
    pits(xx,zz,h,3175,239,.73,7.7,[(-24.,-95.,9.),(-76.,-129.,13.),(26.,-78.,8.)],b)
    # Soften unstable walls toward the angle of repose on the Moon.
    h=.76*h-11.*grad(-74.,-26.,z)
    return bed(xx,zz,h,.31,111.,71,1.36)[0]

@lru_cache(1)
def apron():
    # Most rays at this grazing angle reach the shelf 8-24 metres out.
    # Spend the rows there instead of under the camera. One continuous
    # parameterization avoids any level-of-detail transitions in motion.
    xx=v(.79+5.23*np.sinh(np.linspace(-3.12,3.01,1345)))
    rows=[0,127,307,617,788,874]
    distance=[-68.4,-32.,-21.4,-7.7,-1.79,5.58]
    zz=v(PchipInterpolator(rows,distance)(np.arange(875)))
    x,z=np.meshgrid(xx,zz)
    detail=noise(4712,x,z)
    scatter=detail(1.415)
    h=np.zeros_like(x)
    for p,r in [(8.2,.43),(3.4,.149),(1.47,.051),(.529,.021),(.241,.011),
                (.107,.0061),(.052,.0031),(.023,.00142)]:
        h+=r*detail(p,1.18,h*.481+.053*scatter,h*.219)
    pits(xx,zz,h,3768,673,.13,2.74,
         [(-3.,-6.49,1.33),(-6.97,-12.1,2.47),(6.1,-13.,3.7),
          (-14.1,-19.,4.11),(-7.,-51.,28.4),(14.,-41.,14.)],scatter)
    # The wall facing the camera carries secondary, younger impacts.
    # Leave their centres off the high-contrast main crest.
    pits(xx,zz,h,0,981,.07,1.41,
         [(-4.37,-20.3,.713),(-5.71,-19.9,.339),(.517,-18.48,.671),
          (11.7,-21.1,.691),(-8.46,-18.82,.91),(7.79,-18.79,.537)],scatter)
    # Far edge drops beneath the highland shelf. Close ground matches the
    # soles, and has a slight downslope into a much larger central depression.
    h-=grad(-29.,-72.,z)*10.71
    h-=1.18*grad(-.11,-19.,z)
    h*=grad(.44,5.78,np.hypot(x-1.17,z))
    for i in range(379):
        # A family of small satellite impacts around the landing site.
        rng=np.random.default_rng(128+i)
        cx=rng.uniform(-6.,7.)
        cz=rng.uniform(-8.,2.)
        if np.hypot(cx-1.17,cz)<.54: continue
        r=min(.481,rng.uniform(.027,.091)*(1.+rng.pareto(1.86)))
        ia,ib=np.searchsorted(xx,[cx-1.63*r,cx+1.63*r])
        ja,jb=np.searchsorted(zz,[cz-1.63*r,cz+1.63*r])
        d=np.hypot(x[ja:jb,ia:ib]-cx,z[ja:jb,ia:ib]-cz)/r
        h[ja:jb,ia:ib]+=r*(.073*np.exp(-((d-1.)/.231)**2)-.18*np.maximum(0.,1.-d*d)**1.6)
    mesh,light=bed(xx,zz,h,.049,27.,68,25.,stones=True)
    return xx,zz,mesh,light

def fracture(base,p):
    """Keep sharp breaks on fresh fragments, soften the worn facets."""
    ids=base.indices
    tri=p[ids]
    facet=unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
    n=normals(p,ids)[ids]
    n=unit(.53*n+.47*facet[:,None])
    return Shape(tri,np.arange(tri.size//3),n)

def outcrop(s,xx,zz,light):
    tint=np.random.default_rng(7461)
    def plant(shape,instances):
        if not instances:return
        # Barycentric coordinates in exactly the same two triangles
        # as surface(). Contacts stay put on a steeply raked slope.
        pose=v(instances)
        x,z=pose[:,0,3],pose[:,2,3]
        a,b=np.searchsorted(xx,x)-1,np.searchsorted(zz,z)-1
        dx=((x-xx[a])/(xx[a+1]-xx[a]))[:,None]
        dz=((z-zz[b])/(zz[b+1]-zz[b]))[:,None]
        sample=light[b,a]*(1.-np.maximum(dx,dz))+light[b+1,a+1]*np.minimum(dx,dz)
        sample+=light[b,a+1]*np.maximum(.0,dx-dz)+light[b+1,a]*np.maximum(.0,dz-dx)
        pose[:,1,3]+=sample[:,0]
        extra=np.column_stack((sample,tint.uniform(.67,1.37,len(pose))))
        s.add(shape,pose,BRECCIA,extra=extra)

    rng=np.random.default_rng(42771)
    gravel=[]
    for i in range(17):
        base=ball(11+i%6,8+i%6)
        p=base.data[:,:3].copy()
        for fac in unit(rng.normal(size=(8,3))):
            p-=np.maximum(.0,p@fac-rng.uniform(.471,1.))[:,None]*fac
        p*=1.+rng.normal(.0,.046,(len(p),1))
        gravel.append(fracture(base,p))
    # Clustered fragments and long excavated streaks. Place using the exact
    # same height and visibility samples as the grit underneath.
    buckets=[[] for _ in gravel]
    for j in range(161):
        ax,az=rng.uniform(-21.,14.),-rng.uniform(.43,5.71)**2
        scale=min(.542,.061*(1+rng.pareto(1.39)))
        count=87 if j%5==1 else 28
        for i in range(count):
            x=ax+rng.normal()*(scale*4.+.39)
            z=az+rng.normal()*(scale*2.+1.8)
            if np.hypot(x-1.17,z)<.71 or abs(x-.184)>(6.-z)*1.32 or z>1.3: continue
            r=scale if not i else min(.62*scale,rng.uniform(.057,.447)*scale)
            if r<.00087*(4.6-z): continue
            k=rng.integers(len(gravel))
            buckets[k].append(T(x,-.211*r,z)@Y(rng.uniform(.0,6.28))@X(rng.uniform(-.6,.6))@
                              Z(rng.uniform(-.51,.51))@S(r,r*rng.uniform(.46,1.11),r*rng.uniform(.51,1.61)))
    for shape,instances in zip(gravel,buckets):
        plant(shape,instances)

    # A second, much smaller population is sorted by distance along
    # the radial ejecta fans. These are grains with real cast shadows.
    chips=[]
    for i in range(9):
        base=ball(8+i%3,5)
        p=base.data[:,:3].copy()
        for fac in unit(rng.normal(size=(6,3))):
            p-=np.maximum(.0,p@fac-rng.uniform(.371,.86))[:,None]*fac
        chips.append(fracture(base,p))
    scatter=[[] for _ in chips]
    for x0,z0,radius in [(-2.,-8.72,.29),(-4.37,-20.3,.713),(-5.71,-19.9,.339),
                         (.517,-18.48,.671),(-6.97,-12.1,2.47),(6.1,-13.,3.7),
                         (11.7,-21.1,.691),(-8.46,-18.82,.91),(7.79,-18.79,.537)]:
        for j in range(13):
            a=rng.uniform(-3.14,3.14)
            width=rng.uniform(.039,.33)
            for i in range(rng.integers(13,51)):
                d=radius+.071+rng.exponential(.331+.51*radius)
                cross=rng.normal()*(.053+width*d)
                x=x0+d*np.cos(a)-cross*np.sin(a)
                z=z0+d*np.sin(a)+cross*np.cos(a)
                if z>-.57 or z<=zz[0] or abs(x)>(4.-z)*.84: continue
                size=rng.uniform(.009,.051)*min(1.7,(radius+.54)/d)
                if size<.00061*(4.-z):continue
                scale=S(size,size*rng.uniform(.37,.91),size*rng.uniform(.67,1.59))
                scatter[rng.integers(len(chips))].append(
                    T(x,-.137*size,z)@Y(rng.uniform(0.,6.28))@Z(rng.uniform(-.63,.63))@scale)
    for shape,instances in zip(chips,scatter):
        plant(shape,instances)

def terrain(s):
    xx,zz,m,light=apron()
    s.add(m,I,ASH)
    s.add(scarp(),I,FAR)
    outcrop(s,xx,zz,light)

# All service fittings sit in the PLSS or on the moving helmet. Distances
# are in metres in the local pattern of the original flight garment.
def equipment(s):
    import eva_shell as eva
    from math import pi
    from scipy.interpolate import CubicSpline
    from monument.space import bar
    joint=eva.VITON
    body=eva.ALLOY
    pad=eva.NAVY
    brass=mat('cd9753',.824,.39,.0,.61,484)
    braid=mat('d6d3bc',.19,.71,.0,.23,1464)
    shroud=mat('727573',.81,.43,.0,.27,1465)
    tab=mat('be4a20',.31,.53,.0,.217,482)
    black=mat('121a1e',.047,.79,.0,.27,483)
    with s.scope(Y(pi)@T(y=-.059)@S(.787,.743,.839)@T(0.,-.319,-.357)@Y(pi)):
        # Folded cover, locking tabs and the louvred heat exchanger.
        seats=[]
        for sign in (-1,1):
            for level in (.291,-.167,.191,-.287):
                x=.145*sign if level in (.291,-.287) else .154*sign
                z=.028 if abs(level)>.26 else .057
                seats.append(T(x,level,z))
            for y in (.075,.198,-.116):
                s.box((.185*sign,y,.036),(.031,.076,.027),shroud,.117)
                s.box((.181*sign,y,.052),(.021,.051,.011),joint,.121)
                for k in (-1,1):
                    s.link((.181*sign-.014,y+.019*k,.059),
                           (.181*sign+.014,y+.019*k,.059),.004,body,14)
                s.box((.187*sign,y,.059),(.014,.029,.006),brass,.06)
            s.box((sign*.157,-.023,.061),(.013,.161,.006),pad,.07)
            for i in range(24):
                s.box((sign*.157,-.102+i*.0067,.064),(.011,.0021,.002),body,.04)
            # Side relief valve, hose to the harness, two retaining ferrules.
            path=np.array([[sign*x,y,z] for x,y,z in
                       [(.125,-.177,.047),(.125,-.177,.077),(.166,-.194,.089),
                        (.229,-.191,.046),(.252,-.142,-.013),(.263,.019,-.041),
                        (.253,.219,.006),(.239,.282,.003),(.197,.293,-.016)]])
            dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=-1))]
            d=np.linspace(0.,dist[-1],258)
            pts=CubicSpline(dist,path,bc_type='natural')(d)
            s.pipe(pts,.0147+.00111*np.cos(d*881),braid,n=19)
            for i in (0,5,39,112,171,229,247):
                with s.scope(bar(pts[i],pts[i+7])):
                    s.cyl((0,0,0),.018,1.08,black,n=24)
                    s.cyl((0,0,0),.0187,.76,brass if i in (0,247) else shroud,n=24)
                    for k in (-1,1):
                        s.cyl((0,.341*k,0),.019,.091,body,n=24)
        eva.fasten(s,v(seats),.0053)
        # Diffuse warning plaques, inset radiator vanes, awning on the beacon.
        for sign in (-1,1):
            s.box((sign*.197,.09,-.061),(.013,.247,.131),joint,.072)
            for i in range(25):
                s.box((sign*.205,-.019+.009*i,-.063),(.009,.004,.119),shroud,.163,X(-.024))
            s.box((sign*.196,.249,-.063),(.011,.041,.117),tab,.029)
            for i in range(14):
                s.box((sign*.204,.249,-.113+.0079*i),(.002,.026,.0041),black,.04,X(-.16))
            s.box((sign*.136,.358,.031),(.082,.007,.063),shroud,.096)
        s.box((0.,.336,-.006),(.129,.036,.041),joint,.121)
        for k in range(13):
            s.box((-.056+.0093*k,.345,-.006),(.004,.027,.039),body,.218)
        for sign in (-1,1):
            s.box((.114*sign,.239,.059),(.051,.031,.003),braid,.043)
            for h in range(5):
                s.box((.114*sign,.25-.0051*h,.061),(.029+.007*np.cos(h*5.),.0024,.001),pad,.042)
            # Garment clips release outwards against the back of the pack.
            for j in (0,1):
                y=.298-.6*j
                s.box((sign*.102,y,.027),(.046,.052,.021),body,.06)
                s.box((sign*.102,y,.039),(.031,.039,.006),joint,.17)
                s.box((sign*.102,y,.042),(.019,.032,.006),tab,.094)
            s.box((sign*.107,-.113,.059),(.039,.008,.003),shroud,.076)
        # Fine laser engraving around the original brass compass rose.
        for i in range(120):
            with s.scope(T(0,.065,.059)@Z(i*np.pi/60)):
                s.box((.0,.134,.0),(.0013,.006 if i%5 else .012,.002),
                      body if i%5 else brass,.091)

def cap(s):
    from math import pi
    import eva_shell as eva
    # Hem, flexible piping and the curved regulator panel conform to the
    # spherical back of the helmet. Even the fastener axes remain radial.
    for side in (-1,1):
        for a,w in [(.21,.0012),(.241,.00065),(.67,.0017),(.709,.00087)]:
            p,n=eva.sphere_grid(pi+a*side,np.linspace(-.651,.132,87),.1966)
            s.pipe(p,w,eva.MILK,8)
    for h in (-.58,-.614):
        p,n=eva.sphere_grid(pi+np.linspace(-1.421,1.421,179),h,.1964)
        s.pipe(p,.0017,eva.CLOTH,10)
    def plate(az,el,halfX,halfY,r,material):
        a,b=np.meshgrid(pi+az+np.linspace(-halfX,halfX,31),el+np.linspace(-halfY,halfY,18))
        p,n=eva.sphere_grid(a,b,r)
        s.add(surface(*np.moveaxis(p,-1,0),nn=n),I,material)
    plate(.0,-.294,.169,.169,.1972,eva.VITON)
    plate(.0,-.294,.153,.151,.1986,eva.ALLOY)
    plate(.0,-.294,.111,.114,.1997,eva.SLATE)
    plate(.0,-.294,.096,.092,.2005,eva.TITANIUM)
    for j in range(8):
        plate(.0,-.373+.0224*j,.079,.0057,.2016,eva.VITON)
    screws=[]
    for side in (-1,1):
        for a,b,r in [(.133,-.418,.199),(.133,-.174,.199),(.378,.168,.201),
                      (.378,.311,.201),(.514,-.487,.1968)]:
            p,n=eva.sphere_grid(pi+side*a,b,r)
            screws.append(eva.normal_mount(p,n))
        for b in (-.454,-.411):
            plate(.432*side,b,.132,.0071,.197,eva.BLUE)
        plate(.432*side,-.434,.131,.006,.197,eva.PIN)
    eva.fasten(s,v(screws),.00231)
