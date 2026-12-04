# -*- coding: utf-8 -*-
"""按 RMS 目标调整枪声音量（不要用峰值拍脑袋，截掉前导静音会让 RMS 变高）。

用法:
  python audio_gain.py --orig shoot.ogg --out shoot_final.ogg --target 0.70
  python audio_gain.py --orig shoot.ogg --out s.ogg --target 0.70 --trim 0.19 0.60
参数:
  --target  目标响度 = 原文件 RMS 的倍数（0.7 = 降低 30%）
  --trim    先截取 start 秒、持续 dur 秒（去前导静音、缩短以免连发重叠）
  --ffmpeg  ffmpeg 可执行文件路径
"""
import argparse, array, math, os, shutil, subprocess, sys, wave


def measure(ffmpeg, path, tmp):
    subprocess.run([ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", path,
                    "-ac", "1", "-ar", "22050", tmp], capture_output=True)
    with wave.open(tmp, "rb") as f:
        n = f.getnframes()
        raw = f.readframes(n)
    arr = array.array("h")
    arr.frombytes(raw)
    if not len(arr):
        return 0.0, 0.0, 0.0
    peak = max(abs(x) for x in arr) / 32768.0
    rms = math.sqrt(sum((x / 32768.0) ** 2 for x in arr) / len(arr))
    return rms, peak, len(arr) / 22050.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--orig", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--target", type=float, default=0.7, help="相对原文件 RMS 的倍数")
    ap.add_argument("--trim", nargs=2, type=float, default=None, metavar=("START", "DUR"))
    ap.add_argument("--ffmpeg", default="ffmpeg")
    a = ap.parse_args()

    if not shutil.which(a.ffmpeg) and not os.path.exists(a.ffmpeg):
        print("找不到 ffmpeg，请用 --ffmpeg 指定完整路径")
        return 1
    tmp = os.path.join(os.path.dirname(os.path.abspath(a.out)), "_probe.wav")
    rms_o, peak_o, dur_o = measure(a.ffmpeg, a.orig, tmp)
    print("原文件: RMS=%.4f 峰值=%.3f 时长=%.2fs" % (rms_o, peak_o, dur_o))

    src = a.orig
    if a.trim:
        start, dur = a.trim
        cut = os.path.join(os.path.dirname(os.path.abspath(a.out)), "_cut.wav")
        subprocess.run([a.ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                        "-ss", str(start), "-t", str(dur), "-i", a.orig,
                        "-af", "volume=1.0", "-c:a", "pcm_s16le", cut], capture_output=True)
        src = cut
        rms_c, _, dur_c = measure(a.ffmpeg, cut, tmp)
        print("截取后: RMS=%.4f 时长=%.2fs" % (rms_c, dur_c))
    else:
        rms_c = rms_o

    gain = (rms_o * a.target) / rms_c if rms_c else 1.0
    fade_at = max(0.0, (dur_c if a.trim else dur_o) - 0.12)
    subprocess.run([a.ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", src,
                    "-af", "volume=%.4f,afade=t=out:st=%.3f:d=0.10" % (gain, fade_at),
                    "-c:a", "libvorbis", "-q:a", "6", a.out], capture_output=True)
    rms_n, peak_n, dur_n = measure(a.ffmpeg, a.out, tmp)
    print("输出: %s" % a.out)
    print("  增益 ×%.4f → RMS=%.4f (原版 %.1f%%) 峰值=%.3f 时长=%.2fs  %d B" % (
        gain, rms_n, 100 * rms_n / rms_o if rms_o else 0, peak_n, dur_n, os.path.getsize(a.out)))
    for f in ("_probe.wav", "_cut.wav"):
        p = os.path.join(os.path.dirname(os.path.abspath(a.out)), f)
        if os.path.exists(p):
            os.remove(p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
