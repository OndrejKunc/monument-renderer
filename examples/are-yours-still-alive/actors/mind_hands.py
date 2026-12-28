"""Pose the hand beside the campfire. Distances are in decimetres."""
from form import *
from pathlib import Path
from scipy.interpolate import PchipInterpolator
ARCHIVE=Path(__file__).resolve().parents[1]/"assets"/"mind-palms.npz"
BEND=.339
OPEN_BEND=.771
HINGE=v([.0,-.664,-.261])


def ramp(a,b,x):
    u=np.clip((x-a)/(b-a),0.,1.)
    return u*u*(3.-2.*u)


def articulate(points,human):
    """Integrate each knuckle's bend along its finger.

    Local Y follows the length of the hand. Rotating both the centre line
    and its cross section preserves the volume of the finger pads. The
    base of the index stays straight as the other three fingers relax.
    """
    x,y,z=points.T
    result=points.copy()
    border=([(-.237,-.177),(.016,.073),(.324,.429)] if human else
            [(-.216,-.131),(.073,.168),(.364,.443)])
    sides=[ramp(a,b,x) for a,b in border]
    weight=[1.-sides[0],sides[0]-sides[1],sides[1]-sides[2],sides[2]]
    thumb=ramp(-.339-.31*y,-.477-.291*y,x)*ramp(-.25,.211,y)
    dy=np.zeros_like(y)
    dz=np.zeros_like(z)
    # Proximal and distal interphalangeal pivots and three flexions.
    guide=([(.674,.899,-.096,.143,.111),(.769,1.021,.419,.526,.273),
            (.721,.951,.501,.746,.34),(.637,.787,.647,.911,.391)] if human else
           [(.703,.971,-.103,.073,.149),(.787,1.064,.247,.557,.291),
            (.737,.936,.377,.65,.437),(.607,.743,.441,.731,.491)])
    for i,(first,last,b0,b1,b2) in enumerate(guide):
        # Integrate the changing tangent at a submillimetre interval.
        axis=np.linspace(-1.76,1.481,2301)
        step=axis[1]-axis[0]
        bend=b0*ramp(.266,.556,axis)+b1*ramp(first-.103,first+.103,axis)
        bend+=b2*ramp(last-.093,last+.093,axis)
        tilt=np.interp(y,axis,bend)
        ydiff=np.interp(y,axis,np.cumsum(np.cos(bend)-1.)*step)
        zdiff=np.interp(y,axis,np.cumsum(np.sin(bend))*step)
        radius=z+.083
        dy+=weight[i]*(ydiff-radius*np.sin(tilt))
        dz+=weight[i]*(zdiff+radius*(np.cos(tilt)-1.))
    result[:,1]+=dy*(1.-thumb)
    result[:,2]+=dz*(1.-thumb)
    result[:,0]-=(.117 if human else .047)*thumb*ramp(-.26,.421,y)
    result[:,0]-=.109*ramp(.379,.913,y)*ramp(.334,.622,x)
    result[:,0]+=.019*ramp(.673,.947,y)*(1.-sides[0])
    return result


@lru_cache(3)
def hand(human,open_hand=False):
    """Restore the palm plane before articulating the digits."""
    prefix="male" if human else "female"
    with np.load(ARCHIVE) as data:
        points=data[prefix+"_pos"].astype("f")/16000.
        tri=data[prefix+"_tri"].astype(np.uint32)
    x,y,z=points.T
    heights=[-1.67,-1.23,-.76,-.55,-.33,-.11,.02,.22,.46,.58,.76,.93,1.08,1.22,1.34]
    depths=([.236,.238,.246,.281,.321,.299,.222,.139,.076,.057,.086,.146,.183,.16,.17]
            if human else [.241,.243,.239,.272,.288,.253,.207,.092,.032,.006,.003,.035,.063,.071,.063])
    palm=PchipInterpolator(heights,depths)(y)
    # Across each web the four splines agree. Beyond the proximal
    # phalanges each fingertip follows its own curve into contact.
    phalanx=[.31,.45,.58,.745,.87,.976,1.08,1.176,1.325]
    if human:
        curves=[[.13,.11,.103,.139,.181,.223,.224,.222,.219],
                [.13,.061,.031,.034,.079,.114,.163,.162,.162],
                [.13,.041,.022,.053,.113,.171,.194,.19,.19],
                [.13,.048,.067,.111,.123,.119,.124,.12,.12]]
        border=[(-.25,-.174),(.011,.063),(.266,.406)]
    else:
        curves=[[.067,.038,.026,.026,.051,.081,.096,.089,.092],
                [.067,.013,-.009,-.016,-.005,.014,.042,.063,.065],
                [.067,.005,-.011,.012,.047,.079,.098,.101,.098],
                [.067,.043,.05,.079,.08,.08,.08,.08,.08]]
        border=[(-.154,-.081),(.097,.181),(.36,.491)]
    distal=PchipInterpolator(phalanx,curves[0])(y)
    for (a,b),curve in zip(border,curves[1:]):
        distal=mix(distal,PchipInterpolator(phalanx,curve)(y),ramp(a,b,x))
    depth=mix(palm,distal,ramp(.32,.578,y))
    thumb=ramp(-.373-.294*y,-.489-.294*y,x)*ramp(-.237,.159,y)
    tip=PchipInterpolator([-.14,-.02,.087,.211,.357,.511],
                          [.34,.381,.443,.481,.507,.488] if human else
                          [.267,.268,.303,.344,.362,.371])(y)
    if open_hand:
        z-=mix(depth,tip,thumb)
    else:
        # Preserve the volume of the thenar eminence and the distinct
        # metacarpal joints. Only the raised distal pads need straightening.
        if human:
            z-=.243-.13*ramp(-.513,.383,y)+.116*ramp(.697,1.261,y)
            projected=x+.047
            mound=ramp(-.314-.27*y,-.617-.21*y,projected)*ramp(-.39,.343,y)
            z-=.119*mound
            x-=.047*mound
        else:
            z-=.243-.187*ramp(-.513,.383,y)+.064*ramp(.674,1.19,y)
            z-=.176*thumb*ramp(-.17,.411,y)
    # Standardise the palm centres before aiming the index fingers.
    x+=(.069 if human else -.024)-.024*ramp(-.37,.28,y)
    if human:
        tri=tri[np.all(y[tri]>-1.169,axis=1)]
    wrist=ramp(-.42,-.879,y)
    a=(OPEN_BEND if open_hand else BEND)*wrist
    h=y-HINGE[1]
    d=z-HINGE[2]
    y[:]=HINGE[1]+h*np.cos(a)-d*np.sin(a)
    z[:]=HINGE[2]+d*np.cos(a)+h*np.sin(a)
    if open_hand:
        z[:]=np.where(z>-.026,-.026+.026*np.tanh((z+.026)*38.461538),z)
    curled=points if open_hand else articulate(points,human)
    if human:
        # Keep the little finger relaxed next to its neighbour.
        curled=mix(points,curled,.846)
        fingers=ramp(-.241,-.143,x)
        curled[:,1]-=.081*ramp(.347,.879,y)*fingers
        curled[:,2]+=.073*ramp(.331,.737,y)*fingers
        curled[:,0]-=.03*ramp(.673,.947,y)*ramp(.376,.543,x)
    return Shape(curled,tri,uv=points[:,:2],ambient=-points[:,2])
