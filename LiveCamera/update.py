import json,re,urllib.request as u,datetime as dt,email.utils as eu,html,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
base=Path(__file__).parent
def read(url):
 with u.urlopen(u.Request(url,headers={'Cache-Control':'no-cache'}),timeout=18) as f:
  return f.read().decode('utf-8-sig'),f.headers.get('Last-Modified')
def highway():
 raw,date=read('https://ihighway.jp/datas/json/traffic.json')
 rows=json.loads(raw)['area07']['trafficInfo']['closed']
 return dict(time=eu.parsedate_to_datetime(date).isoformat(),rows=[[r['roadName'],i['title'],i.get('reason','')] for r in rows if re.search('米子|岡山|中国道|山陰|鳥取|山陽|松江',r['roadName']) for i in r['info']])
def news():
 raw,_=read('https://tori-bousai.jp/toripymail/')
 rows=re.findall(r'class="mail-date">([0-9: -]+)</div>.*?detail.php\?id=(\d+)".*?>(.*?)</a>',raw,re.S)
 if not rows:raise ValueError('layout')
 return [[d,k,html.unescape(re.sub('<.*?>','',s).strip())] for d,k,s in rows if re.search('通行|道路|規制|高速|鳥取道|米子道|国道',s)]
def rail():
 raw,_=read('https://trafficinfo.westjr.co.jp/api/v1/trafficinfo.json')
 d=json.loads(raw)
 rows=[]
 for area in d['areaTrafficInfos']:
  for day in area.get('dailyData') or []:
   for place in day.get('placeTrafficInfos') or []:
    for key in ['express','conventionalLine']:
     for line in place.get(key+'TrafficInfos') or []:
      if line['lineName'] not in ['伯備線','やくも']:continue
      for a in line.get(key+'TrafficInfoDetails') or []:
       seg='、'.join(s['startStation']+'〜'+s['endStation'] for s in a.get('sections') or [] if s.get('startStation') and s.get('endStation'))
       r=[day['date'],line['lineName'],a['conditionName'],seg,a.get('cause') or '',a['publicationDate']]
       if r not in rows:rows.append(r)
 return dict(time=d['createdAt'],rows=sorted(rows,reverse=True))
def snow():
 raw,_=read('https://road-camera.pref.okayama.jp/stations_internal.json')
 return [[i['short_name'],i['snow'],i['data_time']] for i in json.loads(raw) if i['id'] in ('po01','po02','po05','po09') and not i.get('suspended') and i.get('snow') is not None]

if __name__=='__main__':
 data={}
 with ThreadPoolExecutor(4) as ex:
  for key,f in [('highway',ex.submit(highway)),('news',ex.submit(news)),('rail',ex.submit(rail)),('snow',ex.submit(snow))]:
   try:data[key]=f.result()
   except Exception as err:print(key,err)
 data['checked']=dt.datetime.now(dt.timezone.utc).isoformat()
 dest=base/'status.json'
 tmp=dest.with_suffix('.tmp')
 tmp.write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
 os.replace(tmp,dest)
 if len(data)<5: print('::warning::一部取得失敗')
