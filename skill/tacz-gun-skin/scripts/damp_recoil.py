# -*- coding: utf-8 -*-
"""把动画里指定剪辑的位移/旋转幅度按比例缩小（后座力太夸张时用）。

用法:
  python damp_recoil.py --anim m1918.animation.json --clips shoot --factor 0.02
"""
import argparse, json, sys


def scale(v, k):
    if isinstance(v, list):
        return [x * k if isinstance(x, (int, float)) else x for x in v]
    if isinstance(v, dict):
        out = {}
        for kk, vv in v.items():
            if kk in ("post", "pre") and isinstance(vv, list):
                out[kk] = [x * k if isinstance(x, (int, float)) else x for x in vv]
            else:
                out[kk] = vv
        return out
    if isinstance(v, (int, float)):
        return v * k
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--anim", required=True)
    ap.add_argument("--clips", default="shoot")
    ap.add_argument("--factor", type=float, default=0.02)
    ap.add_argument("--channels", default="rotation,position")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    d = json.load(open(a.anim, encoding="utf-8-sig"))
    anims = d.get("animations") or {}
    chans = [c.strip() for c in a.channels.split(",")]
    hit_clips, hit_chans = [], 0
    for name, clip in anims.items():
        if not name.startswith(a.clips):
            continue
        touched = False
        for bone, ch in (clip.get("bones") or {}).items():
            for ck in chans:
                if ck not in ch:
                    continue
                ch[ck] = scale(ch[ck], a.factor)
                hit_chans += 1
                touched = True
        if touched:
            hit_clips.append(name)
    out = a.out or a.anim
    json.dump(d, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    print("缩放因子 %.4f | 命中剪辑 %d 个: %s | 通道 %d 条" % (
        a.factor, len(hit_clips), ", ".join(hit_clips) or "无", hit_chans))
    print("已写入: %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
