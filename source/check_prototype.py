from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote,urlsplit
import subprocess,json
root=Path('valeria-site/prototype');errors=[];videos=set()
class Check(HTMLParser):
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  for attr in ['src','href','poster']:
   val=a.get(attr,'');u=urlsplit(val)
   if not val or u.scheme or val.startswith('#'):continue
   p=root/unquote(u.path)
   if not p.is_file():errors.append(f'{self.filename}: missing {val}')
   if p.suffix=='.mp4':videos.add(p)
for p in root.glob('*.html'):
 c=Check();c.filename=p.name;c.feed(p.read_text())
 if p.read_text().count('<h1>')!=1:errors.append(f'{p}: H1')
for p in sorted(videos):
 result=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_type,codec_name,pix_fmt,color_transfer','-of','json',str(p)],capture_output=True,text=True)
 if result.returncode or not json.loads(result.stdout).get('format',{}).get('duration'):errors.append(f'invalid video {p}')
 else:
  streams=json.loads(result.stdout)['streams']
  for stream in streams:
   if stream['codec_type']=='video' and (stream.get('codec_name')!='h264' or stream.get('pix_fmt')!='yuv420p' or stream.get('color_transfer') in ['arib-std-b67','smpte2084']):errors.append(f'browser-incompatible video {p}')
   if stream['codec_type']=='audio' and stream.get('codec_name')!='aac':errors.append(f'browser-incompatible audio {p}')
print(json.dumps({'pages':len(list(root.glob('*.html'))),'videos':len(videos),'errors':errors},ensure_ascii=False,indent=2))
raise SystemExit(bool(errors))
