"""Convert unsupported site encodes to 8-bit H.264/SDR; preserve the archived originals."""
from pathlib import Path
import subprocess,json,concurrent.futures
ROOT=Path(__file__).resolve().parents[1]
HDR_FILTER='zscale=t=linear:npl=100,format=gbrpf32le,tonemap=mobius:desat=0,zscale=p=bt709:t=bt709:m=bt709:r=tv,format=yuv420p'
def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
def repair(p):
 data=probe(p);v=next(s for s in data['streams'] if s['codec_type']=='video')
 if v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v.get('color_transfer') not in ['arib-std-b67','smpte2084']:return
 tmp=p.with_name(p.stem+'.browser-tmp.mp4')
 vf=HDR_FILTER if v.get('color_transfer') in ['arib-std-b67','smpte2084'] else 'format=yuv420p'
 try:
  subprocess.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(p),'-map','0:v:0','-map','0:a:0?','-vf',vf,'-c:v','libx264','-preset','fast','-crf','20','-profile:v','high','-pix_fmt','yuv420p','-threads','2','-c:a','aac','-b:a','128k','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-map_metadata','-1','-movflags','+faststart',str(tmp)],check=True)
  result=probe(tmp);rv=next(s for s in result['streams'] if s['codec_type']=='video')
  assert rv['pix_fmt']=='yuv420p' and rv['profile']=='High'
  assert abs(float(result['format']['duration'])-float(data['format']['duration']))<0.2
  subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(tmp),'-f','null','-'],check=True)
  tmp.replace(p);print('Fixed and decoded:',p.name,flush=True)
 finally:
  if tmp.exists():tmp.unlink()
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(repair,sorted((ROOT/'prototype/assets').glob('film-*.mp4'))))
