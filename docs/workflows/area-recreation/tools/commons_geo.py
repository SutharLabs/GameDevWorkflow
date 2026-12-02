import json, urllib.request, urllib.parse, urllib.error, re, html, time, sys
UA={"User-Agent":"AamchiMumbaiGame-reference-scout/1.0 (local research; solo developer)"}
def api(**p):
    p.update(format="json")
    u="https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(p)
    for attempt in range(6):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60))
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            w=float(e.headers.get("Retry-After") or 60); print("429, waiting",w,file=sys.stderr,flush=True); time.sleep(min(w,180))
    raise SystemExit("rate limited")
pts={"BEST stop":(19.05491,72.82935),"Nagrana F":(19.05468,72.82780),"Waroda A":(19.054694,72.8260536)}
seen={}
for name,(lat,lon) in pts.items():
    r=api(action="query",list="geosearch",gscoord=f"{lat}|{lon}",gsradius=400,gslimit=100,gsnamespace=6)
    for g in r["query"]["geosearch"]:
        seen.setdefault(g["title"],(g["dist"],name,g["lat"],g["lon"]))
    time.sleep(3)
titles=list(seen); out=[]
for i in range(0,len(titles),40):
    r=api(action="query",titles="|".join(titles[i:i+40]),prop="imageinfo",iiprop="extmetadata|size|url",iiurlwidth=1600)
    time.sleep(3)
    for p in r["query"]["pages"].values():
        ii=p.get("imageinfo",[{}])[0]; m=ii.get("extmetadata",{})
        lic=m.get("LicenseShortName",{}).get("value","?")
        date=re.sub("<[^>]+>","",m.get("DateTimeOriginal",{}).get("value",""))[:20]
        art=html.unescape(re.sub("<[^>]+>","",m.get("Artist",{}).get("value","")))[:50]
        desc=html.unescape(re.sub("<[^>]+>","",m.get("ImageDescription",{}).get("value","")))[:140].replace("\n"," ")
        d,near,la,lo=seen[p["title"]]
        l=lic.lower()
        keep=("cc0" in l or "public domain" in l or l.startswith("pd") or (l.startswith("cc by") and not any(x in l for x in ("sa","nc","nd"))))
        out.append(dict(keep=keep,dist=round(d),near=near,lat=la,lon=lo,title=p["title"],license=lic,w=ii.get("width"),h=ii.get("height"),date=date,artist=art,desc=desc,thumb=ii.get("thumburl"),page=ii.get("descriptionurl")))
out.sort(key=lambda x:x["dist"])
json.dump(out,open(sys.argv[1],"w",encoding="utf-8"),indent=1,ensure_ascii=False)
for o in out: print(("KEEP " if o["keep"] else "drop ")+f'{o["dist"]:5}m [{o["near"]}] {o["title"][5:85]} | {o["license"]} | {o["w"]}x{o["h"]} | {o["date"]} | {o["artist"]} | {o["desc"][:90]}')
