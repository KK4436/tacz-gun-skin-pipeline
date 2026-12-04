# -*- coding: utf-8 -*-
"""整套搬运：把源枪的外观（几何/贴图/动画/状态机/音效/图标）套到一或多把目标枪上。

用法:
  python build_tacz_skin.py --src 源枪包.zip --src-id supernova \
      --targets targets.json --out ./out [--tracer "#2E8BFF"]

targets.json:
  [{"name":"维多利亚","pack":"超新星_维多利亚.zip","ns":"rsws6",
    "model":"gun/m1918b","texture":"gun/uv/m1918bb",
    "display":"guns/m1918bb_display.json"}]
"""
import argparse, json, os, re, shutil, sys, zipfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(HERE, "assets", "pack.mcmeta.example")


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


def split_ref(ref):
    if not ref or ":" not in str(ref):
        return None, None
    return str(ref).split(":", 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--src-id", required=True)
    ap.add_argument("--targets", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tracer", default=None, help="曳光颜色，如 #2E8BFF")
    ap.add_argument("--mcmeta", default=TPL)
    a = ap.parse_args()

    zf = zipfile.ZipFile(a.src)
    m = names(zf)
    disp = [f for f in m if f.endswith("/display/guns/%s_display.json" % a.src_id)]
    if not disp:
        print("源包里找不到 %s 的 display" % a.src_id)
        return 1
    d = json.loads(strip_comments(zf.read(m[disp[0]]).decode("utf-8-sig")))
    print("源 display: %s" % disp[0])
    src_ns = disp[0].split("/")[1]
    print("源命名空间: %s" % src_ns)

    def src_path(ref, kind, ext):
        ns, p = split_ref(ref)
        if ns is None:
            return None
        want = "assets/%s/%s/%s%s" % (ns, kind, p, ext)
        if want in m:
            return want
        hits = [f for f in m if f == want or f.endswith("/" + kind + "/" + p + ext)]
        return hits[0] if hits else None

    geo = src_path(d.get("model"), "geo_models", ".json")
    tex = src_path(d.get("texture"), "textures", ".png")
    anim = src_path(d.get("animation"), "animations", ".animation.json")
    sm = src_path(d.get("state_machine"), "scripts", ".lua")
    print("几何=%s\n贴图=%s\n动画=%s\n状态机=%s" % (geo, tex, anim, sm))
    if not geo or not tex:
        print("源缺几何或贴图，无法整套搬运")
        return 1

    # 需要原样保留的共享资源（display 里引用的不动，按原命名空间拷进去）
    shared = []
    for pth in (anim, sm):
        if pth:
            shared.append((pth, pth))
    lod = d.get("lod") or {}
    if isinstance(lod, dict):
        lp = src_path(lod.get("model"), "geo_models", ".json")
        lt = src_path(lod.get("texture"), "textures", ".png")
        for x in (lp, lt):
            if x:
                shared.append((x, x))
    for key in ("hud", "slot"):
        p = src_path(d.get(key), "textures", ".png")
        if p:
            shared.append((p, p))

    # 音效：display.sounds 里引用的全部 ogg
    sounds = []
    for ev, ref in (d.get("sounds") or {}).items():
        ns, p = split_ref(ref)
        if ns is None:
            continue
        want = "assets/%s/tacz_sounds/%s.ogg" % (ns, p)
        if want in m and (want, want) not in sounds:
            sounds.append((want, want))
    print("共享资源 %d 条，音效 %d 条" % (len(shared), len(sounds)))

    # 枪焰贴图（若 display 指向源命名空间下的贴图）
    flash = []
    mf = d.get("muzzle_flash") or {}
    fp = src_path(mf.get("texture"), "textures", ".png") if mf.get("texture") else None
    if fp:
        flash.append((fp, fp))
        sp = fp[:-4] + "_s.png"
        if sp in m:
            flash.append((sp, sp))

    try:
        tpl = json.load(open(a.mcmeta, encoding="utf-8-sig"))
    except Exception:
        print("读不到 mcmeta 模板: %s" % a.mcmeta)
        return 1

    targets = json.load(open(a.targets, encoding="utf-8-sig"))
    os.makedirs(a.out, exist_ok=True)
    for t in targets:
        root = os.path.join(a.out, "_build_" + t["name"])
        if os.path.isdir(root):
            shutil.rmtree(root)

        def put(data, rel):
            p = os.path.join(root, rel.replace("/", os.sep))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(data)

        mc = json.loads(json.dumps(tpl))
        mc["pack"]["description"] = t.get("desc") or ("%s skin - by tacz-gun-skin" % a.src_id)
        put(json.dumps(mc, ensure_ascii=False, indent=2).encode("utf-8"), "pack.mcmeta")

        tns = t.get("ns", "rsws6")
        put(zf.read(m[geo]), "assets/%s/geo_models/%s.json" % (tns, t["model"]))
        put(zf.read(m[tex]), "assets/%s/textures/%s.png" % (tns, t["texture"]))
        texs = tex[:-4] + "_s.png"
        if texs in m:
            put(zf.read(m[texs]), "assets/%s/textures/%s_s.png" % (tns, t["texture"]))
        for src_p, rel in shared + sounds + flash:
            put(zf.read(m[src_p]), rel)

        nd = json.loads(json.dumps(d))
        nd["model"] = "%s:%s" % (tns, t["model"].replace("geo_models/", ""))
        nd["texture"] = "%s:%s" % (tns, t["texture"].replace("textures/", ""))
        if isinstance(nd.get("lod"), dict):
            nd["lod"] = {"model": nd["model"], "texture": nd["texture"]}
        if a.tracer:
            nd.setdefault("ammo", {})["tracer_color"] = a.tracer
        put(json.dumps(nd, ensure_ascii=False, indent=2).encode("utf-8"),
            "assets/%s/display/%s" % (tns, t["display"]))

        zpath = os.path.join(a.out, t.get("pack", t["name"] + ".zip"))
        if os.path.exists(zpath):
            os.remove(zpath)
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for r, ds, fs in os.walk(root):
                for f in fs:
                    q = os.path.join(r, f)
                    z.write(q, os.path.relpath(q, root).replace("\\", "/"))
        shutil.rmtree(root)
        print("\n%s  %d B / %d 文件" % (os.path.basename(zpath), os.path.getsize(zpath),
                                        len(zipfile.ZipFile(zpath).namelist())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
