import json, urllib.request, urllib.parse, urllib.error, time, sys, os, re, html
UA={"User-Agent":"AamchiMumbaiGame-reference-scout/1.0 (local research; solo developer)"}
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
files=[("ref01-st-peters-2018","File:St Peter’s Church.jpg","study"),
("ref02-birdseye-a-2018","File:Bandra, a bird's eye view.jpg","study"),
("ref03-birdseye-b-2018","File:Bandra, Bombay 400050 in 2018.jpg","study"),
("ref04-birdseye-c-2018","File:Mumbai, 2018 (Bandra).jpg","study"),
("ref05-birdseye-d-2018","File:Bandra in Bombay, 2018.jpg","study"),
("ref06-chapel-road-2006","File:Bandra old house.jpg","typology"),
("ref07-chapel-road-2006b","File:Old house bandra 2.jpg","typology"),
("ref08-hill-road-shops-2011","File:Local Christmas sweets shopping at Hill road in bandra.(Sat 24-11-2011).JPG","typology"),
("ref09-hill-road-ferns-mansion","File:FERNS MANSION at Hill Road in Bandra.jpg","typology"),
("ref10-hill-road-coconut","File:\" Leaning Coconut tree of Hill Road\" in Bandra in Mumbai.jpg","typology")]
def get(u,binary=False):
    for a in range(8):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90); d=r.read()
            return d if binary else json.loads(d)
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            w=float(e.headers.get("Retry-After") or 60); print("429 wait",w,flush=True); time.sleep(min(w,180))
    raise SystemExit("rate limited "+u)
manifest=[]
for slug,title,use in files:
    q="https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(dict(action="query",titles=title,prop="imageinfo",iiprop="extmetadata|url|size",iiurlwidth=1600,format="json"))
    p=list(get(q)["query"]["pages"].values())[0]; ii=p["imageinfo"][0]; m=ii["extmetadata"]
    clean=lambda k: html.unescape(re.sub("<[^>]+>","",m.get(k,{}).get("value",""))).strip()
    rec=dict(id=slug,title=title,use=use,license=clean("LicenseShortName"),artist=clean("Artist"),date=clean("DateTimeOriginal")[:19],page=ii["descriptionurl"],desc=clean("ImageDescription")[:240],gps=(clean("GPSLatitude"),clean("GPSLongitude")),file=slug+".jpg")
    path=os.path.join(out,slug+".jpg")
    if not os.path.exists(path):
        open(path,"wb").write(get(ii["thumburl"],True)); time.sleep(4)
    manifest.append(rec); print("OK",slug,rec["license"],rec["date"],rec["gps"],flush=True)
json.dump(manifest,open(os.path.join(out,"manifest.json"),"w",encoding="utf-8"),indent=1,ensure_ascii=False)
