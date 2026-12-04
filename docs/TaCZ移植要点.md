# TaCZ 移植要点（硬规则）

## 解析链

```
assets/<ns>/index/guns/<id>.json            枪本体
assets/<ns>/display/guns/<id>_display.json  外观总配置（model / texture / animation / state_machine / lod …）
assets/<ns>/geo_models/**/*.json            几何
assets/<ns>/textures/**/*.png               贴图（_s 镜面、_n 法线）
assets/<ns>/animations/*.animation.json     动画剪辑
assets/<ns>/scripts/*.lua                   状态机
assets/<ns>/tacz_sounds/**/*.ogg            音效（display.sounds 里 ns:路径 → 该目录）
```

## 八条硬规则

1. 逐面 UV 必须是对象 `{uv:[u,v], uv_size:[w,h]}`；数组会让 TaCZ 崩游戏。
2. 不要给本来没写的面补 UV，否则隐藏占位块显形。
3. 方块 `size` 三个分量必须 > 0。
4. geo 顶层版本键从母本动态取，不要手打。
5. 不建手部占位块（4×12×4 涂了材质会变黑柱）。
6. display 的 `lod` 必须跟主模型一起改。
7. 不要靠改骨骼 pivot 来移动枪（会被动画摆回），display 只支持 `scale`。
8. 换骨骼必须整套换，或把动画按骨名过滤到目标已有骨骼上。

## 验收口径

| 项 | 口径 |
|---|---|
| 开镜遮挡 | 眼点前 ±4° 内被模型挡住的比例 ≤ 50% |
| 音量 | 用 RMS 对比原文件（截静音会让 RMS 上升，凭峰值必然判错） |
| 生效性 | 包内路径与 display 引用逐字符一致；装完扫 `options.txt` 顺序确认无人抢占 |
