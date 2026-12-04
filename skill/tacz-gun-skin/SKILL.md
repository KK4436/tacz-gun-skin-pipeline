---
name: tacz-gun-skin
description: "把一把 TaCZ 枪的整套外观（几何/贴图/动画/状态机/音效/显示配置）移植到另一把枪上，产出可直接拖"
---

# TaCZ 枪皮移植与资源包制作

核心目标：**改的东西真的在游戏里生效**，且不让游戏崩、不破坏开镜。

一句话记住整条链：`index/guns/<id>.json` → `display/guns/<id>_display.json` → 其中的 `model` / `texture` / `animation` / `state_machine` 分别指向 `geo_models/**`、`textures/**`、`animations/*.animation.json`、`scripts/*.lua`。**改哪个路径，就覆盖哪个路径。**

## 开始前必须确认的三件事

1. **目标枪 id 与它的真实模型路径**。不要按 id 猜文件名：`m1918bb` 自己没有 geo，它的 display 写着 `model = rsws6:gun/m1918b`。读 display 才知道该覆盖谁。详见 [paths](references/tacz-paths.md)。
2. **源是不是『整套』**。源包若自带 display + animation + state_machine + 音频，就**整套搬**——这是最省事且不翻车的路。只搬几何+贴图、继续用目标枪的动画，等于把两套骨骼空间缝在一起，手臂会飞，见 [pitfalls](references/pitfalls.md) 第 1 条。
3. **有没有别的包在抢同一路径**。`options.txt` 里排在后面的优先级更高，一个旧包就能让新包完全失效。开工前先扫一遍启用列表。

## 推荐流程

### 1. 摸清源与目标（只读）

用 `scripts/scan_pack.py` 与 `scripts/scan_target.py`：拿到目标的 `model`/`texture`/`animation` 三个真实路径、目标 display 全部字段、以及有没有第三方包覆盖同一路径。

### 2. 整套搬运（生成资源包）

用 `scripts/build_tacz_skin.py`，参数是源枪包 zip、源枪 id、目标清单 json、输出目录、曳光颜色。

目标清单每条给出：包名、命名空间、`model` 覆盖路径、`texture` 覆盖路径、`display` 覆盖路径。示例见 `references/tacz-paths.md`。

脚本会：搬几何与贴图到目标的覆盖路径；把源的 animation / state_machine 脚本 / hud / slot / lod 原样带上；把 display 的 `model`/`texture` 改指目标覆盖路径，其余字段（`state_machine`、`state_machine_param`、`transform`、`offhand_show`…）保持源的；再接上枪焰与曳光。

### 3. 按需微调（每种一个脚本，一次只动一处）

| 需求 | 命令 |
|---|---|
| 后座太大 | `python scripts/damp_recoil.py --anim a.json --clips shoot --factor 0.02` |
| 枪声要小/要大 | `python scripts/audio_gain.py --orig shoot.ogg --out shoot2.ogg --target 0.70 --trim 0.19 0.60`（按 RMS 反算增益，不要拍脑袋填 volume） |
| 曳光颜色 | 改 display 的 `ammo.tracer_color`——TaCZ 没有曳光贴图接口，只有颜色 + 粒子 |
| 枪焰大小/位置 | 大小改 display 的 `muzzle_flash.scale`；位置由模型里 `muzzle_flash` 骨的 pivot 决定 |

### 4. 交付前跑校验，逐条过

`scripts/verify_pack.py` 必须全绿：几何 UV 全为对象、方块尺寸全为正、声明的贴图尺寸与 PNG 实际一致、display 三字段齐、动画里有 `draw`（或 `draw_1..3` 且状态机在包内）、音效文件在包内、包内无意外条目。

### 5. 安装与冲突清理

把 zip 放进 `resourcepacks/`，并**自己改 `options.txt`**：把 `file/<包名>.zip` 追加到 `resourcePacks:` 数组末尾（越靠后优先级越高）。装完**必须再扫一遍列表**，确认没有更靠后的包覆盖同一路径——这是本项目翻车次数最多的一类。

游戏运行时文件被锁，改前先确认进程已退出。

## 硬规则（违反必翻车）

1. **UV 必须是对象** `{uv:[u,v], uv_size:[w,h]}`。数组写法会让 TaCZ 抛异常并崩游戏。
2. **不要给『本来没有的面』补 UV**。geo 只渲染 uv 字典里写了且 `uv_size` 非零的面；补满 6 面会让隐藏占位块显形。
3. **方块 size 三个分量必须 > 0**。
4. **geo 顶层版本键从母本动态取**（取非 `minecraft:geometry` 的那个键），不要手打。
5. **不建手部占位块**（`righthand_pos` / `lefthand_pos` 下的 4×12×4 方块），涂了材质会变黑柱。
6. **display 里 `lod` 必须一起改**。指向旧低模而主模型换了，远距离/第三人称会渲染旧枪，手臂错位。
7. **不要靠改骨骼 pivot 来『移动枪』**。骨骼是游戏的定位挂点，动了会被动画摆回去（等于白改）；只动方块又会和手部分离。真要在手上挪位置，改 display 的 `transform`（只支持 scale）或改动画里 `root` 的位移。
8. **换骨骼必须整套换**。几何用 A 的骨架、动画用 B 的，手臂一定乱飞。要么全套用源的，要么把源动画按骨名过滤到目标已有骨骼上（会丢细节，必须实测）。

## 什么时候该停下来问用户

- 源包缺 display / 动画 / 音效中的任何一项 → 先问是否降级为『只换几何+贴图』，并说明代价。
- 目标枪没有独立 geo（借别人的模型路径）→ 必须先确认覆盖路径，不能按 id 猜。
- 用户要求『1:1 还原网格模型』→ TaCZ 只渲染方块，直接说明只能体素化逼近，不承诺还原。

## 验收口径（别只看截图）

- 开镜遮挡：用射线统计眼点前 ±4° 内被模型挡住的比例，参考同类枪 25%–45%；超过 50% 基本等于没法开镜。
- 音效音量：用 RMS 对比原文件，别用峰值（截掉前导静音会让 RMS 上升，踩着感觉走必然出错）。
- 生效性：包内路径必须与目标 display 的引用逐字符一致，装完扫 options 顺序。
