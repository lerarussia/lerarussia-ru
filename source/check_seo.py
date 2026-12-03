"""Validate page metadata, structured data and local links after SEO changes."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json,re,sys
ROOT=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'prototype'
class Page(HTMLParser):
 def __init__(self):
  super().__init__();self.tags=[];self.ids=[];self.h1=0
 def handle_starttag(self,t,a):
  a=dict(a);self.tags.append((t,a))
  if 'id' in a:self.ids.append(a['id'])
  if t=='h1':self.h1+=1
errors=[];titles=[];descriptions=[];pages={}
for f in ROOT.glob('*.html'):
 p=Page();s=f.read_text();p.feed(s);pages[f.name]=p
 if p.h1!=1:errors.append(f'{f.name}: expected one h1')
 if len(p.ids)!=len(set(p.ids)):errors.append(f'{f.name}: duplicate IDs')
 ts=re.findall(r'<title>(.*?)</title>',s,re.S)
 ds=[a.get('content') for t,a in p.tags if t=='meta' and a.get('name')=='description']
 if len(ts)!=1 or not ts[0]:errors.append(f'{f.name}: title')
 if len(ds)!=1 or not ds[0]:errors.append(f'{f.name}: description')
 titles.extend(ts);descriptions.extend(ds)
 for key in ['og:title','og:description','og:type','og:locale']:
  if len([a for t,a in p.tags if t=='meta' and a.get('property')==key])!=1:errors.append(f'{f.name}: {key}')
 schemas=re.findall(r'<script type="application/ld\+json">(.*?)</script>',s,re.S)
 if len(schemas)!=1:errors.append(f'{f.name}: structured data')
 for schema in schemas:json.loads(schema)
 for t,a in p.tags:
  if t=='img' and a.get('src') and not a.get('alt') and a.get('role')!='presentation':errors.append(f'{f.name}: content image missing alt')
  for key in (['href'] if t in ['a','link'] else ['src'] if t in ['img','source','script'] else ['poster'] if t=='video' else []):
   u=urlsplit(a.get(key,''))
   if u.scheme or u.netloc or not (u.path or u.fragment):continue
   target=f.parent/unquote(u.path) if u.path else f
   if not target.exists():errors.append(f'{f.name}: broken local {key} {a.get(key)}')
   elif u.fragment and target.suffix=='.html':
    text=target.read_text()
    if f'id="{unquote(u.fragment)}"' not in text:errors.append(f'{f.name}: missing anchor {a.get(key)}')
if len(titles)!=len(set(titles)):errors.append('Duplicate titles')
if len(descriptions)!=len(set(descriptions)):errors.append('Duplicate descriptions')
# Every public page must be reachable through internal links from home.
seen=set();queue=['index.html']
while queue:
 name=queue.pop()
 if name in seen:continue
 seen.add(name)
 for t,a in pages[name].tags:
  u=urlsplit(a.get('href',''))
  if t=='a' and not u.scheme and u.path in pages:queue.append(u.path)
# Link-in-bio page is deliberately an entry point from social networks.
orphans=set(pages)-seen-{'links.html'}
if orphans:errors.append('Unreachable pages: '+', '.join(sorted(orphans)))
if errors:
 print('\n'.join(errors));raise SystemExit(1)
print(f'PASS: {len(pages)} pages; unique titles and descriptions; metadata, JSON-LD, h1, image alt, local links, anchors and internal discovery.')
