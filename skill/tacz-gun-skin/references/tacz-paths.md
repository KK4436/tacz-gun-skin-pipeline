# TaCZ 资源路径与 display 字段速查

## 解析链

```
tacz/<枪包>.zip
  assets/<ns>/index/guns/<id>.json             ← 枪本体数据（display / data / name / type）
  assets/<ns>/display/guns/<id>_display.json   ← 外观总配置
  assets/<ns>/geo_models/**/*.json             ← 几何（Bedrock 方块格式）
  assets/<ns>/textures/**/*.png                ← 贴图（_s 镜面、_n 法线）
  assets/<ns>/animations/*.animation.json      ← 动画剪辑
  assets/<ns>/scripts/*.lua                    ← 状态机脚本
  assets/<ns>/tacz_sounds/**/*.ogg             ← 音效
```

## 事件名 → 音效路径

「shoot」写成 `rsws6:1918/1918_shoot` 时，解析为 `assets/rsws6/tacz_sounds/1918/1918_shoot.ogg`。

常用事件：`shoot`、`shoot_3p`、`draw`、`put_away`、`reload_*`、`bolt`、`melee_push`。
资源包可以新增命名空间（例如把 `battlearchive/*` 打进自己的包），引用照样成立。

## display 关键字段

| 字段 | 说明 | 踩坑点 |
|---|---|---|
| `model` / `texture` | 几何与主贴图引用 | **必须按目标 id 的真实路径覆盖**，不能按 id 猜文件名 |
| `animation` | 动画文件引用（`ns:name` → `animations/name.animation.json`） | 剪辑名要符合 TaCZ 预期（`draw`、`draw_1..3` 等） |
| `state_machine` / `state_machine_param` | 随机化状态机 + `*_randomCount` | **缺它就不会用带编号的动作**，会静默回退默认动作 |
| `use_default_animation` | 兜底动作集（`rifle` 等） | 与自定义动画冲突时会被用来兜底，掩盖问题 |
| `transform.scale` | 仅支持缩放（thirdperson / ground / fixed） | **没有 translation / rotation**，别指望用它挪位置 |
| `lod` | 低模（远距离 / 第三人称） | **换主模型必须一起改**，否则渲染旧枪、手臂错位 |
| `muzzle_flash` | `{texture, scale}` | 只有贴图和缩放；**位置由模型里 `muzzle_flash` 骨的 pivot 决定** |
| `ammo.tracer_color` / `particle` | 曳光颜色 + 沿线粒子 | **没有曳光贴图接口**；粒子可选 `end_rod`、`firework`、`cloud` 等 |
| `sounds` | 事件→音效 | **没有音量字段**，改音量只能改 ogg 本身 |
| `offhand_show` / `hotbar_show` | 副手 / 快捷栏展示姿态 | 借用别的枪 display 时容易漏 |

## 动画剪辑命名（TaCZ 会用到的）

`draw`、`draw_1..3`、`put_away`、`put_away_1..3`、`reload_tactical`、`reload_tactical_1..3`、
`reload_empty`、`reload_empty_1..3`、`shoot`、`shoot_1..3`、`bolt`、`inspect`、`run*`、`static_idle`、`static_bolt_caught`。

带编号的变体由 `state_machine` 的 `*_randomCount` 决定随机范围。

## 目标清单范例（build_tacz_skin.py --targets）

```json
[
  {"name": "维多利亚", "pack": "超新星_维多利亚.zip", "ns": "rsws6",
   "model": "gun/m1918b", "texture": "gun/uv/m1918bb",
   "display": "guns/m1918bb_display.json"},
  {"name": "萨伏亚", "pack": "超新星_萨伏亚.zip", "ns": "rsws6",
   "model": "gun/m1918", "texture": "gun/uv/m1918",
   "display": "guns/m1918_display.json"}
]
```

注意 `m1918bb` 自己没有 geo：它的 display 写着 `model = rsws6:gun/m1918b`，所以要覆盖的是 `m1918b.json`。

## 安装

1. zip 放进 `.minecraft/versions/<版本>/resourcepacks/`
2. 改同目录 `options.txt` 的 `resourcePacks:` 数组，追加 `file/<包名>.zip`（越靠后优先级越高）
3. **重开游戏**（资源包只在启动时加载）；装之前先确认 java 进程已退出，否则文件被锁
