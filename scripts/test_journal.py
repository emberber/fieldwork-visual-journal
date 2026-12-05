import json, subprocess, sys, tempfile, time
from pathlib import Path
from PIL import Image, ImageDraw
from journal import validate_plan

def main():
 with tempfile.TemporaryDirectory() as tmp:
  root=Path(tmp);src=root/'photos';src.mkdir()
  for i in range(100):
   w,h=(480,720) if i%3 else (960,640)
   im=Image.effect_noise((w,h),45).convert('RGB');d=ImageDraw.Draw(im)
   d.rectangle((w//5,h//5,4*w//5,4*h//5),fill=(i*37%256,i*59%256,i*83%256));d.text((w//3,h//3),str(i+1),fill='white')
   exif=Image.Exif();exif[315]='PRIVATE TEST AUTHOR';im.save(src/f'{i:03}.jpg',exif=exif)
  start=time.monotonic()
  result=subprocess.run([sys.executable,str(Path(__file__).with_name('journal.py')),str(src),str(root/'out')],capture_output=True,text=True,timeout=280)
  assert result.returncode==0,result.stderr
  report=json.loads(result.stdout);assert report['photos']==100
  plan=json.loads((root/'out'/'plan.json').read_text());validate_plan(plan,100)
  with Image.open(root/'out'/'fieldwork-journal.gif') as gif:
   assert gif.info['loop']==0
   assert gif.n_frames==report['frames']
   for i in range(gif.n_frames):gif.seek(i);gif.convert('RGB').load()
  for name in ['preview.jpg','contact-sheet.jpg']:
   with Image.open(root/'out'/name) as im:assert len(im.getexif())==0
  for f in (root/'out').iterdir():assert b'PRIVATE TEST AUTHOR' not in f.read_bytes()
  try:validate_plan([[{'id':1}],[{'id':1}]],2)
  except ValueError:pass
  else:raise AssertionError('duplicate IDs accepted')
  try:validate_plan([[{'id':1,'crop':[0,0,2,1]}]],1)
  except ValueError:pass
  else:raise AssertionError('invalid crop accepted')
  again=subprocess.run([sys.executable,str(Path(__file__).with_name('journal.py')),str(src),str(root/'out')],capture_output=True,timeout=10)
  assert again.returncode!=0
  report['test_wall_seconds']=round(time.monotonic()-start,2)
  print(json.dumps(report))
if __name__=='__main__':main()
