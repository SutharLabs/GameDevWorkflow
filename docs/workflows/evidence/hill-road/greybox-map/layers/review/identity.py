import hashlib, json, os, re, glob
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(L, "out"); MAP = os.path.dirname(L)
SCR = r"C:\Suresh\Software\MotionGraphics\projects\_scratch"
res = {"files": {}, "stats": {}, "logs": {}}
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:12]
for f in ["common.py","build_layers.py","L1_ground.py","L2_facades.py","L3_props.py","L4_life.py","L5_light.py","remote_layer.ps1","ue_import_check.py"]:
    p = os.path.join(L, f); res["files"][f] = {"sha256_12": sha(p), "bytes": os.path.getsize(p)}
for f in ["ranwar-greybox.blend","scene.json","kits.json","grass.json","cameras.json"]:
    p = os.path.join(MAP, f); res["files"]["map/"+f] = {"sha256_12": sha(p), "bytes": os.path.getsize(p)}
for f in ["ranwar-L0.blend","ranwar-L5.blend","ranwar-L5_night.blend","ranwar-L5.glb","ranwar-L0.glb"]:
    p = os.path.join(OUT, f); res["files"]["out/"+f] = {"sha256_12": sha(p), "bytes": os.path.getsize(p)}
for p in sorted(glob.glob(os.path.join(OUT, "stats-*.json"))):
    s = json.load(open(p)); t = os.path.basename(p)[6:-5]
    res["stats"][t] = {"tag": s.get("tag"), "applied": s.get("applied"), "host": s.get("host"), "total_s": s.get("total_s"), "glb_mb": s.get("glb_mb"),
        "render_s_sum": round(sum(s.get("renders", {}).values()), 1), "n_renders": len(s.get("renders", {})),
        "final": {k: s["final"][k] for k in ("objects","triangles","materials","draw_call_proxy","images","texture_mem_mb_rgba8_mips")},
        "layers": [{"layer": r["layer"], "seconds": r.get("seconds"), "delta": r.get("delta")} for r in s.get("layers", [])]}
for d in sorted(glob.glob(os.path.join(SCR, "amg-layers-*"))):
    lg = os.path.join(d, "renders", "remote-run.log")
    if not os.path.exists(lg): continue
    txt = open(lg, encoding="utf-8", errors="replace").read()
    m = re.search(r"\[remote\] start (\S+) node=(\S+) cpus=(\d+)", txt); bv = re.search(r"Blender (\d+\.\d+\.\d+) \(hash (\w+)", txt)
    done = re.findall(r"DONE (\S+) in (\d+) s", txt)
    res["logs"][os.path.basename(d)] = {"start": m and m.group(1), "node": m and m.group(2), "cpus": m and m.group(3), "blender": bv and bv.group(1) + " " + bv.group(2),
        "done": done, "layers": len(re.findall(r"^LAYER \{", txt, re.M)), "tracebacks": txt.count("Traceback"), "errors": len(re.findall(r"\bError\b", txt)) - txt.count("CUEW initialization failed: Error"),
        "warnings_nonCUEW": [l[:160] for l in txt.splitlines() if "WARN" in l.upper() and "CUEW" not in l][:5]}
for t in ("L0","L5"):
    res["ue_"+t] = json.load(open(os.path.join(OUT, "ue-%s.json" % t)))
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "identity.json"), "w"), indent=1)
for k,v in res["files"].items(): print(k, v)
for k,v in res["stats"].items(): print(k, v["host"], v["total_s"], v["glb_mb"], v["n_renders"], v["render_s_sum"], v["final"], [(l["layer"], l["delta"]) for l in v["layers"]])
for k,v in res["logs"].items(): print(k, v)
