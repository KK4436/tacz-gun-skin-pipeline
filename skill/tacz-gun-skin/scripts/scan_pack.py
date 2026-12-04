# -*- coding: utf-8 -*-
"""列出枪包里与某把枪相关的全部资源（只读）。

用法:
  python scan_pack.py --pack 枪包.zip
  python scan_pack.py --pack 枪包.zip --id supernova
"""
import argparse, json, os, re, sys, zipfile


def names(zf):
    out = {}
    for n in zf.namelist():
        try:
            f = n.encode("cp437").decode("gbk")
        except Exception:
            f = n
        out[f] = n
    return out


def strip_comments(t):
    t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)
    return re.sub(r"//[^\n]*", "", t)


def load(zf, real):
    return json.loads(strip_comments(zf.read(real).decode("utf-8-sig")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", required=True)
    ap.add_argument("--id")
    a = ap.parse_args()
    zf = zipfile.ZipFile(a.pack)
    m = names(zf)
    print("包: %s  (%d 条目)" % (os.path.basename(a.pack), len(m)))

    idx = sorted(f for f in m if "/index/guns/" in f and f.endswith(".json"))
    print("\n枪 id（%d 个）: %s" % (len(idx), ", ".join(os.path.basename(x)[:-5] for x in idx)))

    if not a.id:
        print("\n提示: 加 --id <枪id> 看这把枪引用的具体资源")
        return 0

    disp = [f for f in m if f.endswith("/display/guns/%s_display.json" % a.id)] or \
           [f for f in m if f.endswith("/display/guns/%s.json" % a.id)]
    if not disp:
        print("\n找不到 %s 的 display" % a.id)
        return 1
    d = load(zf, m[disp[0]])
    print("\n=== display: %s ===" % disp[0])
    for k in ("model", "texture", "animation", "state_machine", "use_default_animation", "lod", "hud", "slot"):
        print("  %-22s %s" % (k, json.dumps(d.get(k), ensure_ascii=False)))
    print("  %-22s %s" % ("transform.scale", json.dumps((d.get("transform") or {}).get("scale"), ensure_ascii=False)))
    print("  %-22s %s" % ("muzzle_flash", json.dumps(d.get("muzzle_flash"), ensure_ascii=False)))
    print("  %-22s %s" % ("state_machine_param", json.dumps(d.get("state_machine_param"), ensure_ascii=False)))
    print("  %-22s %s" % ("sounds", json.dumps(d.get("sounds"), ensure_ascii=False)))
    print("  %-22s %s" % ("ammo", json.dumps(d.get("ammo"), ensure_ascii=False)))

    def ref_exists(ref, kind, ext=""):
        if not ref or ":" not in str(ref):
            return None
        ns, p = str(ref).split(":", 1)
        want = "assets/%s/%s/%s%s" % (ns, kind, p, ext)
        hits = [f for f in m if f == want or f.endswith("/" + want) or f == want]
        if not hits:
            hits = [f for f in m if f.endswith(want)]
        return (want, hits)

    print("\n=== 引用资源落实情况 ===")
    for k, kind, ext in (("model", "geo_models", ".json"), ("texture", "textures", ".png"),
                         ("animation", "animations", ".animation.json"),
                         ("state_machine", "scripts", ".lua")):
        r = ref_exists(d.get(k), kind, ext)
        if r is None:
            continue
        want, hits = r
        print("  %-14s %-56s %s" % (k, want, ("命中 %d" % len(hits)) if hits else "缺失"))
        for h in hits[:3]:
            print("        %s  %d B" % (h, zf.getinfo(m[h]).file_size))

    anim = ref_exists(d.get("animation"), "animations", ".animation.json")
    if anim and anim[1]:
        an = load(zf, m[anim[1][0]])["animations"]
        print("\n=== 动画剪辑（%d） ===" % len(an))
        print("  " + ", ".join(sorted(an.keys())))
        for need in ("draw", "draw_1", "put_away", "put_away_1", "reload_tactical", "reload_tactical_1",
                     "reload_empty", "shoot", "static_idle"):
            if need in an:
                print("    %-18s 有" % need)
    return 0


if __name__ == "__main__":
    sys.exit(main())
