"""Uygulama düğmeli tanıtım mesajını kanala bir kez gönderir. Yalnızca elle başlatılır."""
import json,os,sys,urllib.request
b={'chat_id':os.environ.get('KANAL','@kanal'),'parse_mode':'HTML','link_preview_options':{'is_disabled':True},
'text':"🎁 <b>Bugün Bedava uygulaması ve X hesabımız</b>\n\n📱 Tüm fırsatlar uygulamada. Ara, kaydet, bitmeden hatırlatma ekle. İndirmene gerek yok, aşağıdaki düğmeye dokun.\n\n🐦 Artık X'teyiz, orada da takip et:\nhttps://x.com/bugunbedavatr",
'reply_markup':{'inline_keyboard':[[{'text':'📱 Uygulamayı aç','url':f"https://t.me/{os.environ.get('BOT_ADI','')}?startapp"}]]}}
if '--dene' in sys.argv:print(json.dumps(b,ensure_ascii=False,indent=1));sys.exit()
q=urllib.request.Request(f"https://api.telegram.org/bot{os.environ['BOT_TOKEN'].strip()}/sendMessage",json.dumps(b).encode(),{'Content-Type':'application/json'})
try:print('Gönderildi, mesaj no:',json.load(urllib.request.urlopen(q,timeout=30))['result']['message_id'])
except urllib.error.HTTPError as x:sys.exit(f"Telegram reddetti ({x.code}): {json.load(x).get('description')}")
