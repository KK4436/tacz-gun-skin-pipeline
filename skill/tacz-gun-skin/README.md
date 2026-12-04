# tacz-gun-skin

把一把 TaCZ 枪的整套外观移植到另一把枪上，产出可直接拖进 `resourcepacks` 的资源包。

## 文件

```
SKILL.md                     主流程 + 8 条硬规则 + 验收口径
references/tacz-paths.md     解析链、display 字段表、剪辑命名、目标清单范例
references/pitfalls.md       15 条真实翻车记录（含成因与修法）
assets/pack.mcmeta.example   已验证可用的资源包声明模板（脚本默认用它）
scripts/scan_pack.py         列源包里的枪与某把枪引用的全部资源
scripts/scan_target.py       在客户端定位目标枪真实路径 + 查谁在抢同一路径
scripts/build_tacz_skin.py   整套搬运生成资源包
scripts/damp_recoil.py       按比例压后座
scripts/audio_gain.py        按 RMS 目标调音量（可先截取）
scripts/verify_pack.py       交付前校验（崩游戏 / 不生效 / 动作缺失）
```

## 典型一次完整使用

```
# 1. 摸清两边
python scripts/scan_pack.py --pack 源枪包.zip --id supernova
python scripts/scan_target.py --client <.../versions/Battlefield656> --id m1918bb m1918

# 2. 整套搬运（先写好 targets.json）
python scripts/build_tacz_skin.py --src 源枪包.zip --src-id supernova \
    --targets targets.json --out ./out --tracer "#2E8BFF"

# 3. 微调（可选，各自独立）
python scripts/damp_recoil.py --anim <包内动画>.json --clips shoot --factor 0.02
python scripts/audio_gain.py --orig shoot.ogg --out shoot2.ogg --target 0.70 --trim 0.19 0.60

# 4. 校验
python scripts/verify_pack.py --pack ./out/xxx.zip --client <.../versions/Battlefield656>
```

## 自测基线（本机实测）

| 项 | 结果 |
|---|---|
| verify_pack 对最终两个包 | 0 错误 0 警告 |
| audio_gain 目标 70%% | 实际 63.5%%（尾部淡出会再降一点） |
| damp_recoil 因子 0.02 | 命中 shoot/shoot_1/2/3 共 36 条通道 |
| build_tacz_skin 走通 | 源包 RSWS_1903 的 supernova → 两个目标包 |
