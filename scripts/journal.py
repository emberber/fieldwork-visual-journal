#!/usr/bin/env python3
"""Local-only photographic journal renderer. No network calls."""
import argparse, json, math, os, sys, time, tempfile, struct, warnings
from pathlib import Path
from PIL import Image, ImageOps, ImageFilter, ImageDraw, GifImagePlugin
Image.MAX_IMAGE_PIXELS = 50_000_000
warnings.simplefilter('error', Image.DecompressionBombWarning)
EXT={'.jpg','.jpeg','.png','.webp'}
BG='#eee9e1'

def read_image(path, size):
    with Image.open(path) as src:
        if getattr(src,'n_frames',1)!=1: raise ValueError('Animated inputs are not supported')
        src.draft('RGB',size)
        im=ImageOps.exif_transpose(src).convert('RGB')
        im.thumbnail(size,Image.Resampling.LANCZOS)
        return im.copy()

def validate_plan(plan,count):
    seen=[]
    if not isinstance(plan,list) or not plan: raise ValueError('Plan must be a nonempty list of slides')
    for slide in plan:
        if not isinstance(slide,list) or not 1<=len(slide)<=2: raise ValueError('Use one or two photos per slide')
        for item in slide:
            if not isinstance(item,dict) or type(item.get('id')) is not int or not 1<=item['id']<=count: raise ValueError('Invalid image id')
            seen.append(item['id'])
            box=item.get('crop')
            if box is not None:
                if len(box)!=4 or not all(type(v) in (int,float) and math.isfinite(v) for v in box) or not (0<=box[0]<box[2]<=1 and 0<=box[1]<box[3]<=1): raise ValueError('Crop must be normalized [left,top,right,bottom]')
    if sorted(seen)!=list(range(1,count+1)): raise ValueError('Every photo must occur exactly once; no omissions or duplicates')

def auto_plan(images):
    plan=[];i=0
    while i<len(images):
        group=[{'id':i+1}]
        if images[i].height>images[i].width and i+1<len(images) and images[i+1].height>images[i+1].width:
            group.append({'id':i+2});i+=1
        plan.append(group);i+=1
    return plan

def render(images,group,width,height):
    canvas=Image.new('RGB',(width,height),BG)
    margin=max(12,width//40);gap=max(8,width//80)
    slots=len(group);sw=(width-2*margin-gap*(slots-1))//slots;sh=height-2*margin-20
    for col,item in enumerate(group):
        im=images[item['id']-1]
        if item.get('crop'):
            l,t,r,b=item['crop'];im=im.crop((round(l*im.width),round(t*im.height),round(r*im.width),round(b*im.height)))
        x=margin+col*(sw+gap);y=margin
        # The only automatic crop is a blurred decorative backdrop. Foreground stays complete.
        if slots==1:
            back=ImageOps.fit(im,(sw,sh)).filter(ImageFilter.GaussianBlur(20))
            canvas.paste(Image.blend(back,Image.new('RGB',back.size,BG),.72),(x,y))
        thumb=ImageOps.contain(im,(sw,sh),Image.Resampling.LANCZOS)
        canvas.paste(thumb,(x+(sw-thumb.width)//2,y+(sh-thumb.height)//2))
    return canvas

def encode(frames,path,colors,deadline):
    # Stream independent local palettes; never retain the animation's frames in RAM.
    with open(path,'wb') as f:
        first=True;count=0
        for rgb,duration in frames:
            if time.monotonic()>deadline: raise TimeoutError('Render time budget exceeded')
            q=rgb.quantize(colors=colors,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
            if first:
                header,_=GifImagePlugin.getheader(q,info={'loop':0})
                for block in header:f.write(block)
                first=False
            for block in GifImagePlugin.getdata(q,duration=duration,disposal=1,include_color_table=True):f.write(block)
            count+=1
        f.write(b';')
    return count

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('input',type=Path);ap.add_argument('output',type=Path)
    ap.add_argument('--plan',type=Path);ap.add_argument('--width',type=int,default=640)
    ap.add_argument('--ratio',choices=['16:9','16:10','4:3'],default='16:9')
    ap.add_argument('--target-mb',type=float,default=10)
    ap.add_argument('--seconds',type=int,default=240)
    ap.add_argument('--inspect',action='store_true',help='Produce numbered contact sheet and editable plan only')
    args=ap.parse_args();start=time.monotonic();deadline=start+args.seconds
    if not 320<=args.width<=1280 or not 5<=args.seconds<=280 or not math.isfinite(args.target_mb) or args.target_mb<=0:ap.error('Invalid size, budget, or time limit')
    files=sorted(p for p in args.input.iterdir() if p.suffix.lower() in EXT and p.is_file() and not p.is_symlink())
    if not 1<=len(files)<=100:ap.error('Provide 1–100 supported still images')
    if args.output.exists() and any(args.output.iterdir()):ap.error('Output must be new or empty; existing files are never overwritten')
    args.output.mkdir(parents=True,exist_ok=True)
    images=[]
    for i,p in enumerate(files):
        try:images.append(read_image(p,(min(1280,max(640,args.width)),min(1280,max(640,args.width)))))
        except Exception:raise ValueError('Unable to safely decode image number '+str(i+1)) from None
        if time.monotonic()>deadline:raise TimeoutError('Input decoding time budget exceeded')
    plan=json.loads(args.plan.read_text(encoding='utf-8')) if args.plan else auto_plan(images)
    validate_plan(plan,len(images))
    (args.output/'plan.json').write_text(json.dumps(plan,indent=2),encoding='utf-8')
    # IDs only: never write original filenames, absolute paths, EXIF or GPS.
    contact=Image.new('RGB',(800,math.ceil(len(images)/5)*150),BG)
    for i,im in enumerate(images):
        t=ImageOps.contain(im,(152,124));x=(i%5)*160;y=(i//5)*150
        contact.paste(t,(x+(160-t.width)//2,y));ImageDraw.Draw(contact).text((x+5,y+128),str(i+1),fill='#514b43')
    contact.save(args.output/'contact-sheet.jpg',quality=85)
    if args.inspect:return
    numerator,denominator=map(int,args.ratio.split(':'))
    attempts=[];best=None
    with tempfile.TemporaryDirectory(prefix='fieldwork-') as temp:
        for width,colors,steps in [(args.width,128,2),(min(args.width,560),96,1),(min(args.width,480),64,1)]:
            if time.monotonic()>deadline-5:break
            height=round(width*denominator/numerator)
            def frames():
                for i,g in enumerate(plan):
                    current=render(images,g,width,height)
                    yield current,3200 if len(g)==2 else 2600
                    following=render(images,plan[(i+1)%len(plan)],width,height)
                    if len(plan)>1:
                        for j in range(steps):yield Image.blend(current,following,(j+1)/(steps+1)),100
            dest=Path(temp)/('try'+str(len(attempts))+'.gif')
            try:nframes=encode(frames(),dest,colors,deadline)
            except TimeoutError:
                if best:break
                raise
            size=dest.stat().st_size
            attempts.append({'width':width,'colors':colors,'transition_frames':steps,'bytes':size})
            if best is None or size<best[0]:best=(size,dest,width,height,nframes)
            if size<=args.target_mb*1_000_000:break
        if best is None:raise TimeoutError('No complete render within budget')
        size,dest,width,height,nframes=best
        import shutil
        shutil.copyfile(dest,args.output/'fieldwork-journal.gif')
    preview=Image.new('RGB',(640,math.ceil(len(plan)/2)*round(320*denominator/numerator)),BG)
    ph=round(320*denominator/numerator)
    for i,g in enumerate(plan):preview.paste(render(images,g,320,ph),((i%2)*320,(i//2)*ph))
    preview.save(args.output/'preview.jpg',quality=88)
    report={'photos':len(images),'slides':len(plan),'frames':nframes,'width':width,'height':height,'bytes':size,'target_met':size<=args.target_mb*1_000_000,'elapsed_seconds':round(time.monotonic()-start,2),'attempts':attempts,'privacy':'Metadata removed; visible identities and text are NOT anonymized.'}
    (args.output/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report))

if __name__=='__main__':
    if '--_worker' not in sys.argv:
        import subprocess
        try:
            result=subprocess.run([sys.executable,__file__,*sys.argv[1:],'--_worker'],timeout=280)
            sys.exit(result.returncode)
        except subprocess.TimeoutExpired:
            print('Stopped: 280-second wall-clock limit reached. Partial outputs may remain.',file=sys.stderr)
            sys.exit(1)
    sys.argv.remove('--_worker')
    try:main()
    except Exception as e:
        print('Stopped: '+str(e),file=sys.stderr);sys.exit(1)
