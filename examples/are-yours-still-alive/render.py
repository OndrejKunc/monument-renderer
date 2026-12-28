"""Render the first-contact film's 3D scenes, without the song or captions."""
import argparse
from contextlib import contextmanager
from itertools import groupby
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0,str(Path(__file__).resolve().parent/'src'))
from stage import ROOT,FPS,setup
from film import END,edit,projector
from monument.output import write

SHOTS=edit()
TAKES={q.name:q for q in SHOTS}
MACRO={'yes':4.29,'pupil':4.29}

def shot_at(index):
    if not 0<=index<END:
        raise ValueError(f'Frame {index} is outside 0..{END-1}')
    return next(q for q in SHOTS if q.first<=index<q.last)


@contextmanager
def lens(unit,width,height,shadow):
    if unit=='black':
        yield None
        return
    if unit=='vesper':
        from vesper_optics import city_camera
        camera=city_camera(width,height,shadow)
    else:
        camera=projector(unit,width,height,shadow)
    with camera as view:
        view.set_iris(max(width,height)>=1920)
        yield view


def images(frames,size,shadow,samples):
    """Reuse the device for a stage and keep geometry across a continuous move."""
    setup()
    w,h=size
    for unit,takes in groupby(frames,key=lambda i:shot_at(i).unit):
        with lens(unit,w,h,shadow) as view:
            previous=None
            for shot,indices in groupby(takes,key=shot_at):
                spp=samples or shot.spp
                print(f'{shot.name:15s} {unit:8s} {spp} spp',flush=True)
                if view is not None:
                    builder=shot.department().BUILD[shot.rig]
                    if previous is not builder:
                        view.use(builder())
                        previous=builder
                for index in indices:
                    if view is None:
                        frame=np.zeros((h,w,4),'u1')
                        frame[:,:,3]=255
                    else:
                        def shutter(tau):
                            state=shot.state(index,view.aspect,tau)
                            if shot.name in MACRO:
                                state.aperture*=MACRO[shot.name]
                            return state
                        frame=view.expose(shutter,spp)
                    yield index,frame


def gallery(files,dest):
    with Image.open(files[0]) as im:
        w=min(400,im.width)
        h=round(w*im.height/im.width)
    cols=min(3,len(files))
    board=Image.new('RGB',(w*cols,(h+24)*((len(files)+cols-1)//cols)),'#080e16')
    ink=ImageDraw.Draw(board)
    for i,path in enumerate(sorted(files)):
        x,y=i%cols*w,i//cols*(h+24)
        with Image.open(path) as frame:
            board.paste(frame.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        ink.text((x+10,y+h+5),path.stem.replace('-','  '),fill='#b5d5e6')
    board.save(dest)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--list',action='store_true',help='show the cut list without a GPU')
    mode.add_argument('--frames',type=int,nargs='+',help='absolute frame numbers')
    mode.add_argument('--shot',choices=list(TAKES),help='middle still or a single-shot movie')
    mode.add_argument('--gallery',action='store_true',help='one view of every set and camera')
    mode.add_argument('--range',dest='interval',type=int,nargs=2,metavar=('START','STOP'),help='inclusive start, exclusive stop')
    parser.add_argument('--movie',action='store_true',help='encode a silent MP4 using FFmpeg')
    parser.add_argument('--size',type=int,nargs=2,default=(640,360),metavar=('WIDTH','HEIGHT'))
    parser.add_argument('--shadow',type=int,default=1280)
    parser.add_argument('--samples',type=int,default=2,help='shutter samples per frame, 0 for production counts')
    parser.add_argument('--out',type=Path,default=ROOT/'out')
    args=parser.parse_args()
    if args.list:
        for q in SHOTS:
            print(f'{q.first:04d}..{q.last-1:04d}  {q.name:14s} {q.unit:9s} {q.description}')
        return
    if args.samples<0 or min(*args.size,args.shadow)<1:
        parser.error('Positive dimensions and non-negative sample count required')
    if args.movie and (args.frames or args.gallery or any(d%2 for d in args.size)):
        parser.error('Choose an even-sized --shot or --range for video')
    if args.interval:
        a,b=args.interval
    else:
        q=TAKES[args.shot or 'reply']
        a,b=q.first,q.last
    if not 0<=a<b<=END:
        parser.error(f'Expected 0 <= START < STOP <= {END}')
    w,h=args.size
    output=args.out/f'{w}x{h}'
    if args.movie:
        stream=images(range(a,b),args.size,args.shadow,args.samples)
        path=output/f'{a:04d}-{b-1:04d}.mp4'
        print(write(path,(rgb for _,rgb in stream),size=(w,h),fps=FPS,count=b-a))
        return
    if args.gallery:
        frames=[(q.first+q.last)//2 for q in SHOTS if q.unit!='black']
    elif args.interval:
        frames=range(a,b)
    else:
        frames=args.frames or [(a+b)//2]
    if min(frames)<0 or max(frames)>=END:
        parser.error(f'Frame must be in 0..{END-1}')
    order=sorted(set(frames),key=lambda i:(shot_at(i).unit,i))
    files=[]
    for i,image in images(order,args.size,args.shadow,args.samples):
        path=output/f'{i:04d}-{shot_at(i).name}.png'
        files.append(write(path,[image],size=(w,h),fps=FPS,count=1))
        print(path,flush=True)
    if 1<len(files)<=len(SHOTS):
        gallery(files,output/'frames.png')

if __name__=='__main__':
    main()
