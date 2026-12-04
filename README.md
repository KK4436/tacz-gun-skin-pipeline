# battlefield656 资源包工程

适用于 **Battlefield656（六五六大战场）** Minecraft 客户端的枪皮 / 资源包工程，基于 TaCZ 1.1.8 的皮肤移植与整套整合。

> 本仓库内容由三段历史会话（`656端`、`656端(废弃)`、`656端(1)~(4)`）的工作合流而成，成品与文档均为最终状态。

## 一、直接可用的成品

| 文件 | 内容 |
|---|---|
| `packs/BF656_BA枪皮包最终版_v79_40套.zip` | 主整合包（RSWS / 蔚蓝档案系列，40 套） |
| `packs/BF656_汤姆逊_bf1rar皮肤_v1.zip` | 汤姆逊 Annihilator 单枪皮肤 |
| `tables/枪皮总表_v7_带图.html` | 全部枪皮总表（带预览图） |
| `tables/枪皮总表_v4_带图.html` | 旧版总表（带图，留档对照） |
| `tables/枪皮总表_v4.html` | 纯表格版，便于查枪 id |
| `tables/服务器枪械清单.html` | 服务器枪械清单（完整） |
| `tables/服务器枪械清单_游戏内.html` | 服务器枪械清单（游戏内版） |

## 二、使用方式

1. 把 zip 放进 `.minecraft/versions/<版本>/resourcepacks/`
2. 改同目录 `options.txt` 的 `resourcePacks:` 数组，按 `file/<包名>.zip` 追加（**越靠后优先级越高**）
3. **皮肤包必须排在主整合包之后**；同一把枪只启用一套皮肤
4. 装之前先彻底退出游戏（文件会被锁），装完重开客户端

## 三、文档

| 文件 | 内容 |
|---|---|
| `docs/目录说明.md` | 工程目录结构与清理建议 |
| `docs/总整合说明_77套.md` | 五包总整合的优先级分配与修复记录 |
| `docs/会话脉络.md` | 三段会话的工作脉络与结论 |
| `docs/TaCZ移植要点.md` | 移植与排错的硬规则（不崩游戏、不破坏开镜） |

## 四、技能（可复用的自动化）

`skill/tacz-gun-skin/` —— 把一把 TaCZ 枪的整套外观（几何 / 贴图 / 动画 / 状态机 / 音效 / 显示配置）移植到另一把枪上，并做交付前校验。

```bash
python skill/tacz-gun-skin/scripts/scan_pack.py --pack 源枪包.zip --id <枪id>
python skill/tacz-gun-skin/scripts/scan_target.py --client <.../versions/Battlefield656> --id <目标枪id>
python skill/tacz-gun-skin/scripts/build_tacz_skin.py --src 源枪包.zip --src-id <枪id> --targets targets.json --out ./out
python skill/tacz-gun-skin/scripts/verify_pack.py --pack ./out/xxx.zip --client <...>
```

## 五、大文件（走 Release）

主整合包单个体积约 396–402 MB，超出 GitHub 单文件 100 MB 限制，因此不放在仓库历史里，改由 Releases 提供：

| 版本 | 文件 | 下载 |
|---|---|---|
| v51 | BF656 五包总整合（77 套） | [BF656_Wubao_Zongzhenghe_v51.zip](https://github.com/KK4436/battlefield656-/releases/download/v51/BF656_Wubao_Zongzhenghe_v51.zip) |

Release 页面：https://github.com/KK4436/battlefield656-/releases/tag/v51

> 附件名用拼音，是因为 GitHub 会清洗附件名里的非 ASCII 字符（中文会被替换成点号）；内容与本地 MC/00_当前交付/BF656_五包总整合_v51.zip 完全一致。
## 六、许可与来源说明

- 枪械模型/贴图/动画的原始版权归各自作者（RSWS、NPGP、PGW、GLACIER、蔚蓝档案等），本仓库仅做**适配、整合与移植**，不含重新分发原包全文。
- 若某来源方要求下架，删除对应 `packs/` 文件即可，不影响其余内容。
