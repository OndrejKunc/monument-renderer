"""Travelling clothes cut to fit the bind pose on the avenue.

Lengths are in metres. The centre of the back is azimuth zero. The first
and last columns meet at a seam at the front of a closed garment. The
layers have separate hems, tucks and envelopes for the moving figure.
"""
from math import pi, tau
import numpy as np
from numpy import cos, sin
from scipy.interpolate import PchipInterpolator
from monument.geometry import surface, ribbon, mat, rim, ball
from monument.space import T, S, X, Y, Z, v, unit

GOWN, ARM, CLOAK, COWL, BELT, STOLE = 0, 6, 9, 10, 11, 12
SILK=mat('874e41',.008,.711,0,.19,361)
SLEEVE=mat('614361',.009,.72,0,.21,369)
BRASS=mat('9c6d45',.731,.477,0,.31,362)
PATINA=mat('534337',.614,.481,0,.27,362)
STONE=mat('254541',.24,.311,0,.29,362)


def xyz(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),-1)


def gauss(x):
    return np.exp(-x*x)


def ramp(a,b,x):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)


def pleat(x):
    # A rounded face and a tighter return into the shadow.
    return cos(x)-.27*cos(2.*x)+.083*cos(3.*x)


def tuck(x):
    return .81*gauss((x-.9)/.81)-gauss(x/.51)+.43*gauss((x+1.)/.86)


def horizon(p,n,tube,lod):
    """Approximate how much sky the opposite side of a fold cuts out.

    Sweep both warp and weft in both directions. Keep the highest local
    horizon so the bottom of a pleat can go dark even on a broad hem.
    These values travel on the fabric through all the animation passes.
    """
    occ=np.zeros(p.shape[:2],'f')
    for axis in (0,1):
        ids=np.arange(p.shape[axis])
        for sign in (-1,1):
            highest=0.
            for dist in ((1,2,4,8,15) if lod==3 else (1,3)):
                j=ids+sign*dist
                j=j%ids[-1] if axis and tube else np.clip(j,0,ids[-1])
                d=np.take(p,j,axis=axis)-p
                length=np.sqrt(np.sum(d*d,-1)+1.e-10)
                facing=np.sum(n*d,-1)/length
                highest=np.maximum(highest,facing*np.clip(1.08-3.1*length,0.,1.))
            occ+=highest*(.38+.62*highest)
    return np.clip(1.-.527*occ,.21,1.)


def sheet(add,lod,p,bone,ao=1.,tube=True,reverse=False,uv=None):
    form=surface(*np.moveaxis(p,-1,0),uv=uv,flip=reverse)
    rows=form.data.reshape(*p.shape[:2],9)
    n=rows[...,3:6]
    if tube:
        n[:,0]=n[:,-1]=unit(n[:,0]+n[:,-1])
    if lod>=2:
        ao=ao*horizon(rows[...,:3],n,tube,lod)
    else:
        ao=np.broadcast_to(ao,rows.shape[:2])
    add(form,SILK if bone==GOWN else SLEEVE,bone,ao)
    return rows


def edge(add,lod,row,bone,radius):
    """A rolled edge following the parent panel's weave coordinates."""
    n=6 if lod==3 else 4
    binding=ribbon(row[:,:3],radius,n)
    binding.data[:,6:8]=np.repeat(row[:,6:8],n,axis=0)
    add(binding,SILK if bone==GOWN else SLEEVE,bone,.76)


def gown(add,lod,style):
    # Cut the overskirt on the bias. Draw in a little cloth under the
    # waist wrap and again under each shoulder. The long back panels
    # ride on the same envelope as this underskirt.
    hem=(.151,.224,.343,.193,.283)[style]
    span=(.328,.347,.321,.362,.298)[style]
    profile=PchipInterpolator([hem,.533,.878,1.019,1.127,1.319,1.451,1.491,1.569,1.624],
        [[span,.443,-.064],[.278,.336,-.039],[.213,.216,-.008],[.183,.173,.006],
         [.168,.148,.014],[.204,.154,.027],[.249,.156,.023],[.284,.141,.029],
         [.188,.117,.011],[.106,.094,.019]])
    n=(12,24,58,136)[lod]
    m=(8,12,29,79)[lod]
    a=np.linspace(-pi,pi,n+1)
    t=np.linspace(0.,1.,m+1)[:,None]
    h=hem+(1.624-hem)*t
    w,d,b=np.moveaxis(profile(h),-1,0)
    bias=a+.34*style+.114*cos(4*a+style)+.076*sin(7.*a-3.11*t)+.252*t*t
    grain=(10+style)*bias+1.47*sin(2.*a+3.1*t)
    loose=1.-ramp(.8,1.067,h)
    tuck_in=gauss((h-1.071)/.031)
    amp=(.007+.031*loose*(1.-t)**1.39)*(1.-.76*tuck_in)
    flutes=pleat(grain)+.43*sin(5.*a+6.*t)+.19*pleat(16.*a-7.*t)
    if lod>=2:
        flutes+=.23*pleat((23+style)*a+4.*sin(4.*a+2.*t)+1.2*sin(9.*t))
        flutes+=.21*sin(37.*a+9.*t)*gauss((h-.98)/.241)
        # Oblique wrinkles just above and below the waist knot.
        gather=gauss((h-1.096)/.152)
        flutes+=gather*(1.17*pleat(91*h+3.91*sin(2.*a+2.*h)+style)
                        +.87*sin(57.*h-1.41*cos(5.*a)-style))
    lift=(1.-t)**3
    y=h+lift*(-.061*cos(a)+.034*sin(3.*a+style)+.012*flutes)
    x=(w+amp*flutes)*sin(a)
    z=b-(d+amp*flutes)*cos(a)
    under=(.91-.33*gauss((h-1.079)/.083))*(1.-.24*ramp(1.21,1.54,h))
    rows=sheet(add,lod,xyz(x,y,z),GOWN,under,reverse=True)
    if lod==3:
        edge(add,lod,rows[0],GOWN,.0041)
    if not lod:
        # Preserve the negative space around the elbows even when a
        # whole traveller spans only a few dozen pixels on the crane.
        cowl(add,lod,style)
        h=v([1.51,1.327,1.157,.973,.817,.701])[:,None]
        r=v([.073,.089,.073,.067,.039,.023])[:,None]
        a=np.linspace(-pi,pi,6)
        for side in (-1,1):
            p=xyz(.277*side+r*sin(a),h,.017-r*cos(a))
            sheet(add,lod,p,ARM,.861)
        return
    if lod>=2:
        sash(add,lod,style,profile)
    cape(add,lod,style,profile)
    cowl(add,lod,style)


def sash(add,lod,style,profile):
    n,m=(92,29) if lod==3 else (37,8)
    a=np.linspace(-pi,pi,n+1)
    t=np.linspace(0.,1.,m+1)[:,None]
    bias=(.061,-.053,.066,-.017,.041)[style]
    y=1.147-.133*t+bias*sin(a)*(.34+.66*t)+.018*cos(3.*a+style)-.013*cos(a)
    w,d,b=np.moveaxis(profile(y),-1,0)
    tuckline=t+.18*sin(a-.53)+.094*sin(3.*a+2.*t+style)
    ridges=.0071*pleat(13.*tuckline)+.0032*sin(26.*t+4.71*cos(a)+.51*style)
    r=.023+.009*sin(pi*t)+ridges+.004*sin(9.*a-3.*t)
    x=(w+r)*sin(a)
    z=b-(d+r)*cos(a)
    rows=sheet(add,lod,xyz(x,y,z),BELT,.813+.091*t)
    if lod==3:
        edge(add,lod,rows[0],BELT,.0021)
        edge(add,lod,rows[-1],BELT,.0034)


def cape(add,lod,style,profile):
    """The indigo cloak pools towards one hip. The shorter russet mantle
    is gathered to a brooch and one of its ends hangs free, over the back.
    """
    n=(0,14,44,127)[lod]
    m=(0,14,31,104)[lod]
    s=np.linspace(-1.,1.,n+1)
    t=np.linspace(0.,1.,m+1)[:,None]
    u=s*.5+.5
    # Distinct shoulder cuts and falls. Order follows the citizen styles.
    if style==0:
        hem=.181+.366*u**3+.074*gauss((s+.84)/.34)
        shoulder=.21
    elif style==1:
        hem=.886+.394*(1.-u)**1.331-.031*sin(4.31*s)
        shoulder=.182
    elif style==2:
        hem=.543+.763*u**1.541
        shoulder=.167
    elif style==3:
        hem=.304+.287*gauss((s+.29)/.266)+.123*u
        shoulder=.212
    else:
        hem=.721+.163*s**2+.246*s
        shoulder=.167
    if lod==1:
        hem=hem*.71+.189
    cut=(.083,-.166,.149,-.091,.119)[style]
    caught=style in (2,4)
    high=(1.61 if caught else 1.493)+.027*s*cut-.016*s*s
    # The grain converges on a point at shoulder height, then relaxes
    # into uneven fan pleats below the ribs.
    grain=s+cut*(.41*t+sin(2.71*t))+.054*sin(7.*s+3.1*t+style)+.076*sin(4.27*s-1.9*t)
    grain+=.113*sin(2.67*s+2.17*t+style)+.079*t*t*sin(7.*s-2.*t)
    ridges=pleat((13.9+style)*grain+1.93*style)+.37*sin(7.21*s+3.717*t+style)
    if lod>=2:
        ridges+=.353*pleat(28.71*grain-1.71*t+1.037*cos(11.*s+style))
        ridges+=.156*pleat(47.7*s+3.61*sin(6.7*s+t*5.91)+7.*t)
    level=high+(hem-high)*t
    sag=(1.-s*s)*sin(pi*t)**2
    arc=level-.061*sag+.013*ridges*t**3
    rip=.011*sin(17.91*s+.671*style)+.007*cos(39.1*s+style)
    y=arc+rip*t**6
    w,d,b=np.moveaxis(profile(np.maximum(.152,y)),-1,0)
    width=shoulder-.016*ramp(1.48,1.161,y)+.131*ramp(1.019,.111,y)
    shift=cut*.31*ramp(1.511,.373,y)
    x=shift+width*(s+.024*sin(7.73*s+1.67*t+style))
    if style==2:
        x=x*(1.-.58*t)+.126-.24*t
    if style==1:
        x+=.026*t
    if style==4:
        x=x*.711+.053*sin(5.71*t+.11)
    # A heavier hem pulls away from the back over the sash. Side edges
    # return towards the hips and the lining folds in on itself.
    loose=ramp(1.51,.321,y)
    lip=.018*gauss((abs(s)-.977)/.04)
    curved=1.-np.sqrt(np.clip(1.-(x/(w+.047))**2,.12,1.))
    depth=b-d+.721*d*curved-.047-.053*loose
    depth-=.019*gauss((y-1.07)/.111)
    depth-=ridges*(.011+.018*loose)+lip
    # Diagonal undercuts formed where the shoulder gathers pull taut.
    fall=1.55-y
    pull=fall+cut*s-.061*cos(3.41*s+style)
    depth-=.017*tuck((pull-.259)/.039)
    depth-=.011*tuck((pull-.316+.031*s*s)/.033)
    depth-=.007*tuck((pull-.449+.101*s)/.051)
    if lod==3:
        depth+=.0028*sin(41.*grain+11.41*t)*sin(52.*s-13.*t+1.1)
        depth+=.0024*cos(19.*s+t*18.31)*sin(68.*t+3.01*sin(4.31*s+style))
    # Roll the top selvedge in under the shawl, inside the shoulder.
    fixed=ramp(1.494,1.599,y) if caught else ramp(1.357,1.473,y)
    depth=depth*(1.-fixed)-.061*fixed
    x*=1.-(.571 if caught else .261)*fixed
    light=.937-.419*ramp(1.239,1.491,y)
    if style==1:
        light*=1.-.263*gauss((x-.126)/.131)
    rows=sheet(add,lod,xyz(x,y,depth),CLOAK,light,False)
    if lod>=2:
        edge(add,lod,rows[-1],CLOAK,.0041)
    if lod==3:
        for i in [0,-1]:
            edge(add,lod,rows[:,i],CLOAK,.0033)
        fringe(add,rows[-1],CLOAK,.031 if style else .013,style)
    if style in (1,3) and lod>=2:
        # A long loose end, with extra material along its outside edge.
        n,m=(63,83) if lod==3 else (21,24)
        s=np.linspace(-1.,1.,n+1)
        t=np.linspace(0.,1.,m+1)[:,None]
        side=1. if style==1 else -1.
        length=.993+.061*s+.037*cos(4.31*s)
        h=1.438-t*length-.026*sin(5.3*s)*t**3
        w,d,b=np.moveaxis(profile(h),-1,0)
        slack=ramp(.011,.717,t)
        x=side*(.123-.111*ramp(.0,.451,t)+.041*t*t)
        x=x+(.067+.086*t**.71)*(s+.087*sin(4.17*s+2.331*t))
        f=7.117*s+.93*sin(4.*s+t*.741)-1.81*t+1.01*sin(4.71*t+1.31*s)
        z=b-d-.103-.043*slack
        z-=.005*pleat(f*1.83+3.41*t)+(.009+.011*t)*pleat(f)
        z+=.027*s*s-.023*gauss((h-1.113)/.106)
        z+=.017*tuck((1.273-h-.077*s)/.041)
        z+=.013*tuck((1.138-h-.053*s-.041*s*s)/.037)
        z+=.009*tuck((1.041-h+.071*s)/.049)
        z+=.0031*sin(17.91*s-7.11*t)*cos(3.*s+13.61*t)
        z=z*(1.-ramp(1.29,1.419,h))-.079*ramp(1.29,1.419,h)
        tail=sheet(add,lod,xyz(x,h,z),STOLE,.942-.26*ramp(1.303,1.54,h),False)
        if lod==3:
            for i in [0,-1]:
                edge(add,lod,tail[:,i],STOLE,.0031)
            edge(add,lod,tail[-1],STOLE,.0043)
            fringe(add,tail[-1],STOLE,.061,style+2)
            brocade(add,tail[-22:,:,:],STOLE,style,.028)
            brocade(add,tail[:,0:14,:].transpose(1,0,2)[::-1],STOLE,style,.017)


def fringe(add,row,bone,length,seed):
    """Bundles of the warp reappear beyond the knotted hem."""
    rng=np.random.default_rng(4113+seed)
    for stitch in row[1:-1]:
        k=length*rng.uniform(.31,1.1)
        if rng.random()<.14:
            continue
        p=stitch[:3]
        end=v([rng.uniform(-.29,.29),-1.,rng.uniform(-.26,.14)])
        yarn=ribbon([p,p+.21*k*end,p+.49*k*end,p+k*end],
                    [.0017,.0021,.0013,.00041],4)
        yarn.data[:,6:8]=stitch[6:8]
        add(yarn,SLEEVE,bone,.931)


def brocade(add,rows,bone,style,width):
    """Couch two narrow cords onto a folded edge.

    Positions follow distances measured *over* the folds. Evaluate on
    the underlying triangles, including the diagonal, so the individual
    threads stay against the fabric as it flexes. Different sides of the
    cord come to the front at alternating crossings.
    """
    linen=mat('ae8d65' if style else '998562',.16,.71,0,.33,362)
    silk=mat('7c4932' if style else '537062',.113,.73,0,.27,362)
    satin=mat('4e372b' if style else '39353d',.117,.841,0,.26,362)
    h,w,_=rows.shape
    length=np.linalg.norm(np.diff(rows[-1,:,:3],axis=0),axis=-1)
    track=np.r_[0.,np.cumsum(length)]
    d=np.linalg.norm(np.diff(rows[::-1,:,:3],axis=0),axis=-1)
    depth=np.vstack([np.zeros((1,w)),np.cumsum(d,axis=0)])
    count=max(5,round(track[-1]/(width*1.871)))
    s=np.linspace(0.,1.,count*18+1)
    u=np.interp(s*track[-1],track,np.arange(w))
    j=np.minimum(u.astype(int),w-2)
    a=u-j
    d=depth[:,j]*(1.-a)+depth[:,j+1]*a
    phase=s*count*tau
    def locate(across):
        target=across*width
        i=np.clip(np.sum(d<target,axis=0)-1,0,h-2)
        idx=np.arange(len(s))
        m=d[i,idx]
        b=1.-np.clip((target-m)/(d[i+1,idx]-m+1.e-9),0.,1.)
        i=h-2-i
        return (rows[i,j,:6]*(1.-np.maximum(a,b))[:,None]
                +rows[i+1,j+1,:6]*np.minimum(a,b)[:,None]
                +rows[i,j+1,:6]*np.maximum(0.,a-b)[:,None]
                +rows[i+1,j,:6]*np.maximum(0.,b-a)[:,None])
    def cord(path,r,material,rise):
        cross=[]
        for t in [-1.,0.,1.]:
            p=locate(path+r*t)
            n=unit(p[:,3:6])
            lift=rise+.54*r*width*(1.-t*t)
            cross.append(p[:,:3]+n*lift[:,None])
        shape=surface(*np.moveaxis(np.stack(cross),-1,0))
        n0=shape.data[:,3:6].reshape(3,len(s),3)
        if np.mean(np.sum(n0[1]*n,axis=-1))<0.:
            n0*=-1.
            shape.indices=shape.indices[:,::-1]
        add(shape,material,bone,.873)
    center=.748+.024*cos(phase*2.)
    knot=.271*cos(phase)+.051*cos(phase*3.)
    lift=.0013+.00056*sin(phase)
    cord(center+knot,.061,linen,lift)
    cord(center-knot,.077,silk,.0026-lift)
    cord(.24+.041*sin(2.*phase),.057,satin,.0013+.00051*sin(phase))
    cord(1.237+.023*cos(2.*phase),.036,linen,.00086+.00021*sin(phase))
    # Small irregular groups of inlaid beads catch reflected daylight.
    x=locate(center)
    for j in range(0,len(s)-1,18):
        p=x[j,:3]+x[j,3:6]*.0017
        r=width*(.097 if j%54 else .069)
        add(ball(7,4).place(T(p)@S(r)),PATINA if j%54 else BRASS,bone,.933)


def cowl(add,lod,style):
    # The upper return is inside the collar. Cut on the bias across the
    # shoulders. Each panel has an individual line of weight, a high pin
    # and a low hanging fold. Keep the roll and outer fabric continuous.
    n=(12,24,64,181)[lod]
    m=(4,9,29,92)[lod]
    a=np.linspace(-pi,pi,n+1)
    t=np.linspace(0.,1.,m+1)[:,None]
    left=sin(a)
    back=cos(a)
    spine=np.maximum(0.,back)
    side=(-1.,1.,1.,-1.,-1.)[style]
    high=(1.724,1.712,1.739,1.711,1.731)[style]
    if style==0:
        fall=.407*gauss((a+.43)/.633)+.045*spine**2
        peak=.029*left-.034*gauss((a+.77)/.56)
        pin_at=.414
    elif style==1:
        fall=.231*gauss((a-.051)/.953)
        peak=-.044*left+.013*sin(3.*a+.61)
        pin_at=.526
    elif style==2:
        fall=.239*gauss((a-.69)/.417)+.051*spine**1.8
        peak=.021*left-.013*cos(3.*a)
        pin_at=0.
    elif style==3:
        fall=.273*gauss((a-.13)/.873)
        peak=-.027*left+.021*sin(3.*a)
        pin_at=.451
    else:
        fall=.139*gauss((a+.73)/.831)
        peak=.027*left+.024*sin(2.*a)
        pin_at=0.
    # The cowl narrows to a crossed neck wrap for two of the other cuts.
    short=style in (2,4)
    bias=side*left
    asym=.93+.091*sin(a+1.67*style)+.076*cos(3.*a-.91*style)
    gores=sin(pi*t)
    q=t+gores*(.053*sin(2.*a+1.41*style)+.031*sin(3.*a-4.31*t+.311*style))
    g=q+(.031*sin(2.*a-.741*style+1.17*t)+.079*bias)*(.391+.609*t)
    # A compressed, turned neck opening, then long folds fanning into
    # the hanging edge. Pinching shortens the ridges around the brooch.
    pinch=gauss((a-pin_at*side)/.314) if pin_at else 0.
    ridge=.0051*pleat(17.91*g+1.91*sin(2.*a-.941*style))
    ridge+=.0031*pleat(32.11*g-2.31*sin(3.*a+1.11*t)+style)
    ridge+=.016*tuck((g-.183+.043*sin(3.*a+style))/.077)
    ridge+=.024*tuck((g-.391+.113*cos(2.*a+1.61*style))/.121)
    ridge+=.014*tuck((g-.619-.062*sin(3.*a-.916*style))/.097)
    ridge+=.024*tuck((g-.793-.109*sin(2.*a+style))/.129)
    ridge+=.0081*tuck((g-.871+.043*cos(5.*a+style))/.051)
    if lod==3:
        ridge+=.0021*sin(57.*g+3.61*sin(6.*a+1.3*t))
        ridge+=.0019*cos(16.*a+1.47*sin(11.3*t))*sin(43.*g+4.37*a)
    ridge*=ramp(.0,.109,t)*(.671+.417*spine)*(1.-.431*pinch)
    # The fold is cut longer on one side, with a much shorter return
    # over the opposite shoulder. The inner lip seats below the chitin.
    at_arm=ramp(.541,.937,abs(left))
    incline=(.171+.106*at_arm if short else .262)*asym
    h=high+.009*sin(3.*a+style)+peak*(1.-t)*ramp(.029,.247,t)
    h=h-incline*q-fall*(q**1.317)-.046*(1.-ramp(.0,.057,t))
    h+=.016*sin(3.*a+2.71*t+style)*t+.032*pinch*q-.314*ridge
    # Rise over the shoulder joint before dropping down the arm.
    h+=.081*(left**4)*gauss((q-.69)/.249)
    if style==3:
        h+=.019*(left**4)*q
    width=.101+.046*ramp(.0,.087,t)+(.129+.121*at_arm if short else .246)*(1.-(1.-q)**1.31)
    depth=.111+.043*ramp(.0,.071,t)+(.101+.043*at_arm if short else .141)*(1.-(1.-q)**1.281)
    w=width+ridge+.009*cos(6.*a+style+1.31*t)*t
    d=depth+ridge+.023*spine*t*t
    x=w*left*(1.+.129*t*back**2)
    if style in (2,3,4):
        x+=.023*t**3*left**5
    z=.023-.039*t-d*back*(1.+.299*t*left**2)
    cover=.947-.401*gauss(t/.091)-.113*pinch
    shawl=sheet(add,lod,xyz(x,h,z),COWL,cover)
    if lod>=2:
        edge(add,lod,shawl[-1],COWL,.0049)
        if pin_at:
            j=round((.5+side*pin_at/tau)*n)
            i=round((.561 if style==0 else .731)*m)
            pin(add,lod,style,shawl[i,j,:3],side)
    if lod==3:
        edge(add,lod,shawl[-2],COWL,.0026)
        brocade(add,shawl[-31:,n//6:5*n//6,:],COWL,style,.033 if style else .038)
        if style==1:
            fringe(add,shawl[-1,n//3:2*n//3],COWL,.031,7)


def pin(add,lod,style,p,side):
    """Repoussé clasp. A few dark vanes cradle green stone in worn metal."""
    pin=T(p)@Y(-side*.517)@X(.274)@Z(side*.399)
    length=.041 if style==1 else .034
    seat=pin@T(z=-.009)@S(.031,length,.016)
    fine=lod==3
    add(ball(27 if fine else 11,13 if fine else 6).place(seat),PATINA,COWL,.761)
    hoop=pin@T(z=-.019)@X(.5*pi)@S(.027,.027,length*.916)
    add(rim(.113,39 if fine else 14,7 if fine else 5).place(hoop),BRASS,COWL)
    add(ball(19 if fine else 10,11 if fine else 5).place(pin@T(z=-.027)@S(.014,.019,.009)),
        STONE,COWL)
    if not fine:
        return
    for side in (-1,1):
        for j in range(5):
            angle=side*(.411+j*.536)
            loc=pin@S(.029,length,.015)@Z(angle)
            add(ball(11,7).place(loc@T(y=.799,z=-1.52)@S(.074,.247,.189)),BRASS,COWL)
            add(ball(9,5).place(loc@T(y=1.09,z=-1.27)@S(.061,.083,.176)),PATINA,COWL)
    for k in (-1,1):
        add(rim(.173,21,6).place(pin@T(0,length*k,-.014)@X(pi*.5)@S(.009,.009,.011)),
            BRASS,COWL)
    # A short drop, like the setting on the wristlet.
    drop=T(p+v([.009,-length,-.024]))
    for j in range(3):
        add(ball(11,6).place(drop@T(y=-.009*j)@S(.0043,.006,.0036)),BRASS,COWL)
    add(ball(19,11).place(drop@T(y=-.031)@S(.007,.012,.007)),STONE,COWL)


def sleeve(add,lod,style,k):
    # The sleeve binds in a straight line. The forearm shortens on the
    # inside of the elbow in citizenPose. Cut a fuller upper arm and
    # leave enough material above the cuff to ruche when it flexes.
    n=(0,8,21,69)[lod]
    m=(0,12,39,126)[lod]
    a=np.linspace(-pi,pi,n+1)
    t=np.linspace(0.,1.,m+1)[:,None]
    h=1.579-(.701 if lod>=2 else .771)*t
    phase=.971*style+.346*k
    if lod==1:
        r=PchipInterpolator([0.,.079,.217,.526,.826,1.],
                            [.003,.082,.093,.069,.061,.041])(t)
        r=r+.006*cos(4.*a+2.*t+phase)*ramp(0.,.079,t)
        sheet(add,lod,xyz(k*.277+r*sin(a),h,.017-r*cos(a)),ARM,.831)
        return
    barrel=PchipInterpolator([.876,.907,.943,.964,1.021,1.092,1.149,
                              1.231,1.383,1.458,1.503,1.542,1.567,1.579],
                             [.046,.051,.056,.059,.062,.063,.056,
                              .069,.081,.087,.089,.073,.043,.003])
    r=barrel(h)+(.0,.004,.007,.018,.009)[style]*gauss((h-1.189)/.193)
    fold=gauss((h-1.169)/.129)
    cuff=gauss((h-.951)/.071)
    # Diagonal tension on the bicep, opposing folds at the elbow.
    # Leave long smooth areas between them, pulled taut over the joint.
    helix=t+.053*cos(a+phase+2.041*t)+.014*sin(3.*a+1.391*phase)
    front=.5-.5*cos(a)
    kinks=pleat(37.71*helix+.93*sin(3.*a+6.*t)+phase)
    kinks+=.231*pleat(62.31*t+4.37*sin(2.*a+6.01*t+phase))
    kinks*=.0016+fold*(.0047*front+.0009)+.0031*cuff
    pinch=.91*sin(a+.911*phase)+.149*cos(3.*a-.41*phase)
    kinks+=.0091*tuck((h-1.31-.093*pinch)/.024)
    kinks+=.011*tuck((h-1.217-.047*sin(a+1.39*phase))/.019)
    kinks+=.006*tuck((h-1.107+.043*sin(a+.74*phase))/.02)
    kinks+=.007*tuck((h-.979-.029*pinch)/.017)
    free=ramp(1.575,1.496,h)*ramp(.88,.927,h)
    darts=pleat(5.*a+1.731*t+.541*sin(3.*a+phase))
    darts+=.237*pleat(11.*a+4.11*t+phase)
    r=r+free*(kinks+darts*(.0026+.0039*cuff+.0011*fold))
    if lod==3:
        fine=.0013*sin(9.*a+17.1*t)*cos(3.*a+39.*t+phase)
        fine+=.0009*sin(97.7*t+2.31*sin(3.*a+6.83*t))*sin(7.*a+8.81*t)
        r+=free*fine
    y=h+free*(.008*cos(3.*a-3.1*t+phase)+.003*sin(5.*a+8.91*t)-.41*kinks)
    armpit=.23*ramp(1.217,1.511,h)
    shadow=.939-armpit*(1.-k*sin(a))-.379*ramp(.962,.876,h)
    sheet(add,lod,xyz(k*.277+r*sin(a),y,.017-r*cos(a)),ARM,shadow)
    # Wraps and the turned-under lower lip are separate from the sleeve.
    m=41 if lod==3 else 11
    t=np.linspace(0.,1.,m+1)[:,None]
    y=.926-.117*t+(.011+.0037*k)*sin(a+phase)*(1.-t)+.0023*cos(3.*a+1.41*t)
    y+=.0073*ramp(.931,1.,t)-.0151*(1.-ramp(0.,.093,t))
    angle=t-.167*k*sin(a+phase)-.091*cos(3.*a+1.131*t)
    pleats=.0027*pleat(12.81*angle)+.0011*pleat(26.9*t+2.01*cos(2.*a+phase))
    pleats*=1.-ramp(.711,.941,t)
    r=.061-.014*t+.0021*cos(4.*a-.911*t)+pleats
    r+=.0041*gauss((t-.86)/.036)-.031*ramp(.931,1.,t)-.026*(1.-ramp(0.,.081,t))
    rows=sheet(add,lod,xyz(k*.277+r*sin(a),y,.017-r*cos(a)),ARM,
               .94-.327*ramp(.91,1.,t))
    if lod==3:
        edge(add,lod,rows[4],ARM,.0031)
        edge(add,lod,rows[-4],ARM,.0027)
        brocade(add,rows[9:-6],ARM,style,.021)
        # Discrete bronze stitches at the ends of the bias seam.
        for j in range(11):
            idx=int((.5+.109*k+.049*sin(.49*j))*n)
            p=rows[round(m*(.201+.051*j)),idx,:3]
            add(ball(8,5).place(T(p)@Y(-.51*k)@S(.0021,.0031,.0019)),
                BRASS if j%3==0 else PATINA,ARM,.871)
