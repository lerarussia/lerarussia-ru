"""Apply SEO without rebuilding editorial page bodies. Configure seo-config.json before launch."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
import html,json,re,struct,sys
ROOT=Path(__file__).resolve().parents[1]
CONFIG=Path(__file__).with_name('seo-config.json')
class Page(HTMLParser):
 def __init__(self):
  super().__init__();self.images=[];self.posters=[];self.links=[]
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if t=='img' and a.get('src'):self.images.append(a)
  if t=='video' and a.get('poster'):self.posters.append(a['poster'])
  if t=='a' and a.get('href'):self.links.append(a['href'])
def dimensions(path):
 b=path.read_bytes()
 if b[:8]==b'\x89PNG\r\n\x1a\n':return struct.unpack('>II',b[16:24])
 if b[:2]==b'\xff\xd8':
  i=2
  while i<len(b):
   if b[i]!=255:i+=1;continue
   while b[i]==255:i+=1
   marker=b[i];i+=1
   if marker in [0xD8,0xD9] or 0xD0<=marker<=0xD7:continue
   n=int.from_bytes(b[i:i+2],'big')
   if marker in [0xC0,0xC1,0xC2]:
    h,w=struct.unpack('>HH',b[i+3:i+7]);return w,h
   i+=n
 return None
def apply(root=None):
 root=Path(root) if root else ROOT/'prototype'
 cfg=json.loads(CONFIG.read_text());base=cfg['base_url'].strip().rstrip('/')
 if base:
  u=urlsplit(base)
  if u.scheme!='https' or not u.netloc or u.query or u.fragment:raise ValueError('base_url must be an HTTPS site URL')
  base+='/'
 live=bool(cfg['indexable'] and base)
 if cfg['indexable'] and not base:raise ValueError('Set base_url before enabling indexing')
 esc=lambda x:html.escape(str(x),quote=True)
 absurl=lambda path:urljoin(base,path) if base else None
 files=sorted(root.glob('*.html'))
 assert {p.name for p in files}==set(cfg['pages']), 'Update SEO configuration for added/removed pages'
 for p in files:
  s=p.read_text();title,desc=cfg['pages'][p.name];parsed=Page();parsed.feed(s)
  # Only metadata owned by this script is replaced.
  s=re.sub(r'<!-- SEO:BEGIN -->.*?<!-- SEO:END -->','',s,flags=re.S)
  s=re.sub(r'<title>.*?</title>','',s,flags=re.S)
  s=re.sub(r'<meta\b(?=[^>]*(?:name="(?:description|robots|twitter:[^"]+)"|property="og:[^"]+"))[^>]*>','',s)
  s=re.sub(r'<link\b(?=[^>]*rel="canonical")[^>]*>','',s)
  image=next((x['src'] for x in parsed.images),None) or next(iter(parsed.posters),None) or 'assets/portrait.jpg'
  if p.name in ['index.html','about.html','contacts.html','links.html','media.html']:image='assets/portrait.jpg'
  image=cfg.get('social_image') or image
  assert (root/image).exists(),image
  canonical=absurl('' if p.name=='index.html' else p.name)
  tags=['<title>'+esc(title)+'</title>',f'<meta name="description" content="{esc(desc)}">',f'<meta name="robots" content="{("index,follow,max-image-preview:large" if live else "noindex,follow")}">']
  props={'og:type':'website','og:locale':'ru_RU','og:site_name':'Валерия Титова / Valeria Titova','og:title':title,'og:description':desc}
  if canonical:props['og:url']=canonical
  if base:
   tags.append(f'<link rel="canonical" href="{esc(canonical)}">');props['og:image']=absurl(image);props['og:image:alt']=cfg.get('social_image_alt') or ('Валерия Титова' if image.endswith('portrait.jpg') else title.split(' — ')[0])
   size=dimensions(root/image)
   if size:props['og:image:width'],props['og:image:height']=size
  tags.extend(f'<meta property="{key}" content="{esc(value)}">' for key,value in props.items())
  twitter={'twitter:card':'summary_large_image','twitter:title':title,'twitter:description':desc}
  if base:twitter['twitter:image']=absurl(image);twitter['twitter:image:alt']=props['og:image:alt']
  tags.extend(f'<meta name="{key}" content="{esc(value)}">' for key,value in twitter.items())
  person={'@type':'Person','name':'Валерия Титова','alternateName':['Valeria Titova','ЭйАйЛера'],'jobTitle':'Художница','sameAs':['https://t.me/leraneuralpics','https://www.instagram.com/lerarussia/']}
  if base:person.update({'@id':base+'#artist','url':base,'image':absurl('assets/portrait.jpg')})
  webpage={'@type':('AboutPage' if p.name=='about.html' else 'ContactPage' if p.name=='contacts.html' else 'CollectionPage' if p.name in ['exhibitions.html','residencies.html','media.html','links.html'] else 'WebPage'),'name':title,'description':desc,'inLanguage':'ru','about':({'@id':base+'#artist'} if base else person)}
  graph=[person,webpage]
  if base:
   graph.append({'@type':'WebSite','@id':base+'#website','url':base,'name':'Валерия Титова','alternateName':'Valeria Titova','inLanguage':'ru','publisher':{'@id':base+'#artist'}})
   webpage.update({'@id':canonical+'#webpage','url':canonical,'isPartOf':{'@id':base+'#website'}})
   if p.name!='index.html':
    parent=('exhibitions.html','Выставки') if p.name.startswith('exhibition-') else ('residencies.html','Резиденции') if p.name.startswith('residence-') else None
    crumbs=[{'@type':'ListItem','position':1,'name':'Валерия Титова','item':base}]
    if parent:crumbs.append({'@type':'ListItem','position':2,'name':parent[1],'item':absurl(parent[0])})
    crumbs.append({'@type':'ListItem','position':len(crumbs)+1,'name':title.split(' — ')[0],'item':canonical})
    graph.append({'@type':'BreadcrumbList','@id':canonical+'#breadcrumbs','itemListElement':crumbs});webpage['breadcrumb']={'@id':canonical+'#breadcrumbs'}
  tags.append('<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False).replace('<','\\u003c')+'</script>')
  s=s.replace('</head>','<!-- SEO:BEGIN -->'+''.join(tags)+'<!-- SEO:END --></head>')
  # Explicit intrinsic sizes reduce layout shifts without changing the existing layout.
  def img(m):
   tag=m[0];attrs=dict(re.findall(r'([\w-]+)="([^"]*)"',tag));src=attrs.get('src')
   if not src or urlsplit(src).scheme or not (root/src).is_file():return tag
   size=dimensions(root/src)
   if size and 'width' not in attrs and 'height' not in attrs:tag=tag[:-1]+f' width="{size[0]}" height="{size[1]}">'
   if p.name=='index.html' and attrs.get('loading')=='eager' and 'fetchpriority' not in attrs:tag=tag[:-1]+' fetchpriority="high">'
   return tag
  s=re.sub(r'<img\b[^>]*>',img,s)
  p.write_text(s)
 # Crawling must remain allowed so robots can read the noindex on staging pages.
 robots='User-agent: *\nAllow: /\n'
 if base:robots+='\nSitemap: '+base+'sitemap.xml\n'
 (root/'robots.txt').write_text(robots)
 if base:
  xml='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('  <url><loc>'+esc(absurl('' if p.name=='index.html' else p.name))+'</loc></url>\n' for p in files)+'</urlset>\n'
  (root/'sitemap.xml').write_text(xml)
 elif (root/'sitemap.xml').exists():(root/'sitemap.xml').unlink()
 print(f'SEO applied: {len(files)} pages; indexing={live}; domain={base or "not configured"}')
if __name__=='__main__':apply(sys.argv[1] if len(sys.argv)>1 else None)
