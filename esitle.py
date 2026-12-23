"""Sayfadaki deals.json dosyasını denetleyip bu depoya alır. Kullanım: python3 esitle.py YENI_deals.json 2026-12-24T19:15:00+03:00"""
import json,re,sys
from datetime import datetime
new=json.load(open(sys.argv[1],encoding='utf-8'));old=json.load(open('deals.json',encoding='utf-8'));t=sys.argv[2];datetime.fromisoformat(t)
err=[];ids=[d.get('id') for d in new]
if len(set(ids))!=len(ids):err.append('tekrar eden id var')
if set(d['id'] for d in old)-set(ids):err.append('eski kayıtlar silinmiş: '+', '.join(set(d['id'] for d in old)-set(ids)))
for d in new:
    for k in 'id n c t p k h u src m'.split():
        if not isinstance(d.get(k),str) or not d[k]:err.append(f"{d.get('id')}: {k} eksik")
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,60}',d.get('id') or ''):err.append(f"{d.get('id')}: id geçersiz")
    if d.get('t') not in('free','cond','sale'):err.append(f"{d.get('id')}: t geçersiz")
    if not str(d.get('u')).startswith('https://'):err.append(f"{d.get('id')}: adres https değil")
    try:
        for k in 'se':
            if k in d and datetime.fromisoformat(d[k]).tzinfo is None:err.append(f"{d['id']}: {k} saat dilimi yok")
    except ValueError:err.append(f"{d['id']}: tarih geçersiz")
if err:sys.exit('Alınmadı:\n'+'\n'.join(err))
h=open('index.html',encoding='utf-8').read();h,n=re.subn(r"const CHECKED='[^']*'",f"const CHECKED='{t}'",h);assert n==1
open('index.html','w',encoding='utf-8').write(h);open('deals.json','w',encoding='utf-8').write("[\n"+",\n".join(json.dumps(d,ensure_ascii=False) for d in new)+"\n]\n")
print(len(new),'fırsat,',len(set(ids)-{d['id'] for d in old}),'yeni')
