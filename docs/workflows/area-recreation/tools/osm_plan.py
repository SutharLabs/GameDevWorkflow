import xml.etree.ElementTree as ET, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
ROOT = r"C:\Suresh\Software\Aamchi-Mumbai-Game"
OSM = ROOT + r"\assets\maps\reference\bandra-ranwar-modern-osm-2026-11-20\bandra-ranwar-modern.osm"
OUT = ROOT + r"\docs\workflows\evidence\hill-road\reference\osm-plan.png"
O=(72.8260536,19.0546940); E=105220.0; N=111320.0; A=(0.99347,0.11401)
CX, CZ, H = 25.0, -250.0, 150.0; W = H*16/9
def proj(lon, lat):
    e=(lon-O[0])*E; n=(lat-O[1])*N
    x=e*A[1]-n*A[0]; z=-(e*A[0]+n*A[1])
    return -(z-CZ), -(x-CX)          # same as the capture "plan" camera: right = -Z, up = -X
def eng(x,z): return -(z-CZ), -(x-CX)
t=ET.parse(OSM).getroot()
nodes={n.get("id"):(float(n.get("lon")),float(n.get("lat"))) for n in t.iter("node")}
fig=plt.figure(figsize=(16,9),dpi=100); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(-W/2,W/2); ax.set_ylim(-H/2,H/2); ax.set_aspect("equal"); ax.axis("off")
fig.patch.set_facecolor("#e9e6df")
WID={"primary":12,"secondary":11,"tertiary":9,"residential":7,"unclassified":7,"service":4.5,"living_street":5,"pedestrian":4,"footway":2.2,"path":1.8,"steps":2}
counts={}
for w in t.iter("way"):
    tags={g.get("k"):g.get("v") for g in w.iter("tag")}
    pts=[proj(*nodes[r.get("ref")]) for r in w.iter("nd") if r.get("ref") in nodes]
    if len(pts)<2: continue
    if "building" in tags:
        ax.add_patch(Polygon(pts,closed=True,fc="#c9c3b6",ec="#6b665c",lw=0.8,zorder=2)); counts["building"]=counts.get("building",0)+1
    elif tags.get("highway") in WID:
        hw=tags["highway"]; m_per_px=H/900
        wm=WID[hw]
        if tags.get("oneway")=="yes" and not hw in ("footway","path","steps","pedestrian"): wm=3.5*int(tags.get("lanes","2" if hw in ("primary","secondary") else "1"))+0.5
        lw=wm/m_per_px*0.72
        foot=hw in ("footway","path","steps","pedestrian")
        ax.plot(*zip(*pts),color="#f7f4ec" if foot else "#5f6468",lw=lw,solid_capstyle="round",zorder=4 if foot else 3)
        if foot: ax.plot(*zip(*pts),color="#8a8577",lw=0.8,ls=(0,(3,2)),zorder=5)
        counts[hw]=counts.get(hw,0)+1
        n=tags.get("name","")
        if n and not foot and len(pts)>2:
            mx,my=pts[len(pts)//2]
            if abs(mx)<W/2-10 and abs(my)<H/2-5: ax.text(mx,my,n,fontsize=8,color="white",ha="center",va="center",zorder=6)
    elif tags.get("leisure") in ("park","garden") or tags.get("landuse") in ("grass",) or tags.get("natural")=="wood":
        ax.add_patch(Polygon(pts,closed=True,fc="#b9c9a5",ec="none",zorder=1))
    elif tags.get("amenity")=="place_of_worship" or tags.get("landuse")=="religious":
        ax.add_patch(Polygon(pts,closed=True,fc="#d9cdb0",ec="none",zorder=1))
ANCH={"Arrival spawn":(21.03,-346.58),"BEST stop":(15.07,-347.34),"St Peter's front":(27.5,-362.6),"Tea Room":(-0.69,-334.54),
      "F (Nagrana mouth)":(17.25,-183.87),"E (Nagrana end)":(79.96,-154.85),"HFH roof (ref02-04)":(47.28,-125.94)}
for k,(x,z) in ANCH.items():
    u,v=eng(x,z)
    if abs(u)<W/2 and abs(v)<H/2:
        ax.plot(u,v,"o",ms=9,mfc="#d23c2c",mec="white",mew=1.5,zorder=8); ax.text(u+2,v+2,k,fontsize=9,weight="bold",color="#a02a1e",zorder=9)
mu=[eng(-28.4,-206.79),eng(-5.81,-206.79),eng(-5.81,-192.31),eng(-28.4,-192.31)]
ax.add_patch(Polygon(mu,closed=True,fc="none",ec="#d23c2c",lw=2,ls="--",zorder=7)); ax.text(*eng(-30,-206),"Meena footprint",fontsize=9,color="#a02a1e",zorder=9)
ax.annotate("",xy=(W/2-6,-H/2+20),xytext=(W/2-36,-H/2+20),arrowprops=dict(arrowstyle="->",lw=2))
ax.text(W/2-36,-H/2+24,"along Hill Road toward B (-Z)",fontsize=9)
ax.plot([-W/2+8,-W/2+58],[-H/2+12]*2,color="black",lw=3); ax.text(-W/2+8,-H/2+15,"50 m",fontsize=9)
ax.text(-W/2+8,-H/2+4,"Map data (c) OpenStreetMap contributors, ODbL 1.0 - openstreetmap.org/copyright | engine projection, frame = capture 'plan' view (150 m tall)",fontsize=8)
fig.savefig(OUT,dpi=100); print("saved",OUT,counts)

