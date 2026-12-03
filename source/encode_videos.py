from pathlib import Path
import subprocess,json,concurrent.futures
from fix_browser_videos import HDR_FILTER
root=Path('valeria-site/Валерия');out=Path('valeria-site/prototype/assets');vids=json.loads(Path('valeria-site/work/video-metadata.json').read_text())
ids=[0,13,15,19,21,23,24,25,26,27,29,33,37,41,42,44,45]
def encode(i):
 p=out/f'film-{i}.mp4'
 if p.exists():return
 streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(root/vids[i]['path'])]))['streams']
 video=next(x for x in streams if x['codec_type']=='video')
 filters='scale=1280:960:force_original_aspect_ratio=decrease:force_divisible_by=2'
 filters+=','+(HDR_FILTER if video.get('color_transfer') in ['arib-std-b67','smpte2084'] else 'format=yuv420p')
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(root/vids[i]['path']),'-map','0:v:0','-map','0:a:0?','-vf',filters,'-r','25','-c:v','libx264','-pix_fmt','yuv420p','-profile:v','high','-preset','veryfast','-crf','27','-threads','2','-c:a','aac','-b:a','96k','-movflags','+faststart',str(p)],check=True)
 print('ready',i,round(p.stat().st_size/1048576,1),'MB',flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as e:list(e.map(encode,ids))
