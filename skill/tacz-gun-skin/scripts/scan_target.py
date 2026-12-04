# -*- coding: utf-8 -*-
"""在客户端里定位某把枪的真实资源路径，并检查有没有别的包抢同一路径（只读）。

用法:
  python scan_target.py --client "D:/.../versions/Battlefield656" --id m1918bb m1918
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--client", required=True, help="versions/Battlefield656 目录")
    ap.add_argument("--id", nargs="+", required=True)
    a = ap.parse_args()

    tz = os.path.join(a.client, "tacz")
    packs = sorted(z for z in os.listdir(tz) if z.endswith(".zip"))
    maps = {}
    for p in packs:
        try:
            zf = zipfile.ZipFile(os.path.join(tz, p))
        except Exception:
            continue
        maps[p] = (zf, names(zf))

    print("tacz 枪包 %d 个" % len(packs))
    for gid in a.id:
        print("\n" + "=" * 60)
        print("枪 id: %s" % gid)
        owner = None
        for p, (zf, m) in maps.items():
            hit = [f for f in m if f.endswith("/index/guns/%s.json" % gid)]
            if hit:
                owner = (p, zf, m, hit[0])
                break
        if not owner:
            print("  客户端所有枪包里都找不到这个 id")
            continue
        p, zf, m, idxp = owner
        print("  定义在: %s" % p)
        ix = json.loads(strip_comments(zf.read(m[idxp]).decode("utf-8-sig")))
        disp_ref = ix.get("display")
        print("  display 引用: %s" % disp_ref)
        if not disp_ref or ":" not in str(disp_ref):
            continue
        ns, pth = disp_ref.split(":", 1)
        dpath = "assets/%s/display/%s.json" % (ns, pth)
        real = m.get(dpath)
        if not real:
            cand = [f for f in m if f.endswith("/display/%s.json" % pth)]
            real = m[cand[0]] if cand else None
        if not real:
            print("  找不到 display 文件 %s" % dpath)
            continue
        d = json.loads(strip_comments(zf.read(real).decode("utf-8-sig")))
        print("  model     = %s" % d.get("model"))
        print("  texture   = %s" % d.get("texture"))
        print("  animation = %s" % d.get("animation"))
        print("  state_machine = %s" % d.get("state_machine"))
        print("  lod       = %s" % json.dumps(d.get("lod"), ensure_ascii=False))

        def to_path(ref, kind, ext):
            if not ref or ":" not in str(ref):
                return None
            n2, p2 = str(ref).split(":", 1)
            return "assets/%s/%s/%s%s" % (n2, kind, p2, ext)

        targets = [to_path(d.get("model"), "geo_models", ".json"),
                   to_path(d.get("texture"), "textures", ".png"),
                   to_path(d.get("animation"), "animations", ".animation.json")]
        lod = d.get("lod") or {}
        if isinstance(lod, dict):
            targets.append(to_path(lod.get("model"), "geo_models", ".json"))

        print("\n  === 这些覆盖路径上还有谁在写（优先级：options 里越靠后越高）")
        opt = os.path.join(a.client, "options.txt")
        order = []
        if os.path.exists(opt):
            raw = open(opt, "rb").read().decode("utf-8")
            for line in raw.split("\n"):
                if line.startswith("resourcePacks:"):
                    order = json.loads(line[len("resourcePacks:"):])
                    break
        rp = os.path.join(a.client, "resourcepacks")
        pos = {x[5:]: i for i, x in enumerate(order) if str(x).startswith("file/")}
        for name in sorted(pos, key=lambda k: pos[k]):
            zp = os.path.join(rp, name)
            if not os.path.exists(zp):
                continue
            try:
                zf2 = zipfile.ZipFile(zp)
            except Exception:
                continue
            hits = [n for n in zf2.namelist() if n in [t for t in targets if t]]
            if hits:
                print("    [%2d] %-42s 覆盖 %d 条" % (pos[name], name, len(hits)))
                for h in hits:
                    print("           %s" % h)
    return 0


if __name__ == "__main__":
    sys.exit(main())
