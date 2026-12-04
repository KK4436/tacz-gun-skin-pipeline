# -*- coding: utf-8 -*-
"""交付前校验资源包：能想到的崩游戏/不生效的原因逐条查。

用法:
  python verify_pack.py --pack 输出.zip
  python verify_pack.py --pack 输出.zip --client "D:/.../versions/Battlefield656"
"""
import argparse, json, os, re, struct, sys, zipfile


def strip_comments(t):
    t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)
    return re.sub(r"//[^\n]*", "", t)


def png_size(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", data[16:24])


def geo_check(zf, name, errs, warns):
    try:
        d = json.loads(zf.read(name).decode("utf-8-sig"))
    except Exception as e:
        errs.append("%s 解析失败: %s" % (name, e))
        return None
    if "minecraft:geometry" not in d:
        errs.append("%s 里没有 minecraft:geometry" % name)
        return None
    g = d["minecraft:geometry"]
    g = g[0] if isinstance(g, list) else g
    bones = g.get("bones") or []
    cubes = [c for b in bones for c in (b.get("cubes") or [])]
    bad_uv = 0
    box_uv = 0
    bad_sz = 0
    for c in cubes:
        uv = c.get("uv")
        if isinstance(uv, dict):
            for f, v in uv.items():
                if not isinstance(v, dict):
                    bad_uv += 1
        elif isinstance(uv, list):
            box_uv += 1   # 立方体级 box-UV 是合法写法；非法的是「逐面」值写成数组
        if any((x or 0) <= 0 for x in (c.get("size") or [])):
            bad_sz += 1
    desc = g.get("description") or {}
    tw, th = desc.get("texture_width"), desc.get("texture_height")
    if not tw or not th:
        errs.append("%s 缺 texture_width/texture_height" % name)
    if bad_uv:
        errs.append("%s 有 %d 个面的 UV 不是对象（会崩游戏）" % (name, bad_uv))
    if bad_sz:
        errs.append("%s 有 %d 个方块尺寸<=0" % (name, bad_sz))
    print("  几何 %-52s 骨=%-3d cube=%-4d 声明贴图=%sx%s%s" % (
        name, len(bones), len(cubes), tw, th,
        ("  (box-UV %d 块)" % box_uv) if box_uv else ""))
    return tw, th


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", required=True)
    ap.add_argument("--client")
    a = ap.parse_args()
    zf = zipfile.ZipFile(a.pack)
    ns_all = zf.namelist()
    errs, warns = [], []
    print("包: %s  %d B / %d 条目" % (os.path.basename(a.pack), os.path.getsize(a.pack), len(ns_all)))

    if "pack.mcmeta" not in ns_all:
        errs.append("缺 pack.mcmeta（资源包列表里不会显示或不被识别）")
    else:
        try:
            mc = json.loads(strip_comments(zf.read("pack.mcmeta").decode("utf-8-sig")))
            p = mc.get("pack") or {}
            if not p.get("description"):
                warns.append("pack.mcmeta 的 description 为空（会显示成未命名）")
            if not any(isinstance(v, int) and v >= 15 for v in p.values()):
                warns.append("pack.mcmeta 里找不到 >=15 的版本号整数")
        except Exception as e:
            errs.append("pack.mcmeta 解析失败: %s" % e)

    geos = [n for n in ns_all if "/geo_models/" in n and n.endswith(".json")]
    if not geos:
        errs.append("包里没有 geo_models（模型没打进去）")
    declared = {}
    for g in geos:
        r = geo_check(zf, g, errs, warns)
        if r:
            declared[g] = r

    texs = {n: zf.read(n) for n in ns_all if n.endswith(".png")}
    disp_tex = {}
    for n in ns_all:
        if "/display/" in n and n.endswith(".json"):
            try:
                dd = json.loads(strip_comments(zf.read(n).decode("utf-8-sig")))
            except Exception:
                continue
            if dd.get("model") and dd.get("texture"):
                n2, p2 = str(dd["model"]).split(":", 1) if ":" in str(dd["model"]) else ("", "")
                t2, q2 = str(dd["texture"]).split(":", 1) if ":" in str(dd["texture"]) else ("", "")
                disp_tex["assets/%s/geo_models/%s.json" % (n2, p2)] = "assets/%s/textures/%s.png" % (t2, q2)
    for g, (tw, th) in declared.items():
        prefer = disp_tex.get(g)
        cand = [prefer] if prefer and prefer in texs else []
        if not cand:
            stem = g.split("/geo_models/")[-1][:-5]
            cand = [n for n in texs if n.endswith(stem + ".png")]
        if not cand:
            warns.append("几何 %s 找不到对应贴图（display 未引用，同名也找不到）" % g)
            continue
        sz = png_size(texs[cand[0]])
        if sz and (sz[0], sz[1]) != (tw, th):
            errs.append("%s 声明贴图 %sx%s，但 %s 实际是 %dx%d（不缩放会渲染错乱）" % (
                g, tw, th, cand[0], sz[0], sz[1]))

    disps = [n for n in ns_all if "/display/" in n and n.endswith(".json")]
    if not disps:
        errs.append("包里没有 display（改了模型也不会生效）")
    anims = [n for n in ns_all if n.endswith(".animation.json")]
    scripts = [n for n in ns_all if n.endswith(".lua")]
    oggs = [n for n in ns_all if n.endswith(".ogg")]
    for dp in disps:
        d = json.loads(strip_comments(zf.read(dp).decode("utf-8-sig")))
        print("  display %-50s model=%s" % (dp, d.get("model")))
        for k in ("model", "texture", "animation"):
            if not d.get(k):
                errs.append("%s 缺字段 %s" % (dp, k))
        sm = d.get("state_machine")
        if sm:
            want = sm.replace(":", "/") + ".lua"
            if not any(n.endswith(want) or ("/" + want.split("/")[-1]) in n for n in scripts):
                errs.append("%s 引用了 state_machine %s，但包里没有对应 .lua（带编号动作不会被选中）" % (dp, sm))
        lod = d.get("lod")
        if isinstance(lod, dict) and lod.get("model"):
            ref = lod["model"]
            if ":" in ref:
                n2, p2 = ref.split(":", 1)
                want = "assets/%s/geo_models/%s.json" % (n2, p2)
                if want not in ns_all:
                    warns.append("%s 的 lod 指向 %s，包里没有它（远距离会渲染旧模型，手臂可能错位）" % (dp, lod["model"]))
        snd = d.get("sounds") or {}
        for ev, ref in snd.items():
            if ":" not in str(ref):
                continue
            n2, p2 = str(ref).split(":", 1)
            want = "assets/%s/tacz_sounds/%s.ogg" % (n2, p2)
            if want not in ns_all:
                if a.client:
                    ok = False
                    tz = os.path.join(a.client, "tacz")
                    for pk in os.listdir(tz):
                        if not pk.endswith(".zip"):
                            continue
                        try:
                            z2 = zipfile.ZipFile(os.path.join(tz, pk))
                        except Exception:
                            continue
                        if want in z2.namelist():
                            ok = True
                            break
                    if not ok:
                        errs.append("%s 的 sounds.%s 指向 %s，包内和客户端都找不到" % (dp, ev, want))
                else:
                    warns.append("%s 的 sounds.%s 指向 %s，包内没有（未提供 --client 无法判断客户端是否有）" % (dp, ev, want))

    for an in anims:
        try:
            names = list((json.loads(zf.read(an).decode("utf-8-sig")).get("animations") or {}).keys())
        except Exception as e:
            errs.append("%s 解析失败: %s" % (an, e))
            continue
        print("  动画 %-52s 剪辑=%d" % (an, len(names)))
        if not any(n.startswith("draw") for n in names):
            errs.append("%s 里没有 draw 相关剪辑（切枪不会有专属动作）" % an)
        for need in ("shoot", "static_idle"):
            if need not in names:
                warns.append("%s 缺 %s 剪辑" % (an, need))
    print("  其他: 音效 %d 个、脚本 %d 个、贴图 %d 张" % (len(oggs), len(scripts), len(texs)))

    print("")
    for w in warns:
        print("  ! %s" % w)
    for e in errs:
        print("  X %s" % e)
    print("")
    print("结果: %s（错误 %d，警告 %d）" % ("通过" if not errs else "不通过", len(errs), len(warns)))
    return 0 if not errs else 2


if __name__ == "__main__":
    sys.exit(main())
