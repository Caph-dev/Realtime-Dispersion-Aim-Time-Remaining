# 实时散布与剩余缩圈时间（Realtime Dispersion & Aim Time Remaining）

**英文文档:** [README.md](README.md)

**GitHub 链接:** [github.com/Caph-dev/Realtime-Dispersion-Aim-Time-Remaining](https://github.com/Caph-dev/Realtime-Dispersion-Aim-Time-Remaining)

**WGMODS 链接:** [wgmods.net/7612/](https://wgmods.net/7612/)

## 简介

《坦克世界》客户端模组，在准星附近实时显示**当前火炮散布**与**剩余缩圈时间（秒）**。

自 **2.0.0** 起，战斗 HUD 改用游戏原生 **Gameface（HTML + Canvas）** 渲染以取代传统 Flash：主模组无需外部加载器即可独立运行，同时保留对 **GUIFlash** 与 `GUI.Text` 的自动回退兼容。可选搭配 **Aslain Mod Menu** 获得游戏内设置与实时预览（亦兼容旧版 **ModsSettingsAPI**）。

![实时散布与剩余缩圈时间 2.0：薄荷绿色 Minimal 样式](assets/covers-2.0/04-minimal-mint.png)

### 核心特性

- **原生 HTML/Canvas HUD（Gameface）：** 主 `.wotmod` 内置适用于 WoT `2.4.2.2` 的原生 Gameface 视图，无需 OpenWG 加载器即可运行；异常时自动回退至 GUIFlash / `GUI.Text`，并与战斗界面显隐同步。
- **5 种 HUD 样式与快捷预设：** 提供 `Minimal`、`Classic`、`Arc`、`Bracket`、`Ribbon` 五种主题，支持全样式通用的 `DISP` / `AIM` 标签（支持独立标签字号，小字号自动 4 倍超采样防光晕）。
- **深度外观自定义：** 支持字体（`Sans`、`Condensed`、`Mono`）、字重、字号、描边、阴影、透明度、横纵排版、单位显示、时间文字独立样式、按状态配色（归零/倒计时）及可关闭的平滑过渡。
- **街机 / 狙击 / 火炮独立位置：** 战斗中按住 **Ctrl + 鼠标左键** 自由拖动（支持锁定位置与屏幕边界限制），并可为狙击模式保存独立外观。
- **实时预览与预设分享：** 在 **Aslain Mod Menu** 中提供与战斗完全一致的 Canvas 实时预览、3 个个人预设槽位和 JSON 导入/导出；也支持通过浏览器打开 [preview/index.html](preview/index.html) 离线调试。
- **10 种语言支持（自动/手动）：** 默认跟随客户端语言（简中、繁中、英、俄、乌、捷、法、波、德、西），也支持在设置菜单中手动切换界面语言。

---

## 使用方法

### 安装

将 **`release/caphhh.RealtimeDispersion&AimTimeRemaining-2.0.2.wotmod`** 复制到游戏目录：

`WorldOfTanks/mods/2.4.2.2/`

安装前请先移除本模组的旧版本文件。仅主 `.wotmod` 为必需文件——原生 Gameface HUD 无需 OpenWG Gameface 或 GUIFlash 即可独立运行。

发布 ZIP 中另附 3 个由第三方独立维护的可选 `.wotmod` 文件：
- **`aslain.modmenu_2.1.22.wotmod`** — 可选，提供游戏内设置面板与实时预览。
- **`net.openwg.gameface_1.2.2.wotmod`** — 可选，Aslain Mod Menu 所需的界面加载器（战斗 HUD 本身不需要）。
- **`gambiter.guiflash_0.6.7.wotmod`** — 可选，当原生 Gameface 视图不可用时的回退文本渲染器。

按需安装即可，或从各自官方页面获取最新版。如果已使用整合包，请在复制前检查已有依赖——每个依赖只保留一份，优先保留较新版本，并删除同名旧版文件（例如旧版 `aslain.modmenu_*.wotmod`）。

### 从源码构建

使用与客户端一致的 **Python 2.7**。在 **`build.json` → `software.python`** 或环境变量 **`WOT_PYTHON27`** 中指定解释器；可选设置 **`game.version`** / **`WOT_VERSION`** 以配合 `--ingame`。

```powershell
python build.py --distribute
```

产物输出到 **`release/`**（`.wotmod`，以及 `--distribute` 时的发布 **`.zip`**）。使用 **`python build.py --ingame`** 可将模组与 `resources/out` 复制到已配置的游戏目录。

---

## 配置说明

### HUD 渲染与五种样式

![五种 HUD 样式对比：上排为 Minimal、Classic、Bracket，下排为 Arc、Ribbon](assets/covers-2.0/hud-styles.png)

主 `.wotmod` 已内置适用于 WoT `2.4.2.2` 的原生 **Gameface（HTML + 2D Canvas）** 战斗 HUD，无需单独安装 OpenWG 加载器。首帧加载期间或视图异常时，会优先自动回退至已安装的 **GUIFlash**，否则回退至 **`GUI.Text`**（两种旧版渲染器仅显示纯数字）。客户端日志 `python.log` 中出现 `Renderer backend=Gameface` 即表示新视图已完成首帧绘制。隐藏战斗界面时 HUD 也会同步隐藏。

内置五种主题及对应快捷预设：

| 样式 | 快捷预设参数 | 排版与视觉特点 |
|------|--------------|----------------|
| **Minimal** *(默认)* | `24 px`，`#EBF8FF`（冰白） | 默认纵向堆叠；左侧带向上填充的竖向缩圈进度条。 |
| **Classic** | `30 px`，`#FFDA88`（暖黄） | 默认纵向堆叠；简洁纯数字显示，无进度条。 |
| **Arc** | `26 px`，`#90F4DE`（薄荷绿） | `Auto` 下横向并排；数字上方带弧形进度条。 |
| **Bracket** | `26 px`，`#C5F5FF`（浅青） | 默认纵向堆叠；两侧带括号框线，无进度条。 |
| **Ribbon** | `24 px`，`#FFE6BB`（奶油白） | `Auto` 下横向并排；深色半透明斜角饰带背景与底部进度条。 |

- 点击 Aslain 菜单中的快捷预设按钮会同时更改样式、字号和文字颜色，并保留 `DISP` / `AIM` 标签开关状态。
- 五种样式的描边和阴影仅作用于数字，`DISP` / `AIM` 标签保持纯净无描边/无阴影（小于 `20 px` 时自动 4 倍超采样以保持清晰）。
- 进度指示条按 `1 / (1 + 剩余秒数)` 填充，秒数归零时填满，用作缩圈收敛的视觉提示，而非已用时间百分比。

### 位置拖动与多语言

- HUD 默认位于屏幕正中。战斗中按住 **Ctrl** 并用**鼠标左键**拖动文字，即可分别保存**街机、狙击、火炮**三套位置。拖动或更换分辨率时，HUD 会自动限制在屏幕范围内。
- 自行火炮的俯视和弹道视角共用火炮位置，直射时使用街机位置。升级时，火炮位置从原街机位置复制一次，之后互不影响。火炮外观沿用街机设置。
- 勾选 **锁定文字位置**（`disable_dragging`）可锁定全部三套位置，不影响数值刷新。
- 设置项、提示文字、模组列表描述与秒数单位默认跟随客户端语言（`auto`），也可以在 Aslain Mod Menu 的「通用」页（或 ModsSettingsAPI / `config.json` 的 `language` 字段）手动切换为 10 种内置语言之一（简体中文、繁体中文、英语、俄语、乌克兰语、捷克语、法语、波兰语、德语、西班牙语），切换后重新打开设置即可生效。中文环境下秒数单位固定为 `s`，保持与数字对齐。

### 游戏内设置、实时预览与预设

如需在游戏内调整设置，请单独安装 **[Aslain Mod Menu](https://github.com/Aslain/modmenu/releases)**（`2.1.22`）与 **OpenWG Gameface**（均为可选第三方组件），在车库打开 **Mod Menu** 并选择 **Realtime Dispersion & Aim Time Remaining**。

- **实时预览：** 左侧在深灰背景上实时渲染与战斗一致的 Canvas 效果；关闭 **循环演示**（`preview_demo`）可进行静态对比。文字、配色、描边与布局改动实时生效；开启状态配色后，归零与倒计时颜色优先于常规文字颜色；关闭平滑过渡不会降低数字刷新频率。
- **分页设置：** 面板分为 **通用**、**文字**、**配色**、**布局**、**预设与视角** 五个标签页。
- **预设与视角：**
  - **个人预设槽（1–3）：** 将当前草稿保存至槽位或读取已保存外观（配置目录下的 `profile-1.json`–`profile-3.json`）。
  - **分享 JSON：** 点击 **导出** 会写入配置目录下的 `appearance.json`；将他人分享的该文件放入配置目录后点击 **导入** 即可加载。仅交换外观，不包含位置、锁定状态、调试日志和刷新频率。
  - **独立狙击外观：** 先调好狙击外观并点击 **设为狙击**，再调整街机外观并点击 **应用**；点击 **读取** 可将狙击快照载入编辑区；点击 **跟随街机** 取消独立狙击外观。这些操作不改变位置。
  - **重置位置：** **立即重置所有视角的位置** 会将街机、狙击和火炮位置同时重置回屏幕中心 `(0, 0)`。
  - **保存槽位、导出、设为狙击、跟随街机和重置位置会立即生效**；读取、导入、快捷预设和常规编辑仅更新草稿，点击 **应用** 保存或 **取消** 放弃。

发布 ZIP 不含旧版 **ModsSettingsAPI** 和 **Mods List**；若仅安装主 `.wotmod` 并配合已有整合包的旧菜单使用，模组仍会自动回退兼容。未安装任何设置菜单时，可在退出游戏后直接编辑 `config.json`。

下载源码后，也可用浏览器打开 [preview/index.html](preview/index.html) 离线体验同一套 Canvas 绘制效果（仅使用示例数据，不会改动游戏配置）。

### 配置文件与配置键

配置文件路径：**`mods/configs/RealtimeDispersion&AimTimeRemaining/config.json`**

| 键 | 类型 | 默认值 | 说明 |
|----|------|--------|------|
| `enabled` | bool | `true` | 通过设置面板内置总开关显示或隐藏 HUD。 |
| `language` | string | `"auto"` | 界面语言：`"auto"`（跟随客户端）或 `"en"`、`"zh_cn"`、`"zh_tw"`、`"ru"`、`"uk"`、`"de"`、`"pl"`、`"fr"`、`"cs"`、`"es"`。 |
| `disable_dragging` | bool | `false` | 锁定所有视角的 HUD 位置，文字仍正常显示。 |
| `hud_style` | string | `"Minimal"` | HUD 主题：`Minimal`、`Classic`、`Arc`、`Bracket`、`Ribbon`。 |
| `minimal_labels` / `label_size` | bool / int | `true` / `14` | 五种样式共用 `DISP` / `AIM` 标签开关，并独立设置标签字号（`8–36` px）。 |
| `hud_layout` / `reverse_order` / `label_gap` | string / bool / number | `"Auto"` / `false` / `6` | `Auto`（`Arc`/`Ribbon` 横排、其余竖排）、`Vertical` 或 `Horizontal`；时间在前；数值与标签间距（`0–32` 像素）。 |
| `line_spacing` | float | `0.02` | 上下排列时的行间距，以屏幕高度比例表示（`0–0.2`）。 |
| `font_family` / `font_weight` / `font_size` | string / int / float | `"Sans"` / `600` / `24` | 字体 `Sans`、`Condensed` 或 `Mono`；字重 `400`/`500`/`600`/`700`；字号 `8–48` px。 |
| `split_time` | bool | `false` | 开启后为缩圈时间独立使用 `time_size`（`8–48`）、`time_weight`（`400–700`）、`time_color` 与 `time_alpha`（`0–1`）。 |
| `show_dispersion` / `show_aim_time` | bool | `true` / `true` | 分别控制是否显示当前散布与剩余缩圈时间。 |
| `decimal_dispersion` / `decimal_aim_time` | int | `3` / `2` | 散布小数位数（`0–6`）与缩圈时间小数位数（`0–4`）。 |
| `show_meters` / `show_seconds` | bool | `false` / `true` | 分别显示散布单位 `m` 与本地化秒数单位。 |
| `text_color_hex` / `text_alpha` / `color` | string / float / `[R,G,B,A]` | `"EBF8FF"` / `1.0` / `[235,248,255,255]` | 六位 RGB 十六进制颜色（优先于 `color` 的 RGB 通道）与不透明度（`0–1`）。 |
| `outline_color` / `outline_width` / `outline_alpha` | string / number / number | `"10181C"` / `3` / `1` | 文字描边颜色（六位 RGB）、粗细（`0–8`）与不透明度（`0–1`）。 |
| `text_shadow` / `text_shadow_alpha` | bool / float | `false` / `0.45` | 阴影开关与阴影不透明度（`0–1`）。 |
| `animations` / `state_colors` | bool | `true` / `false` | 平滑过渡与按状态配色；`ready_color`（`"A1FFCF"`）、`moving_color`（`"FFDA88"`）、`accent_color`（`"A1FFCF"`）控制归零、倒计时和常规指示条颜色。 |
| `preview_demo` | bool | `true` | 在 Aslain 菜单预览区循环演示示例数值。 |
| `slot` / `sniper_profile` | int / object 或 null | `1` / `null` | 当前选中的个人预设槽位（`1–3`）；狙击外观快照（`null` 表示跟随街机）。 |
| `offset_x_arcade` / `offset_y_arcade` / `offset_x_sniper` / `offset_y_sniper` | float | `0.0` | 由 Ctrl+拖动保存的相对屏幕中心偏移（`-0.5` 到 `0.5`；`offset_x`/`offset_y` 为街机镜像）。 |
| `offset_x_arty` / `offset_y_arty` | float | `0.0` | 自行火炮俯视和弹道视角共用的屏幕中心偏移（`-0.5` 到 `0.5`）。 |
| `display_update_interval` | float | `0.033` | HUD 刷新间隔秒数（`0` 表示每帧刷新）。 |
| `font_name` | string | `"default_medium.font"` | 仅 `GUI.Text` 回退使用，可选 `default_small.font`、`default_medium.font`、`default_large.font`。 |
| `debug_aim_logging` / `debug_drag_logging` | bool | `false` / `false` | 向 `python.log` 输出限频的 `[AIM_DEBUG]` / `[DRAG_DEBUG]` 诊断日志。 |

## 更新记录

### 2.0.2

- **修复双炮管车辆的视角识别：** 鞭蛇等双炮管车辆开镜后使用狙击位置与外观，拖动 HUD 不再改变街机位置。
- **新增火炮独立位置：** 俯视和弹道视角共用一套独立位置，升级时从街机位置复制一次。锁定和重置现已覆盖全部三套位置。

### 2.0.1

- **支持在设置菜单中手动切换界面语言：** 在 Aslain Mod Menu「通用」页与 ModsSettingsAPI 中新增「界面语言」（`language`，默认 `"auto"`）下拉框，可在 10 种内置语言间手动切换而无需更改游戏客户端语言；修改后自动重建设置模板并同步更新实时预览的秒数单位。

### 2.0.0

- **使用原生 Gameface（HTML + Canvas）替代 Flash：** 战斗 HUD 全面重构为内置在主 `.wotmod` 中的原生 HTML/Canvas 视图（战斗中无需 OpenWG 加载器），自动兼容回退至 GUIFlash 或 `GUI.Text`，并与战斗界面显隐同步。
- **新增 5 种 HUD 样式与快捷预设：** 提供 `Minimal`、`Classic`、`Arc`、`Bracket`、`Ribbon` 五套主题，支持全样式 `DISP` / `AIM` 标签（独立 `label_size`，小字号 4 倍超采样防光晕），拖动或改变分辨率时自动限制在屏幕内。
- **全面增强外观自定义：** 新增字体/字重、描边、横纵/自动排版、时间文字独立样式、状态配色、单位开关、可选平滑过渡及独立狙击视角外观。
- **Aslain 菜单实时预览与预设管理：** 在 Aslain Mod Menu 中提供分页设置、与离线编辑器（`preview/index.html`）共用的 Canvas 实时预览、3 个个人预设槽位、`appearance.json` 导入导出及一键重置位置。

<details>
<summary>查看历史版本更新记录</summary>

### 2.0.0-alpha.2

- 在 Aslain Mod Menu 2.1.22 中切换样式、选定文字颜色或拖动字号滑杆时，预览图会同步变化。示例固定为 `0.327` 和 `1.24s`，只预览这三项外观设置。
- 点击外观预设可同时选择样式、字号和文字颜色。Minimal 为 24 号冰白，Classic 为 30 号暖黄，Arc 为 26 号薄荷绿。可继续微调，点击“应用”保存或取消并放弃更改。已有位置和精度不变。

### 2.0.0-alpha.1

- 新增可独立运行的 Gameface HUD、三种显示样式、游戏内样式选择及离线预览。保留已有位置和数字精度设置，隐藏战斗界面时同步隐藏 HUD。

### 1.3.0

- **发布 ZIP 提供可选的 Aslain Mod Menu 支持。** 发布 ZIP 包含 4 个独立的 `.wotmod` 文件：本模组，以及由第三方维护的可选组件 GUIFlash 0.6.7、OpenWG Gameface 1.2.2 与 **Aslain Mod Menu 2.1.22**。Aslain Mod Menu 是可选的独立安装项，并非必需——HUD 只需本模组的 `.wotmod` 即可运行。发布 ZIP 不含旧版 `izeberg.modssettingsapi` 和 `me.poliroid.modslistapi` 以避免重复菜单冗余，源码仍保留对旧菜单的自动回退兼容。
- **修复特殊机制车辆的剩余缩圈时间计算。** 移除容易失真的除法反推静止理想散布逻辑，改为直接按引擎公式从当前模式车辆描述符（`__getDetailedVehicleDescriptor()`）、`dispersionInfo[0]` 与 `DualAccuracy.getCurrentDualAccuracyFactor()` 计算静止最小散布。
- **修复双精度/火炮冷却车辆无法归零的问题。** 剩余缩圈时间仅使用主圈散布（`result[0]`），不再混入双精度第二圈散布（`result[2]`），在未冷却与冷却完成状态之间平滑过渡。
- **改进机炮、攻城模式及 WG/Lesta 客户端兼容性。** 正确处理攻城模式切换、机炮连射扩圈与动态瞄准加成，并优先使用 `updateTargetingInfo` 传入的 `aimingTime` 参数及自动识别 WG（`dispersionInfo[5]`）/ Lesta（`dispersionInfo[4]`）槽位布局。

### 1.2.2

- **中文环境下的秒数单位改用 `s`。** 简体中文和繁体中文客户端的剩余缩圈时间统一显示为 `0.31s`，与数字采用相同的字体比例，避免“秒”字宽度不同造成的视觉错位。其他语言继续使用各自的单位，例如俄语的 `сек`。

### 1.2.1

- **原生支持 Aslain Mod Menu。** 两套菜单同时安装时，请在 Aslain 面板调整 HUD 设置。面板提供作者、版本和项目链接。Aslain 不可用时，仍可使用原版 ModsSettingsAPI 和 Mods List。没有设置菜单也可以通过 `config.json` 使用 HUD。
- **为 WoT 2.4.2.1 更新可选依赖。** 发布 ZIP 包含独立第三方文件 GUIFlash 0.6.7、ModsSettingsAPI 1.7.1、Mods List 1.8.0 和 OpenWG Gameface 1.2.2。Aslain Mod Menu 为可选组件，需单独安装。
- **从 1.2.0 升级。** 请保留 `config.json`，切换菜单后街机和狙击模式下的 HUD 位置会继续沿用。移除主插件的旧版 `.wotmod`，各共享依赖只保留一份。

### 1.2.0

- **修复小地图操作误拖文字的问题。** 按住 **Ctrl** 点击小地图时，鼠标轻微移动曾可能改变 HUD 位置。现在只有从 HUD 文字区域按下左键才能开始拖动。从小地图拖过文字时，HUD 会留在原位。
- **新增「锁定文字位置」。** 用 **Ctrl + 鼠标左键** 分别调整街机和狙击模式下的文字位置，再在模组设置中勾选此项，即可同时锁定两套位置。锁定后数值照常刷新。此选项默认关闭，也可在配置文件中将 `disable_dragging` 设为 `true`。
- **界面支持 10 种语言。** 设置项、提示文字、模组列表描述和剩余时间的单位会跟随客户端语言。新增简体中文、繁体中文、俄语、乌克兰语、捷克语、法语、波兰语和西班牙语。其他语言使用英语。
- **简化模组开关。** 移除设置面板中重复的启用选项，统一使用 ModSettingsAPI 内置总开关。升级会保留原有的启用状态和两套 HUD 位置，无需重置配置。

感谢 [@AVPromo](https://github.com/AVPromo) 在 [PR #2](https://github.com/Caph-dev/Realtime-Dispersion-Aim-Time-Remaining/pull/2) 中贡献七种语言的译文，并提出锁定 HUD 位置和精简模组开关的改进。

### 1.1.5

- 修复 WoT `2.4.0.0` 兼容性：客户端把 `AvatarInputHandler.handleMouseEvent(dx, dy, dz)` 改成了 `handleMouseEvent(event)`，导致本 mod 的钩子在转发调用前就抛出异常，进入战斗后鼠标无法控制车辆和镜头。
- 所有钩子改用 `*args`/`**kwargs` 转发客户端调用，今后签名再变只会影响 HUD，不会让客户端功能失效。
- 将目标游戏版本更新为 WoT `2.4.0.0`。

### 1.1.4

- 玩家坦克被摧毁或乘员失效时，立即隐藏并清理 HUD。
- 防止坦克已被击毁后，后续散布刷新回调再次重建 HUD。
- 将目标游戏版本更新为 WoT `2.2.1.1`。

### 1.1.3

- 面向 WoT `2.2.1.0` 重新用 Python 2.7 字节码构建，修复更新后客户端不再正确加载的问题。
- 不再依赖旧式物品组件包装器上的直接 `gun.get(...)` 读取 `shotDispersionAngle` / 缩圈时间，规避 `SoftException('Operation is not allowed')`。
- 在 `python.log` 中增加一次性渲染后端诊断日志，便于后续版本更新后快速排查。
- 将 **`gambiter.guiflash_0.6.3.wotmod`** 作为可选独立组件放入发布 zip，并在 WoT `2.2.1.0+` 上推荐 GUIFlash 渲染后端，以规避旧 `GUI.Text` 回退路径下战斗 HUD 不显示的问题。

### 1.1.2

- 修复在存在旧 ModSettings 数据时，战斗结束或退出游戏后 HUD 位置不保存的问题。
- 全新安装默认 HUD 位置为屏幕正中。
- 从 ModSettings 中移除位置相关选项；位置仅通过拖动调整。

### 1.1.1

- 已跳过。

### 1.1.0

- 模组显示名称改为 **Realtime Dispersion & Aim Time Remaining**。
- 战斗中支持 **Ctrl + 鼠标左键** 拖动 HUD。
- 增加文字颜色、透明度、阴影等显示选项。
- 通过清除默认标签阴影滤镜，修复 Gambiter 默认光晕问题。
- 归一化光标与备用起始路径，提升多客户端下拖动稳定性。
- 修正拖动 Y 轴方向与速度，使文字更精确跟随鼠标。
- 为 **街机**与**狙击**模式分别保存 HUD 偏移。
- 可选 **`debug_drag_logging`**（`[DRAG_DEBUG]`）便于在 `python.log` 中排查拖动问题。

</details>

---

## 依赖、致谢与参考

感谢以下项目的作者与维护者。

### 可选依赖

HUD 可独立运行。以下组件按需安装即可。

- **[GUIFlash](https://github.com/CH4MPi/GUIFlash)** — 原生 Gameface HUD 不可用时，回退到 GUIFlash 渲染文字。
- **[Aslain Mod Menu](https://github.com/Aslain/modmenu)** — 提供游戏内设置、HUD 实时预览和模组列表。
- **[OpenWG Gameface](https://gitlab.com/openwg/wot.gameface/)** — Aslain Mod Menu 所需的界面加载器。
- **[ModsSettingsAPI](https://github.com/izeberg/modssettingsapi)** — 旧版游戏内设置框架。
- **[Mods List](https://gitlab.com/wot-public-mods/mods-list)** — 通过旧版模组列表访问设置。

### 灵感与致谢

- **[NextGen Reticle](https://github.com/VagueDustin/wot-nextgen-reticle)**（作者：[VagueDustin](https://github.com/VagueDustin)）为本模组的 Gameface HUD 渲染方案和 Aslain Mod Menu 实时预览功能提供了灵感。
- **[true-server-reticle](https://github.com/Archie-osu/true-server-reticle)** — 实时散布与剩余缩圈时间的显示方式参考。

### 技术参考

- **[wot-src](https://github.com/izeberg/wot-src)** — 客户端反编译参考（EU 分支）。

## 许可证

本程序为自由软件：您可以在遵循 **GNU 通用公共许可证第 3 版（GPL-3.0）** 的前提下再发布和/或修改。完整条款见仓库根目录的 [`LICENSE`](LICENSE)。

**Copyright (C) 2026 Caphhh** <[caph42@gmail.com](mailto:caph42@gmail.com)>
