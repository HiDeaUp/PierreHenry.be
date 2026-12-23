from pathlib import Path
import re
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json, xml.etree.ElementTree as ET
class Page(HTMLParser):
 def __init__(self):
  super().__init__();self.meta={};self.links=[];self.canonical=[];self.alts={};self.h1=0;self.schemas=[];self.script=False;self.lang=None
 def handle_starttag(self,t,a):
  d=dict(a)
  if t=='html':self.lang=d.get('lang')
  if t=='h1':self.h1+=1
  if t=='meta':self.meta[d.get('name',d.get('property'))]=d.get('content')
  if t=='link' and d.get('rel')=='canonical':self.canonical.append(d.get('href'))
  if t=='link' and d.get('hreflang'):self.alts[d['hreflang']]=d.get('href')
  if t=='a' and d.get('href'):self.links.append(d['href'])
  if t=='script' and d.get('type')=='application/ld+json':self.script=True
 def handle_endtag(self,t):
  if t=='script':self.script=False
 def handle_data(self,d):
  if self.script:self.schemas.append(json.loads(d))
base='https://www.pierrehenry.be/'
files=set()
for name in ['tools/generate-french-pages.py','tools/generate-service-pages.py']:
 pass
import runpy
fr=runpy.run_path('tools/generate-french-pages.py')['PAGES']
sv=runpy.run_path('tools/generate-service-pages.py')['PAGES']
files.update(s+'.html' for s in fr)
files.update(v[0]+'.html' for v in fr.values())
files.update(p['slug']+suffix+'.html' for p in sv for suffix in ['', '-fr'])
errors=[]
sitemap=[x.text for x in ET.parse('sitemap.xml').findall('{*}url/{*}loc')]
for file in sorted(files):
 p=Page();p.feed(Path(file).read_text())
 expected=base+('' if file=='index.html' else file)
 if p.canonical!=[expected]:errors.append((file,'canonical',p.canonical))
 if p.h1!=1 or not p.lang:errors.append((file,'heading/lang',p.h1,p.lang))
 for key in ['description','og:title','og:description','og:url','og:image','twitter:card','twitter:image']:
  if not p.meta.get(key):errors.append((file,'missing',key))
 if not p.schemas:errors.append((file,'schema'))
 if expected not in sitemap:errors.append((file,'sitemap'))
 for link in p.links:
  u=urlsplit(link)
  if not u.scheme and not u.netloc and u.path and not (Path(unquote(u.path))).exists():errors.append((file,'broken link',link))
 for lang,link in p.alts.items():
  if lang not in ['en','fr']:continue
  target=urlsplit(link).path.lstrip('/') or 'index.html'
  if not Path(target).exists():errors.append((file,'alternate missing',target));continue
  other=Page();other.feed(Path(target).read_text())
  if other.alts.get('en' if p.lang.startswith('en') else 'fr')!=expected:errors.append((file,'reciprocity',target,other.alts))
if len(sitemap)!=len(set(sitemap)):errors.append(('sitemap','duplicate'))
print('Checked',len(files),'pages;',len(sitemap),'sitemap URLs;',len(errors),'errors')
for e in errors:print(e)
if errors:raise SystemExit(1)
