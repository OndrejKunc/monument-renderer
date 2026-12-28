"""Stonework of Vesper, in metres.

The boulevard uses a twelve-metre bay. Local +Z points into the street.
The depth of the passage and its spring line are the same in both epochs.
"""
from functools import lru_cache
from math import cos, sin, pi, tau

import numpy as np
from monument.geometry import (
    Shape, ball, cube, drum, gridcols, join, lathe, mat, ribbon, solid, surface,
)
from monument.space import I, T, S, X, Y, Z, unit, v

TRAVERTINE=mat('ae9375',.041,.671,0,.61,380)
DRESSED=mat('c9b392',.049,.61,0,.51,380)
ASHLAR=mat('8d8272',.067,.681,0,.63,380)
SLATE=mat('494b4e',.17,.54,0,.46,380)
BASALT=mat('323334',.131,.47,0,.41,380)
VERDIGRIS=mat('574d3a',.77,.41,0,.43,381)
BRONZE=mat('64422a',.813,.317,0,.451,381)
BLACK=mat('272d31',.841,.349,0,.34,381)
BRASS=mat('b17a44',.861,.277,0,.34,382)
BEAD=mat('dcab66',.883,.247,0,.26,382)
GLASS=mat('895a34',.31,.217,0,.11,383)
BLUEGLASS=mat('304350',.43,.174,0,.141,383)
CUT=mat('d5b275',0,.46,.74,.16,354)
EMBERS=mat('ffae53',0,.51,1.37,.04,353)
RUBY=mat('ff4217',0,.47,6.1,.04,353)

def windows(n,stories,power=1.):
    return (*mat('7b919b',.53,.286,0,.413,357,n,stories)[:10],power,.0)

def points(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1)

def shade(mesh,density):
    mesh.data[:,8]*=np.asarray(density,dtype='f').ravel()
    return mesh

def loft(p,ao=1.,caps=True):
    """Sweep a closed, faceted section down an open guide curve.

    Each facet has its own normals at the creases and continuous normals
    the length of the curve. End caps are triangle fans. Pass caps=False
    for sections whose centre lies outside their perimeter.
    """
    count,n=p.shape[:2]
    m=2*n
    ii=np.column_stack([np.arange(n),(np.arange(n)+1)%n]).ravel()
    skin=p[:,ii]
    tangent=np.gradient(skin,axis=0)
    cross=np.repeat(skin[:,1::2]-skin[:,::2],2,axis=1)
    ns=unit(np.cross(cross,tangent)).reshape(-1,3)
    faces=gridcols(m,count).reshape(count-1,m-1,2,3)[:,::2].reshape(-1,3)
    occ=np.broadcast_to(ao,(count,n))[:,ii].ravel()
    pos=skin.reshape(-1,3)
    if caps:
        ends=p[[0,-1]]
        origin=ends.mean(axis=1)
        ring=np.arange(n)
        cap=np.stack([ring,(ring+1)%n,ring*0+n],axis=-1)
        normals=np.broadcast_to(unit(tangent[[0,-1],:1]),(2,n+1,3))
        head=np.concatenate([ends,origin[:,None,:]],axis=1)
        faces=np.vstack([faces,cap+len(pos),cap+len(pos)+n+1])
        pos=np.vstack([pos,head.reshape(-1,3)])
        ns=np.vstack([ns,normals.reshape(-1,3)])
        occ=np.r_[occ,np.full(2*n+2,.84)]
    return Shape(pos,faces,ns,ambient=occ)

def strip(line,section,ao=1.,caps=True):
    """Extrude a relief, with each point giving lateral and depth offsets."""
    xy=np.asarray(line)
    tang=unit(np.gradient(xy[:,:2],axis=0))
    right=points(tang[:,1],-tang[:,0],0)[:,None,:]
    if xy.shape[1]==2:
        xy=points(xy[:,0],xy[:,1],0)
    profile=v(section)
    p=xy[:,None,:]+right*profile[None,:,0:1]+profile[None,:,1:2]*v([0,0,1])
    return loft(p,ao,caps)

def rod(line,width,depth=None,ao=1.):
    a=width*.5
    b=(depth or width)*.5
    return strip(line,[(-a,-b),(a,-b),(a,b),(-a,b)],ao)

def post(levels,corner=.29,occ=.92):
    """Battered, chamfered masonry pier. Points are height, half-width and
    half-depth, with an optional fore/aft displacement of the section."""
    level=v(levels)
    h,r,d=level[:,:3].T
    bias=level[:,3:] if level.shape[1]>3 else 0
    f=1.-corner
    x=v([-f,f,1,1,f,-f,-1,-1])
    z=v([1,1,f,-f,-1,-1,-f,f])
    return loft(points(r[:,None]*x,h[:,None],d[:,None]*z+bias),occ)

def arch(u,r,h,spring=0.,point=.23):
    """A pair of circular segments with vertical tangents at the impost."""
    a=(1.-np.abs(u))*np.arccos(point/(1+point))
    x=np.sign(u)*r*((1.+point)*np.cos(a)-point)
    y=spring+h*np.sin(a)*(1.+point)/np.sqrt(1.+2.*point)
    return points(x,y,0.)

def archway(r,h,spring,profile,n=15,lo=-1.,hi=1.,point=.23,ao=1.):
    u=np.linspace(lo,hi,n)[:,None]
    offsets,depth=v(profile).T
    path=arch(u,r+offsets,h+offsets,spring,point)
    path[:,:,2]=depth
    return loft(path,ao)

class Stonework:
    """Consolidate in material order so a thousand mouldings can share a draw."""
    def __init__(self):
        self.pieces={}

    def add(self,mesh,finish,m=I,ao=1.):
        # Never tint the shared library primitive. place() creates a copy.
        if m is not I or ao!=1.:
            mesh=shade(mesh.place(m),ao)
        self.pieces.setdefault(finish,[]).append(mesh)

    def lintel(self,x,y,z,w,h,d,m,ao=.91):
        self.add(cube(0),m,T(x,y,z)@S(w,h,d),ao)

    def relief(self,xy,z,d,m,ao=.91):
        self.add(solid(xy,d),m,T(z=z),ao)

    def pipe(self,path,r,m,sides=5,ao=.9):
        self.add(ribbon(path,r,sides),m,ao=ao)

    def assembly(self):
        return tuple((join(*parts),finish) for finish,parts in self.pieces.items())

def install(s,kit,rows):
    if not len(rows):return
    batch=v(rows)
    for mesh,finish in kit:
        s.add(mesh,batch,finish)

def voussoirs(kit,r,h,spring,z,width,count,point=.23,projection=.19,hero=True):
    """Individual wedge stones with recessed mortar, bevelled arrises and
    a longer central key. The load-bearing archivolt continues behind them."""
    for i in range(count):
        u=(2.*i+1.)/count-1.
        half=.981/count
        key=i==count//2
        outer=(1.34 if key else 1.)*width
        inner=-.16*width if key else 0.
        bevel=width*(.109 if hero else .071)
        d=z+projection*((1.73 if key else .947)+.049*sin(2.139*i))
        section=[(inner,z-.019),(outer,z-.019),(outer,d-.057),
                 (outer-bevel,d),(inner+bevel,d),(inner,d-.061)]
        surface_tone=[.51,.61,.79,.991,.979,.741]
        finish=DRESSED if key or i%7==3 else TRAVERTINE if i%5 else ASHLAR
        piece=archway(r,h,spring,section,4 if hero else 3,u-half,u+half,point,surface_tone)
        kit.add(piece,finish)
    # Bronze lip let into a shadowed reveal below the stone blocks.
    w=width
    rim=[(-.251*w,z-.121),(.0,z-.121),(.0,z+.061),(-.081*w,z+.131),
         (-.181*w,z+.113),(-.251*w,z+.051)]
    kit.add(archway(r,h,spring,rim,41 if hero else 23,point=point,ao=[.41,.7,.8,.93,.91,.69]),BRONZE)
    trim=[(-.213*w,z+.047),(-.16*w,z+.081),(-.181*w,z+.147),(-.213*w,z+.123)]
    kit.add(archway(r,h,spring,trim,43 if hero else 25,point=point),BRASS)

    if hero:
        # Tie neighbouring voussoirs together. Set the rivets at the
        # ends of each cramp, leaving the keystone for its cartouche.
        for j in range(2,count-1,3):
            u=2.*j/count-1.
            z0=z+projection
            staple=[(.371*w,z0-.061),(.597*w,z0-.061),(.561*w,z0+.033),
                    (.533*w,z0+.063),(.413*w,z0+.063),(.371*w,z0+.029)]
            kit.add(archway(r,h,spring,staple,3,u-.019,u+.019,point,[.5,.57,.79,.96,.96,.73]),
                    VERDIGRIS)
            for sign in (-1,1):
                x,y,_=arch(u+sign*.011,r+.477*w,h+.477*w,spring,point)
                kit.add(drum(6,0),BRASS,T(x,y,z0+.069)@X(pi*.5)@S(.037,.029,.037))

def fluted(kit,x,z,r,bottom,top,rich):
    """The grouped load shafts grow out of the recessed corners of the pier."""
    y=np.array([bottom,bottom+.226,top-.381,top])
    radii=r*v([1.13,1.,.817,1.07])
    a=np.linspace(0,tau,49 if rich else 17)[None,:]
    relief=np.cos(a*12.) if rich else np.cos(a*4.)
    radius=radii[:,None]*(.911+.089*relief)
    mesh=surface(x+np.cos(a)*radius,y[:,None],z-np.sin(a)*radius)
    kit.add(shade(mesh,np.broadcast_to(.761+.21*relief,radius.shape)),BLACK)
    for level,height,f,paint in [(bottom,.13,1.24,BRONZE),(top,.261,1.217,BRONZE),
                                 (top-.173,.059,1.09,BRASS)]:
        kit.add(drum(13,0),paint,T(x,level,z)@S(f*r,height,f*r))
    if rich:
        for i in (-2,0,2):
            angle=i*tau/12
            arc=points(x+radii*np.sin(angle),y,z+radii*np.cos(angle))
            kit.pipe(arc,r*.041,BRASS,4)

def sunburst(kit,m,r,rich):
    """Carved solar cartouche with a dark enamel centre and radially cut fins."""
    count=15 if rich else 9
    for scale,depth,z,finish in [(1.,.19,.0,BASALT),(.831,.174,.091,BRONZE),
                                 (.61,.113,.171,BRASS),(.57,.074,.21,BLACK)]:
        kit.add(drum(24,0),finish,m@S(r)@T(z=z)@X(pi*.5)@S(scale,depth,scale))
    relief=solid([(0.,.917),(-.111,.681),(-.031,.561),(.071,.661)],.086)
    for i in range(count):
        kit.add(relief,BRASS if i%3 else BEAD,m@S(r)@Z(i*tau/count)@T(z=.16))
    kit.add(ball(11,7),BRONZE,m@T(z=.244*r)@S(.311*r,.311*r,.211*r))

@lru_cache(None)
def collet(r):
    # A long wineglass foot, with a second return against the shaft.
    return lathe([(.583,.0),(.719,.0),(.763,.073),(.764,.141),(.717,.176),
                  (.711,.201),(.751,.231),(.75,.271),(.716,.291),
                  (.697,.317),(.617,.571),(.617,.637),(.661,.681),
                  (.661,.737),(.58,.761)],r)

def cathedral(a,rich):
    """The hall's old black columns rise in front of the street pilasters."""
    pose=T(z=1.85)
    a.add(collet(24),BRONZE,pose)
    a.add(collet(24),VERDIGRIS,pose@T(y=8.86)@X(pi))
    for height in (.161,.239,.671,.791,8.17,8.293,8.643,8.997):
        width=.763 if height<.41 or height>8.59 else .651
        a.add(drum(23,0),BRASS,pose@T(y=height)@S(width,.037,width))
    for i in range(-4,5):
        nest=pose@Y(i*pi/9.)
        a.add(post([(.681,.077,.091),(.941,.106,.114),(1.397,.081,.071),
                    (7.481,.071,.061),(8.163,.19,.169),(8.79,.154,.191)]),
              SLATE if i%2 else BRONZE,nest@T(z=.564))
        if rich:
            edge=[(.0,.817,.691),(.0,1.39,.637),(.0,7.489,.621),(.0,8.621,.771)]
            a.add(rod(edge,.029,.031),BRASS,nest)
        if i%2==0:
            petal=solid([(-.063,1.461),(-.041,2.073),(.0,2.817),
                         (.047,2.097),(.071,1.413),(.0,.981)],.071)
            a.add(petal,BRONZE,nest@T(z=.663))
            a.add(petal,BRASS,nest@T(y=8.79,z=.673)@X(pi))
    sunburst(a,pose@T(y=8.347,z=.731),.361,False)

@lru_cache(None)
def piers(detail,interior):
    a=Stonework()
    rich=detail==2
    # The principal mass extends behind the street edge by a complete arcade.
    a.add(post([(0.,1.61,2.973),(5.47,1.61,2.973),(5.73,1.93,2.973)]),
          ASHLAR,T(z=-2.107),.717)
    a.add(post([(0.,1.801,1.99),(.361,1.801,1.99),(.493,1.67,1.84),
                (1.277,1.61,1.794),(1.39,1.531,1.73)]),SLATE,T(z=-.091))
    a.add(post([(1.31,1.581,1.831),(1.419,1.676,1.89),(1.547,1.673,1.89),
                (1.641,1.436,1.67)]),BRONZE,T(z=-.091))
    a.add(post([(1.513,1.321,1.316),(4.771,1.137,1.219),(5.571,1.27,1.311)]),
          TRAVERTINE,T(z=.116))
    a.add(post([(5.17,1.24,1.37),(5.48,1.67,1.59),(5.739,1.721,1.62)]),
          ASHLAR,T(z=.017))
    a.add(post([(5.571,1.649,1.641),(5.687,1.703,1.719)]),BRASS)
    # Projecting stone tongue in front of the spring, with an undercut fillet.
    a.add(post([(5.671,1.427,1.44,.0),(6.341,.883,1.21,.247),
                (8.731,.491,.56,.63),(11.931,.211,.413,.63)]),TRAVERTINE)
    a.add(post([(1.561,.647,.257),(4.91,.591,.301),(5.61,.801,.271)]),
          BLACK,T(z=1.34))
    if detail:
        for k in (-1,1):
            fluted(a,k*.961,1.19,.369,1.583,5.291,rich)
            fluted(a,k*1.551,.261,.227,.43,5.513,False)
            a.add(rod([(k*.413,1.614,1.617),(k*.37,4.87,1.66),(k*.67,5.381,1.679)],.061),
                  BRASS)
            a.add(rod([(k*.931,5.673,1.58),(k*.647,6.411,1.526),
                       (k*.29,8.711,1.171),(k*.071,11.917,1.06)],.093),VERDIGRIS)
            # Deep return pilasters separating the passage wall from the jamb.
            for j in range(3 if rich else 1):
                depth=-1.034-1.42*j
                a.add(post([(.417,.226,.416),(4.877,.187,.391),(5.613,.371,.481)]),
                      SLATE,T(k*1.57,0,depth))
                a.lintel(k*1.772,2.717,depth,.081,4.24,.117,BRASS)
            a.lintel(k*1.637,5.397,-2.14,.361,.271,5.391,BASALT)
            a.lintel(k*1.824,5.316,-2.14,.046,.09,5.391,BRASS)
        sunburst(a,T(y=5.413,z=1.789),.43,rich)
        if rich:
            for k in (-1,1):
                for i in range(3):
                    a.add(rod([(k*(.077+.074*i),1.661,1.633),
                               (k*(.291+.044*i),3.161,1.646),
                               (k*(.021+.076*i),4.841,1.673)],.031,.057),
                          BRONZE if i!=1 else BRASS)
            # Three nested lancets pierced through the dark inset.
            for depth,width,length,paint in [(.0,.197,.91,BRONZE),(.041,.107,.743,BRASS),
                                               (.073,.063,.361,CUT)]:
                a.relief([(0.,3.12+length),(-width,3.051),(0.,3.11-length),(.81*width,3.26)],
                         1.671+depth,.049,paint)
    if rich:
        # Fine rectangular rebates on the returns, with carved lancets
        # and a darkened back plate to break the rake of the light.
        for k in (-1,1):
            for depth in (-1.731,-3.15,-4.571):
                panel=T(k*1.619,0.,depth)@Y(k*pi*.5)
                a.add(cube(0),BASALT,panel@T(y=2.831)@S(.641,3.719,.041),.461)
                tongue=solid([(.0,1.061),(-.291,2.417),(-.289,3.68),
                              (.0,4.57),(.283,3.697),(.291,2.39)],.079)
                a.add(tongue,VERDIGRIS,panel@T(z=.041),.781)
                for side in (-1,1):
                    a.add(rod([(.0,1.247),(side*.21,2.437),(side*.209,3.677),
                               (.0,4.319)],.029,.026),BEAD,panel@T(z=.089))
                a.add(rod([(.0,1.419),(.0,4.117)],.034,.061),BRASS,panel@T(z=.099))
                emboss=solid([(.0,1.917),(-.103,2.91),(.0,3.723),(.101,2.89)],.041)
                a.add(emboss,BRONZE,panel@T(z=.137))
                a.add(ball(7,4),BEAD,panel@T(y=2.91,z=.17)@S(.057,.107,.041))
            for y,width,paint in [(.481,.217,SLATE),(.711,.19,BRONZE),
                                   (.817,.077,BRASS),(4.847,.11,BRONZE)]:
                a.lintel(k*1.673,y,-2.14,.361,width,5.391,paint)
    if interior:
        cathedral(a,rich)
        a.add(post([(5.67,1.111,1.071),(21.,.871,1.131),(26.53,1.11,1.24)]),
              SLATE,T(z=-.071))
    return a.assembly()

def fanlight(a,detail):
    """Four bronze-framed lancets grow into the fanlight under each vault."""
    # The street sees this return mostly edge-on. The lower recesses are
    # divided by tall fins, with the brightest panes deep in the embrasure.
    a.lintel(.0,5.817,-5.397,12.01,11.629,.71,BASALT,.43)
    a.lintel(.0,3.83,-5.031,8.371,6.917,.17,GLASS,.671)
    a.lintel(.0,1.116,-4.961,9.21,1.479,.471,SLATE,.579)
    for i in (-3,-1,1,3):
        x=i*1.039
        top=5.571-.217*abs(i)
        a.lintel(x,1.917+top*.5,-4.918,1.851,top,.131,BLUEGLASS if abs(i)>1 else GLASS,.74)
        a.lintel(x-.977,4.137,-4.859,.204,7.471,.44,BRONZE,.67)
        if detail:
            a.lintel(x-.957,4.261,-4.607,.063,7.79,.11,BRASS)
            a.lintel(x,3.911,-4.751,.071,4.031,.163,VERDIGRIS)
            line=arch(np.linspace(-1,1,17),.913,1.091,5.173-.169*abs(i))
            a.add(rod(line,.123,.144),BRONZE,T(x,0,-4.711))
    a.lintel(.0,6.61,-4.836,8.79,.317,.471,BLACK)
    a.lintel(.0,6.703,-4.61,8.79,.057,.074,BRASS)
    if detail:
        for i in range(-4,5):
            h=np.sqrt(1.-(i/5.1)**2)
            line=points(np.array([.0,.121,.77])*i,v([6.761,7.431,6.74+3.379*h]),-4.68)
            a.add(rod(line,.077),BRASS)
        sunburst(a,T(0.,6.811,-4.61),.761,False)

@lru_cache(None)
def arcade(detail):
    a=Stonework()
    rich=detail==2
    r,h,spring=4.231,5.091,5.711
    # A full-depth pointed barrel vault. The flat upper wall meets its
    # extrados without masking the arch or cutting the springing short.
    u=np.linspace(-1.,1.,45 if rich else 23)
    curve=arch(u,r,h,spring)
    ceiling=np.column_stack([curve[:,0]*(6./r),np.full(len(u),12.031)])
    soffit=curve[:,:2]
    a.relief(np.vstack([soffit,ceiling[::-1]]),-2.147,5.69,ASHLAR,.689)
    # Reveal two recessed ribs in the tunnel. A subtle gradient from
    # the street to the deep window keeps the layers legible at night.
    rib=[(-.141,-.169),(.017,-.169),(.017,.169),(-.109,.169),(-.141,.121)]
    for depth in (-1.731,-4.443):
        a.add(archway(r,h,spring,rib,23,ao=[.51,.49,.59,.79,.617]),BRONZE,T(z=depth))
    a.add(archway(r,h,spring,[(-.031,.481),(1.171,.481),(1.171,.813),(-.031,.813)],
                  39 if rich else 23,ao=[.461,.61,.53,.6]),BASALT)
    if detail:
        voussoirs(a,r+.141,h+.141,spring,.799,.841,23 if rich else 15,hero=rich)
        wrap=[(.91,.651),(1.171,.651),(1.171,.817),(1.081,.961),(.911,.897)]
        a.add(archway(r,h,spring,wrap,39,ao=[.61,.71,.83,.917,.71]),VERDIGRIS)
        a.add(archway(r,h,spring,[(.966,.881),(1.019,.897),(1.03,.96),(.991,.961)],39),BRASS)
        # Recessed transverse coffers set into the underside of the vault.
        for j in range(16 if rich else 8):
            lo=-1.+(2.*j+1)/(16 if rich else 8)
            a.add(archway(r,h,spring,[(-.106,-4.53),(.043,-4.53),(.043,.61),(-.106,.61)],
                          2,lo-.006,lo+.006),SLATE)
        if rich:
            # Bronze straps wrap over the vault ribs beneath the voussoirs.
            strap=[(-.213,-.11),(-.041,-.11),(-.043,.11),(-.189,.11),(-.213,.097)]
            a.add(archway(r,h,spring,strap,45,ao=[.91,.37,.53,.73,.91]),
                  BRONZE,T(z=.371))
            edge=[(-.236,-.014),(-.19,-.014),(-.19,.014),(-.236,.014)]
            a.add(archway(r,h,spring,edge,43),BRASS,T(z=.441))
            for j in range(16):
                u=(2.*j+1.)/16.-1.
                saddles=[(-.217,.161),(-.091,.161),(-.071,.547),(-.223,.547),(-.26,.43)]
                a.add(archway(r,h,spring,saddles,2,u-.009,u+.009,ao=[.77,.57,.61,.89,.97]),
                      VERDIGRIS)
                x,y,_=arch(u,r-.194,h-.194,spring)
                a.add(drum(6,0),BRASS,T(x,y,.556)@X(pi*.5)@S(.043,.061,.043))
            for depth in (-.79,-2.61,-3.76):
                a.add(archway(r,h,spring,[(-.051,-.041),(.0,-.041),(.0,.041),(-.051,.041)],
                              35,ao=.73),VERDIGRIS,T(z=depth))
        sunburst(a,T(0,11.33,1.073),.483,rich)
        for k in (-1,1):
            # Spandrel ribs rising to the lower terrace.
            rib=[(k*5.713,6.347,.991),(k*5.647,8.489,.919),
                 (k*5.131,10.741,.931),(k*4.883,11.937,.944)]
            a.add(rod(rib,.314,.371),TRAVERTINE)
            a.add(rod(rib,.093,.147),BRONZE,T(z=.169))
            a.relief([(k*5.61,8.11),(k*5.371,11.84),(k*3.297,11.83),
                      (k*4.761,10.)],.763,.331,SLATE,.597)
            second=[(k*5.67,7.413,.947),(k*5.123,9.483,.939),
                    (k*4.571,10.679,.969),(k*3.461,11.891,.957)]
            a.add(rod(second,.173,.231),ASHLAR)
            a.add(rod(second,.059,.139),BRASS,T(z=.093))
            if rich:
                for i in range(4):
                    # Tapering flutes terminate under the dentilled cornice.
                    x=k*(3.747+.237*i)
                    y=11.381-.29*i
                    a.add(post([(y,.014,.091),(11.631,.091,.153),(11.847,.097,.171)]),
                          VERDIGRIS,T(x,0,.979))
                a.add(rod([(k*5.611,7.631),(k*5.491,10.89),(k*5.21,11.811)],
                          .081,.171),DRESSED,T(z=1.041))
    else:
        a.add(archway(r,h,spring,[(.0,.74),(.89,.74),(.811,.939),(.09,.939)],23),TRAVERTINE)
    fanlight(a,rich)
    # A stepped landing. The street lamps stand 1.16 m clear of the lowest step.
    for y,z,width,depth,paint in [(.109,-1.571,.217,7.57,SLATE),
                                  (.309,-1.801,.191,7.23,ASHLAR),
                                  (.491,-1.991,.177,6.819,TRAVERTINE)]:
        a.lintel(0.,y,z,12.,width,depth,paint)
    a.lintel(0.,.151,2.214,12.,.051,.041,BRASS)
    a.lintel(0.,.429,1.421,12.,.031,.071,VERDIGRIS)
    if rich:
        for j in (-1,0,1):
            a.lintel(j*3.417,.181,2.251,1.111,.036,.047,CUT)
        a.lintel(.0,.539,1.421,11.913,.049,.091,BRASS)
    return a.assembly()

def balcony(a,rich):
    """Bow balcony with a pierced bronze balustrade and two returning brackets."""
    t=np.linspace(-1.,1.,17 if rich else 9)
    arc=1.177*(1.-t*t)
    line=points(t*4.361,12.61+.0*t,.747+arc)
    # Each section sits in the YZ plane. Its cut ends return into the wall.
    front=points(t*4.361,12.61,.747+arc)
    slab=np.stack([front+v([.0,.17,.0]),front+v([.0,-.211,.0]),front+v([.0,-.37,-.29]),
                   points(t*4.361,12.23,-.161),points(t*4.361,12.78,-.161)],axis=1)
    a.add(loft(slab,[.931,.79,.71,.511,.591]),SLATE)
    a.add(rod(line,.091,.073),BRASS,T(z=.031))
    for y,w,finish in [(.18,.161,VERDIGRIS),(.961,.117,BRASS),(1.063,.037,BEAD)]:
        a.add(rod(line,w,.119),finish,T(y=y))
    count=20 if rich else 10
    for j in range(count):
        q=-1.+2*j/count
        x=q*4.361
        z=.747+1.177*(1.-q*q)
        a.lintel(x,13.181,z,.061,.791,.093,BLACK)
        if rich:
            a.add(rod([(x,13.31,z),(x+.218,12.891,z-.071),
                       (x+.436,13.31,z-.061)],.036,.057),BRONZE)
    for k in (-1,1):
        # A corbel widens up to the slab. The foot is buried in the spandrel.
        a.add(post([(10.181,.097,.241,.707),(11.241,.191,.317,.751),
                    (11.97,.341,.401,.851),(12.391,.387,.537,.929)]),
              TRAVERTINE,T(k*3.019))
        a.add(rod([(.0,10.411,.939),(.0,11.139,1.071),
                   (.0,11.917,1.271),(.0,12.411,1.517)],.081,.061),BRONZE,T(k*3.019))
        a.add(post([(11.981,.327,.497),(12.121,.341,.491)]),
              VERDIGRIS,T(k*3.019,0,.941))

def cornice(a,rich):
    """Undercut dentils carry a frieze of paired, folded bronze leaves.
    The carved face and its shadow below the arris read at street level."""
    x=v([[-6.],[6.]])
    section=v([[11.681,.571],[11.717,.937],[11.761,1.139],[11.809,1.171],
               [11.871,1.113],[11.917,1.151],[11.973,1.169],[12.169,1.176],
               [12.217,1.293],[12.291,1.331],[12.341,1.29],[12.337,.583]])
    a.add(loft(points(x,section[:,0],section[:,1]),
               [.47,.43,.717,.811,.53,.71,.83,.63,.717,.961,.79,.47],False),BRONZE)
    a.lintel(.0,11.821,1.143,12.,.027,.149,BRASS)
    a.lintel(.0,12.074,1.197,12.,.139,.173,BASALT,.53)
    a.lintel(.0,12.167,1.291,12.,.071,.11,BEAD)
    for j in range(11):
        # Each stone is proudest at the top. Slight differences in recess
        # and pigment keep this course separate from the metalwork.
        x=(j-5)*12./11
        face=1.326+.011*sin(3.21*j)
        a.add(post([(12.197,.517,.221),(12.247,.539,.261),(12.361,.539,.261)]),
              TRAVERTINE if j%3 else DRESSED,T(x,0.,face-.247))
    if not rich:return
    tooth=post([(11.611,.059,.121,.931),(11.701,.081,.217,1.017),
                (11.79,.129,.277,1.037),(11.967,.137,.279,1.043)])
    for j in range(21):
        x=(j-10)*.571
        a.add(tooth,ASHLAR if j%2 else DRESSED,T(x))
        a.add(drum(6,0),VERDIGRIS,T(x,11.831,1.331)@X(pi*.5)@S(.077,.071,.077))
        a.add(drum(7,0),BEAD,T(x,11.831,1.371)@X(pi*.5)@S(.037,.027,.037))
        for sign in (-1,1):
            wing=[(x,11.953),(x+.276*sign,12.089),(x+.267*sign,12.143),
                  (x+.14*sign,12.117),(x+.049*sign,12.049)]
            a.relief(wing,1.297,.113,BRONZE,.831)
            a.add(rod([(x,11.953,1.357),(x+.276*sign,12.111,1.357)],.021,.031),BRASS)
    a.lintel(.0,11.641,.977,12.,.039,.137,BRONZE)
    a.lintel(.0,12.441,1.311,12.,.031,.137,BRASS)

@lru_cache(None)
def gallery(detail,inside,terrace,station=0):
    a=Stonework()
    rich=detail==2
    # Bands beneath a recessed, deeply raked crown. The castings reflect a
    # thin line of skylight even when all inhabited rooms have gone dark.
    a.lintel(0,12.137,-2.711,12.,.751,7.27,SLATE)
    a.lintel(0,11.846,1.011,12.,.117,.326,BRONZE)
    a.lintel(0,12.261,1.061,12.,.213,.461,TRAVERTINE)
    a.lintel(0,12.37,1.296,12.,.043,.061,BRASS)
    a.lintel(0,12.497,-2.413,12.,.113,7.41,BASALT)
    if detail:cornice(a,rich)
    if inside:
        a.lintel(.0,19.571,-2.,12.021,14.321,2.14,SLATE)
        a.lintel(.0,19.,-.917,10.17,11.781,.24,BLUEGLASS)
        a.add(archway(4.31,7.17,16.7,[(0.,-.1),(.41,-.1),(.37,.191),(.11,.191)],27),BRONZE)
        for i in range(-3,4):
            a.lintel(i*1.371,19.1,-.461,.191,12.71,.86,VERDIGRIS)
        # Recessed soffit leading to the long opening along the crown.
        for j in range(4):
            a.lintel(.0,25.79,1.331+j*2.07,12.,.491,.391,VERDIGRIS)
        for j in (-2,-1,0,1,2):
            x=2.363*j
            a.lintel(x,25.819,4.511,.233,.267,6.661,BASALT)
            a.lintel(x,25.637,4.511,.061,.079,6.71,BRASS)
        return a.assembly()
    if station:
        # The crossing enters an actual tunnel through both galleries.
        # Its arch is cut out of the same wall that supports the roof.
        x=station*4.211
        a.lintel(0.,16.123,-4.613,12.,7.63,7.919,BASALT,.671)
        a.lintel(-station*1.73,21.417,-4.613,8.54,16.09,7.919,BASALT,.671)
        a.lintel(-station*1.73,20.7,-.617,8.54,16.09,.21,windows(7,5,.671),.63)
        a.lintel(x,15.913,-.617,3.31,6.237,.21,windows(3,2,.61),.63)
        top=arch(np.linspace(-1.,1.,15),1.661,1.591,22.991)
        backing=[*(top[:,:2]+v([x,.0])),(x+1.79,22.991),
                 (x+1.79,28.73),(x-1.79,28.73),(x-1.79,22.991)]
        a.relief(backing,-4.117,8.91,SLATE,.53)
        profile=[(.0,-.741),(.367,-.741),(.367,.711),(.271,.87),(.0,.781)]
        a.add(archway(1.661,1.591,22.991,profile,21),TRAVERTINE,T(x))
        for sign in (-1,1):
            jamb=x+1.779*sign
            a.lintel(jamb,21.411,-4.039,.271,3.21,9.61,BRONZE)
            a.lintel(jamb,21.411,.761,.107,3.21,.237,BRASS)
            a.lintel(jamb,22.911,.897,.127,.267,.217,EMBERS)
        a.lintel(x,19.774,-4.11,4.173,.57,9.77,SLATE)
        for offset in (-4.571,-2.631,-.671):
            profile=[(-.059,-.111),(.071,-.111),(.071,.113),(-.059,.113)]
            a.add(archway(1.661,1.591,22.991,profile,15),BRONZE,T(x,.0,offset))
        a.add(post([(24.237,1.37,.611),(27.917,1.731,.791)]),ASHLAR,T(x,0.,-.081))
    else:
        a.lintel(.0,20.661,-4.613,12.,16.71,7.919,BASALT,.671)
        a.lintel(.0,20.7,-.617,11.317,16.09,.21,windows(9,5,.671),.63)
    # Long paired lancets echo the main arcade, without an office-floor grid.
    for k in (-1,1):
        x=k*2.516
        if station==k:
            a.add(post([(12.53,.723,.981),(19.733,.611,.719)]),
                  ASHLAR,T(k*5.167,0,-.017))
            continue
        a.add(post([(12.53,.723,.981),(16.079,.579,.791),(24.417,.437,.513),
                    (28.041,.636,.771)]),ASHLAR,T(k*5.167,0,-.017))
        a.add(archway(1.944,3.116,23.74,[(.0,-.461),(.527,-.461),(.527,.431),
                                          (.339,.571),(.027,.414)],15),TRAVERTINE,T(x))
        a.lintel(k*4.611,18.271,.03,.231,11.411,1.117,SLATE)
        if detail:
            a.lintel(k*4.61,18.27,.63,.079,11.417,.081,BRASS)
            for dx in (-.61,.61):
                a.lintel(x+dx,19.107,-.217,.137,13.119,.61,VERDIGRIS)
            a.add(archway(1.91,3.031,23.71,[(-.09,-.317),(.11,-.317),(.11,.471),(.0,.39)],17),
                  BRONZE,T(x))
            a.lintel(x,17.114,.0,3.83,.493,1.079,VERDIGRIS)
            a.lintel(x,17.451,.113,3.917,.123,1.019,BRASS)
            a.lintel(x,22.641,-.017,3.97,.183,.66,SLATE)
            if rich:
                for dx in (-1.71,-.531,.531,1.71):
                    a.add(post([(16.341,.091,.213,.0),(16.711,.117,.297,.031),
                                (16.961,.191,.357,.139)]),ASHLAR,T(x+dx))
                for dx in (-1.251,.0,1.251):
                    a.add(post([(16.931,.611,.247),(17.007,.619,.319),
                                (17.241,.619,.319),(17.321,.611,.261)]),
                          TRAVERTINE,T(x+dx,0.,.291))
                    a.add(drum(7,0),BRONZE,T(x+dx,17.119,.621)@X(pi*.5)@S(.093,.071,.093))
                    a.add(drum(7,0),BRASS,T(x+dx,17.119,.663)@X(pi*.5)@S(.041,.061,.041))
                a.lintel(x,17.551,.0,3.671,.053,1.079,VERDIGRIS)
            # Narrow buttresses alternate with broader sunlit balconies.
            a.add(post([(12.413,.31,.581),(19.21,.231,.341),(28.041,.17,.177)]),
                  BRONZE,T(k*5.141,0,.613))
    a.add(post([(12.571,.611,1.117),(22.39,.369,.813),(27.791,.496,.741)]),
          ASHLAR,T(z=.041))
    a.lintel(0.,20.117,1.034,.137,15.419,.137,BRONZE)
    a.lintel(.0,27.977,-4.11,12.,1.673,9.17,SLATE)
    a.lintel(.0,28.814,-3.997,12.,.46,9.78,TRAVERTINE)
    a.lintel(.0,29.073,-3.817,12.,.126,9.67,BRASS)
    a.lintel(.0,29.411,-4.11,12.,.617,9.411,SLATE)
    if terrace:
        balcony(a,rich)
    # Steep, ridged service roofs are visible from the descending camera.
    a.add(post([(29.67,5.361,3.79),(31.29,5.134,3.51),(31.691,4.74,3.241),
                (32.371,4.29,2.261)],.257),VERDIGRIS,T(z=-4.14))
    a.add(post([(32.31,4.29,2.317),(32.381,4.33,2.333),(32.467,4.219,2.279)]),
          BRASS,T(z=-4.14))
    a.lintel(.0,30.591,-.411,7.241,.873,.471,windows(11,1,.91))
    if detail:
        for j in range(-3,4):
            a.add(rod([(0.,29.39,-.391),(0.,31.21,-.661),(0.,32.519,-1.873),
                       (0.,32.56,-6.431),(0.,31.211,-7.631)],.11,.139),
                  BRONZE,T(j*1.071))
        for k in (-1,1):
            a.add(post([(28.09,.47,.477),(30.29,.37,.391),(32.761,.11,.123)]),
                  DRESSED,T(k*5.396,0,.17))
    if terrace:
        # A long-pitched lantern, with narrow louvred glazing.
        a.add(post([(32.31,3.71,1.873),(33.411,3.61,1.661),
                    (34.941,2.79,.411),(35.19,2.41,.117)]),BRONZE,T(z=-4.13))
        a.lintel(0.,33.04,-2.419,5.731,.617,.237,windows(9,1,1.11))
        a.lintel(0.,35.16,-4.13,5.011,.171,.29,BRASS)
    return a.assembly()

def boulevard(s,far,interior,origin,pitch):
    for level in range(3):
        rows=[(k,i) for i in range(-1,far) for k in (-1,1)
              if level==(2 if i<3 else 1 if i<8 else 0)]
        def fix(k,i):
            return T(k*9.641,0,origin-i*pitch)@Y(-k*pi*.5)
        bases=[fix(k,i) for k,i in rows]
        bays=[fix(k,i+.5) for k,i in rows]
        install(s,piers(level,interior),bases)
        install(s,arcade(level),bays)
        for terrace in (False,True):
            selected=[fix(k,i+.5) for k,i in rows
                      if ((i+k)%3==0)==terrace and (interior or i!=5)]
            install(s,gallery(level,interior,terrace),selected)
        if not interior:
            for k,i in rows:
                if i==5:
                    install(s,gallery(level,False,(i+k)%3==0,k),[fix(k,i+.5)])
    for k in (-1,1):
        for x,w,paint in ((6.911,.071,BRONZE),(7.161,.026,CUT),(3.949,.017,BRASS),(4.083,.017,BRASS)):
            s.add(cube(0),T(k*x,.006,19.-far*6.)@S(w,.013,far*12.+11.),paint)

@lru_cache(None)
def viaduct(close):
    """Sun-facing masonry overcrossing. Carry a narrow rail deck above
    a single basket arch, tied back by repeated barrel ribs underneath."""
    a=Stonework()
    r,h,base=9.261,5.241,-7.171
    q=arch(np.linspace(-1.,1.,45),r,h,base,.03)
    a.relief([*q[:,:2],(11.917,base),(11.917,-.817),(-11.917,-.817),(-11.917,base)],
             0.,5.717,SLATE,.79)
    for k in (-1,1):
        a.add(post([(base-3.,1.16,3.669),(base-.67,1.31,3.673),(base,1.49,3.617)]),
              TRAVERTINE,T(k*10.611))
        a.add(post([(base-6.341,.091,3.14),(base-3.,1.174,3.64)]),
              SLATE,T(k*10.611))
    # Set the keystones on the front and back faces. A continuous dressed
    # stone course carries the iron parapet and the opposing tracks.
    b=Stonework()
    voussoirs(b,r+.071,h+.071,base,2.911,.931,27 if close else 17,.03,.19,close)
    b.lintel(0.,-.681,2.881,23.71,.431,.797,ASHLAR)
    b.lintel(0.,-.694,3.331,23.71,.117,.141,BRONZE)
    b.lintel(0.,-.36,3.181,23.71,.241,.91,TRAVERTINE)
    b.lintel(0.,-.176,3.491,23.71,.081,.217,BRASS)
    b.lintel(0.,.577,3.271,23.71,1.211,.136,BLACK,.5)
    b.lintel(0.,.689,3.367,23.71,.693,.071,GLASS,.661)
    b.lintel(0.,1.271,3.337,23.71,.156,.311,BRASS)
    b.lintel(0.,1.391,3.337,23.71,.137,.411,VERDIGRIS)
    for j in range(-10,11):
        x=j*1.107
        b.lintel(x,.619,3.411,.169,1.279,.226,BRONZE)
        if close:
            b.relief([(x-.411,.689),(x,1.159),(x+.411,.689),(x,.219)],3.49,.119,BRONZE)
            b.relief([(x-.211,.689),(x,.941),(x+.211,.689),(x,.417)],3.551,.047,BLACK)
            b.lintel(x,.67,3.587,.071,.619,.073,BRASS)
            b.lintel(x,-.713,3.351,.296,.539,.387,VERDIGRIS)
    for k in (-1,1):
        # The edge supports extend the deck back into the gallery.
        b.add(post([(base-.131,.61,.471),(-3.17,.497,.451),
                    (-.49,.74,.671),(1.431,.361,.313),(2.117,.181,.17)]),
              TRAVERTINE,T(9.091*k,0,3.21))
        b.add(rod([(k*8.81,base-.049,3.731),(k*7.37,-3.14,3.441),
                   (k*5.61,-.441,3.479)],.217,.214),BRONZE)
        b.lintel(9.13*k,-3.181,3.79,.141,5.91,.121,BRONZE)
        b.lintel(11.047*k,.0,1.381,2.731,.217,5.41,BASALT)
    sunburst(b,T(y=-.716,z=3.56),.714,close)
    for mesh,finish in b.assembly():
        a.add(mesh,finish)
        a.add(mesh,finish,Y(pi))
    a.lintel(.0,-.331,.0,24.,.851,6.331,BASALT)
    for k in (-1,1):
        a.lintel(.0,-.231,1.037*k,24.,.71,.39,BRONZE)
    for j in range(-2,3):
        profile=[(-.21,-.19),(.061,-.19),(.061,.19),(-.21,.19)]
        a.add(archway(r,h,base,profile,31,point=.03,ao=.641),VERDIGRIS,T(z=j*1.194))
    return a.assembly()

@lru_cache(None)
def threshold():
    """Freestanding double gate. Keep the 6.56 m opening in the floor plan."""
    a=Stonework()
    spring=2.14
    r=3.281
    # A continuous intrados between the two fan-shaped caps.
    a.add(archway(r,r,spring,[(.0,-.549),(.594,-.549),(.594,.549),(.0,.549)],
                  99,point=.0,ao=[.54,.7,.7,.577]),BLACK)
    for j in (-2,-1,0,1,2):
        a.add(archway(r,r,spring,[(-.036,-.02),(.037,-.02),(.037,.02),(-.036,.02)],
                      77,point=.0),BRASS,T(z=j*.237))
    facing=Stonework()
    for radius,width,depth,paint in [(.031,.091,.581,BRASS),(.102,.039,.614,CUT),
          (.21,.227,.573,BRONZE),(.371,.191,.587,BLACK),(.493,.039,.661,BRASS),
          (.551,.051,.591,VERDIGRIS),(.609,.047,.571,BRASS),(.657,.013,.567,BEAD)]:
        path=arch(np.linspace(-1.,1.,81),r+radius,r+radius,spring,.0)
        facing.add(rod(path,width,.137),paint,T(z=depth))
    for j in range(41):
        u=(j-20)/20.
        z=.621+.023*cos(2.16*j)
        mould=[(.147,.511),(.443,.511),(.443,z+.017),(.391,z+.071),(.174,z+.061)]
        facing.add(archway(r,r,spring,mould,4,u-.022,u+.022,.0,[.61,.71,.83,.97,.881]),
                   BRONZE if j%5 else BRASS)
        pose=T(0,spring,.0)@Z(j*pi/40.)
        fin=solid([(-.167,0.),(.027,-.043),(.211,0.),(-.031,.071)],.051)
        facing.add(fin,BEAD if j%2 else VERDIGRIS,pose@T(r+.307,.0,z+.079))
        if j%4==0:
            facing.add(ball(11,5),EMBERS,pose@T(r+.327,.0,z+.099)@S(.023))
    for mesh,paint in facing.assembly():
        a.add(mesh,paint)
        a.add(mesh,paint,Y(pi))
    for k in (-1,1):
        for j in range(3):
            x=k*(r+.334+.817*j)
            # Broad fluted pylons and sloped wings enter the haunch tangent
            # to the outer ring. Keep an unbroken path through the opening.
            height=2.461-.169*j
            rad=.347-.031*j
            a.add(post([(0.,rad+.081,.719),(.231,rad+.033,.681),(.431,rad+.017,.631),
                        (height-.131,rad,.613),(height,rad+.091,.687)]),BLACK,T(x))
            for y,w,paint in [(.09,.131,BRONZE),(.29,.057,BRASS),
                               (height-.331,.171,BRONZE),(height-.211,.043,BEAD)]:
                a.add(post([(y,rad+.041,.691),(y+w,rad+.041,.691)]),paint,T(x))
            for dx in (-.134,.0,.134):
                a.lintel(x+dx,1.111,.617,.031,1.431,.057,BRASS)
            a.add(post([(.0,rad+.097,.733),(.121,rad+.104,.747),
                        (.191,rad+.099,.733),(.249,rad+.061,.697)]),
                  VERDIGRIS,T(x))
            # The wing shoulders are cast in the same stepped profile as
            # the posts. Three short luminous reeds mark each threshold.
            for base,w in ((.193,.037),(.349,.026),(height-.173,.041)):
                a.add(post([(base,rad+.061,.694),(base+w,rad+.067,.713)]),BRASS,T(x))
                a.lintel(x,base+.011,.713,.387,.011,.029,CUT)
            y0=height-.316
            a.relief([(x,.316),(x-.167,.911),(x-.173,y0-.761),
                      (x,y0),(x+.173,y0-.761),(x+.169,.931)],.677,.137,BRONZE)
            for dx in (-.121,.0,.121):
                top=y0-.171-abs(dx)*1.71
                a.relief([(x+dx,.531),(x+dx-.029,.889),(x+dx,top),
                          (x+dx+.029,.937)],.749,.051,CUT if dx==0 else BRASS)
            a.lintel(x,height-.073,.687,.417,.031,.071,BRASS)
            u=np.linspace(.0,1.,27)
            angle=.884-.189*j
            end=cos(angle)*(r+.571)*k
            top=spring+sin(angle)*(r+.571)
            p=points(x+(end-x)*u*u,height-.031+(top-height+.031)*np.sin(.5*pi*u),0)
            for depth in (-.417,.417):
                a.add(rod(p,.189,.23),BRONZE,T(z=depth))
                a.add(rod(p,.049,.061),BRASS,T(z=depth+.127))
                if depth>0.:
                    a.add(rod(p,.014,.017),CUT,T(z=depth+.157))
    return a.assembly()

def railcars(s,full):
    """A carriage on the gallery tracks. Its long copper nose
    and segmented picture windows are in the same profile as the arcade."""
    # Travel is in local +Z, defined by the street's common motion stage.
    dark=mat('263038',.731,.387,0,.49,365)
    bronze=mat('a47541',.817,.286,0,.31,365)
    glass=mat('475764',.631,.217,0,.19,365)
    cabin=mat('ffd09d',.111,.219,1.31,.11,365)
    marks=mat('ee6434',.113,.317,2.17,.07,365)
    carriage=Stonework()
    section=v([[-.711,-.54],[-1.09,-.29],[-1.047,.33],[-.61,.63],
               [.61,.63],[1.047,.33],[1.09,-.29],[.711,-.54]])
    z=v([-5.91,-5.671,-4.87,-4.01,2.81,4.417,5.691,6.07])
    spans=v([.49,.83,.97,1.,1.,.88,.41,.13])[:,None]
    p=points(spans*section[:,0],spans*section[:,1]-.116*spans,z[:,None])
    carriage.add(loft(p),dark)
    for k in (-1,1):
        x=k*1.054
        for i in range(-4,4):
            carriage.lintel(x,.013,i*.913-.11,.061,.37,.721,cabin if i%3 else glass)
            carriage.lintel(x,.209,i*.913-.11,.113,.029,.827,bronze)
            carriage.lintel(x,.016,i*.913+.27,.061,.381,.061,bronze)
            carriage.lintel(.87*x,-.39,i*.913-.11,.417,.171,.893,bronze)
        carriage.pipe(points(k*.87*spans[:,0],spans[:,0]*.37,z),.061,bronze)
        carriage.lintel(k*.367,-.11,-5.917,.147,.147,.089,marks)
    for k in (-1,1):
        carriage.lintel(.691*k,.437,-.319,.113,.087,7.281,bronze)
        carriage.lintel(.931*k,.273,-.791,.137,.087,8.993,dark)
        carriage.lintel(.467*k,-.106,5.657,.137,.217,.177,cabin)
    carriage.add(post([(.449,.491,3.717),(.546,.391,2.93),(.621,.241,1.931)]),bronze)
    for i in range(-4,4):
        carriage.lintel(.0,.61,i*.461,.377,.049,.297,dark)
    # The descent lasts 170 frames. Resume the same crossing when
    # the camera cuts to the street. Motion uses the carriage's local Z.
    phase=.0 if full else 170./60.
    speed,length=7.1,1.117
    train=S(1.131,2.553,length)
    where=T(-29.71+speed*length*phase,21.789,-55.789)@Y(pi*.5)@train
    motion=(speed,.0,.0,.0)
    for mesh,finish in carriage.assembly():
        s.add(mesh,where,finish,extra=motion)
