"""Yeni fırsatları Telegram kanalına gönderir. Gizli bilgiler GitHub Secrets'tan okunur, dosyaya yazılmaz."""
import json,os,sys,html,urllib.request
from datetime import datetime,timedelta,timezone
TR=timezone(timedelta(hours=3));DRY='--dene' in sys.argv;MAX=3
now=datetime.now(TR);deals=json.load(open('deals.json',encoding='utf-8'))
try:sent=set(json.load(open('gonderilen.json',encoding='utf-8')))
except FileNotFoundError:sent=set()
when=lambda x:datetime.fromisoformat(x)
AY='Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık'.split()
EMOJI={'Oyun':'🎮','Yemek':'🍔','Market':'🛒','Makyaj ve bakım':'💄','Kurs ve kitap':'📚','Program':'💻','Sinema':'🎬','Müze':'🏛️','Etkinlik':'🎤','Dizi ve film':'📺','Müzik':'🎧'}
def emoji(d):return '☕' if 'kahve' in d['n'].lower() and d['c']=='Yemek' else EMOJI.get(d['c'],'🎁')
def live(d):
    if 's' in d and when(d['s'])>now:return False
    if 'e' in d and when(d['e'])<now+timedelta(hours=1):return False
    return (d.get('a') or (d.get('s','')[:10] if d['id'].startswith('epic-') else ''))>=(now-timedelta(days=2)).strftime('%Y-%m-%d') and 'gizemli oyunu' not in d['n']
def text(d):
    e=html.escape;L=[f"{emoji(d)} <b>{e(d['n'])}</b>",f"{'🎁' if d['t']=='free' else '🏷️'} <b>{e(d['p'])}</b>",f"📍 {e(d['m'])}",'',e(d['k'])]
    if d.get('g'):L.append(f"🔑 Gereken: {e(d['g'])}")
    if 'e' in d:
        t=when(d['e']);L+=['',f"{'🗓️' if d['c']=='Etkinlik' else '⏰ Son:'} {t.day} {AY[t.month-1]} {t:%H.%M}"]
    return '\n'.join(L)
# Önce günlük Epic oyunu, sonra farklı kategorilerden: bedava olan ve erken biten öne geçer
aday=sorted((d for d in deals if live(d) and d['id'] not in sent),key=lambda d:(not d['id'].startswith('epic-gizemli'),{'free':0,'cond':1,'sale':2}[d['t']],d.get('e','9')))
new=[];kat=set()
for d in aday:
    if len(new)<MAX and d['c'] not in kat:new.append(d);kat.add(d['c'])
bot=os.environ.get('BOT_ADI','')
def api(m,**b):
    q=urllib.request.Request(f"https://api.telegram.org/bot{os.environ['BOT_TOKEN'].strip()}/{m}",json.dumps(b).encode(),{'Content-Type':'application/json'})
    try:return json.load(urllib.request.urlopen(q,timeout=30))['result']
    except urllib.error.HTTPError as x:sys.exit(f"Telegram reddetti, {m} ({x.code}): {json.load(x).get('description')}")
if not DRY:
    if not os.environ.get('BOT_TOKEN'):sys.exit('BOT_TOKEN gizli bilgisi girilmemiş')
    me=api('getMe');u=api('getChatMember',chat_id=os.environ['KANAL'],user_id=me['id'])
    print('Bot:',me['username'],'| kanaldaki rolü:',u['status'],'| yazabilir:',u.get('can_post_messages'))
    if me['username'].lower()!=bot.lower():print('UYARI: BOT_ADI ile token farklı botlara ait')
    if not u.get('can_post_messages'):sys.exit('Bot kanalda yazma izinli yönetici değil')
for d in new:
    k=[{'text':'👉 Fırsata git','url':d['u']}]
    if bot:k.append({'text':'📱 Uygulamada aç','url':f"https://t.me/{bot}?startapp={d['id']}"})
    body={'chat_id':os.environ.get('KANAL','@kanal'),'text':text(d),'parse_mode':'HTML','link_preview_options':{'is_disabled':True},'reply_markup':{'inline_keyboard':[k]}}
    if DRY:print(json.dumps(body,ensure_ascii=False,indent=1));continue
    api('sendMessage',**body)
    sent.add(d['id']);json.dump(sorted(sent),open('gonderilen.json','w',encoding='utf-8'))
print(len(new),'fırsat',"denendi" if DRY else 'gönderildi')
