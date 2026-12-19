# Realtime Dispersion & Aim Time Remaining

**中文文档:** [README.zh-CN.md](README.zh-CN.md)

**WGMODS Link:** [wgmods.net/7612/](https://wgmods.net/7612/)

## Description

A World of Tanks client mod that displays **realtime gun dispersion** and **aim time remaining** (seconds) near the crosshair.

Starting with **v2.0.0**, the battle HUD renders natively with WoT’s **Gameface (HTML + Canvas)** engine instead of Flash—running standalone with no external UI loader required, while automatically falling back to **GUIFlash** or `GUI.Text` if needed. Optional in-game configuration and live preview are supported via **Aslain Mod Menu** (with legacy **ModsSettingsAPI** fallback).

![Realtime Dispersion & Aim Time Remaining 2.0 — Minimal HUD with mint accents](assets/covers-2.0/04-minimal-mint.png)

### Key Features

- **Native HTML/Canvas HUD (Gameface):** Crisp rendering for WoT `2.4.2.2` built directly into the main `.wotmod`, with automatic fallback to GUIFlash / `GUI.Text` and battle UI visibility sync.
- **5 HUD Styles & Quick Presets:** `Minimal`, `Classic`, `Arc`, `Bracket`, and `Ribbon`, with optional `DISP` / `AIM` labels (independent label size, supersampled for clarity).
- **Rich Appearance Customization:** Typeface (`Sans`, `Condensed`, `Mono`), weight, size, outline, shadow, opacity, horizontal/vertical layout, unit toggles, separate aim-time styling, state colors (counting down vs. fully aimed), and optional smooth transitions.
- **Independent Arcade, Sniper & Artillery Positions:** Drag freely in battle with **Ctrl + Left Click** (position-lockable and clamped on screen), plus separate visual appearance for Sniper mode.
- **Live In-Game Preview & Profiles:** Configure in **Aslain Mod Menu** with a real-time Canvas preview, 3 personal profile slots, and shareable JSON import/export—or test offline via [preview/index.html](preview/index.html).
- **10 Languages:** Automatically matches the client language (EN, ZH-CN, ZH-TW, RU, UK, CS, FR, PL, DE, ES), or manually override the UI language directly in the mod settings menu.

---

## Usage

### Install

Copy **`release/caphhh.RealtimeDispersion&AimTimeRemaining-2.0.2.wotmod`** into your game folder:

`WorldOfTanks/mods/2.4.2.2/`

Remove any older copy of this mod before installing. Only this mod’s `.wotmod` is required—the native Gameface HUD runs standalone without OpenWG Gameface or GUIFlash.

The release ZIP also includes three optional, separately maintained third-party `.wotmod` files:
- **`aslain.modmenu_2.1.22.wotmod`** — optional in-game settings panel & live preview.
- **`net.openwg.gameface_1.2.2.wotmod`** — UI loader required by Aslain Mod Menu (not required for the battle HUD itself).
- **`gambiter.guiflash_0.6.7.wotmod`** — optional fallback text renderer if Gameface is unavailable.

Install only the optional components you need, or download their latest releases from their official pages. If you use a mod pack, keep only one copy of each dependency, retain any newer version, and remove older duplicates (such as older `aslain.modmenu_*.wotmod` files).

### Build from source

Use **Python 2.7** (same major version as the game’s embedded Python). Set **`build.json` → `software.python`** or **`WOT_PYTHON27`**; optionally set **`game.version`** / **`WOT_VERSION`** for `--ingame`.

```powershell
python build.py --distribute
```

Artifacts land in **`release/`** (`.wotmod` and, with `--distribute`, the release **`.zip`**). Use **`python build.py --ingame`** to copy the mod and `resources/out` into a configured game folder.

---

## Configuration

### HUD Rendering & Styles

![Five HUD styles: Minimal, Classic and Bracket above; Arc and Ribbon below](assets/covers-2.0/hud-styles.png)

The main `.wotmod` includes a native **Gameface (HTML + 2D Canvas)** battle HUD for WoT `2.4.2.2` and needs no OpenWG loader. While the first frame loads or if the Gameface view fails, it automatically falls back to **GUIFlash** (if installed) or **`GUI.Text`**; both legacy renderers display plain numbers. Check for `Renderer backend=Gameface` in `python.log` to confirm the native view has drawn its first frame. Hiding the battle interface also hides the HUD.

Five themes and matching quick presets are built in:

| Style | Quick Preset | Layout & Visual Details |
|-------|--------------|-------------------------|
| **Minimal** *(default)* | `24 px`, `#EBF8FF` (ice white) | Stacked by default; vertical progress rail on the left that fills upward. |
| **Classic** | `30 px`, `#FFDA88` (amber) | Stacked by default; clean numbers only, no progress bar. |
| **Arc** | `26 px`, `#90F4DE` (mint) | Side-by-side in `Auto` layout; curved progress arc above the numbers. |
| **Bracket** | `26 px`, `#C5F5FF` (pale cyan) | Stacked by default; framing side brackets, no progress bar. |
| **Ribbon** | `24 px`, `#FFE6BB` (cream) | Side-by-side in `Auto` layout; dark translucent ribbon with bottom progress bar. |

- Clicking a quick preset in Aslain Mod Menu sets style, font size, and text color together while preserving `DISP` / `AIM` label visibility.
- In all five styles, outlines and shadows apply only to the numbers; `DISP` and `AIM` labels stay plain (and small labels `< 20 px` are 4× supersampled for sharp rendering).
- Progress indicators fill according to `1 / (1 + seconds)` (reaching full at `0.0s`), serving as a visual convergence cue rather than a percentage of elapsed time.

### Positioning & Language

- The HUD starts at the center of the screen. In battle, hold **Ctrl** and drag the text with the **left mouse button** to save separate **Arcade**, **Sniper** and **Artillery** positions. The HUD stays within screen bounds when dragged or resized.
- The overhead and trajectory views share the Artillery position. Direct fire uses Arcade. On upgrade, Artillery copies the Arcade position once; subsequent moves are independent. Artillery uses the Arcade appearance.
- Turn on **Disable mouse dragging** (`disable_dragging`) to lock all three positions without hiding the HUD.
- Settings, tooltips, the mod list description, and the seconds suffix follow the client language by default (`auto`), or you can manually pick any of the 10 supported languages (**Language** dropdown under **General** in Aslain Mod Menu / ModsSettingsAPI, or `"language"` in `config.json`): English, Simplified Chinese, Traditional Chinese, Russian, Ukrainian, Czech, French, Polish, German, and Spanish. Reopen the settings menu after switching. Chinese clients use `s` for seconds to keep digits aligned.

### In-Game Settings, Live Preview & Profiles

To adjust settings in-game, install **[Aslain Mod Menu](https://github.com/Aslain/modmenu/releases)** (`2.1.22`) and **OpenWG Gameface** separately (both optional), open **Mod Menu** in the garage, and select **Realtime Dispersion & Aim Time Remaining**.

- **Live Preview:** The left panel previews the exact battle Canvas renderer on a dark background. Turn off **Loop sample** (`preview_demo`) for a static comparison. Typography, colors, outlines, and layout update immediately; when state colors are enabled, they override individual text colors. Turning off smooth transitions does not slow numeric updates.
- **Tabbed Controls:** Organized into **General**, **Typography**, **Colors**, **Layout**, and **Profiles**.
- **Profiles:**
  - **Personal slots (1–3):** Store the current draft or recall a saved look (`profile-1.json`–`profile-3.json` in the config folder).
  - **Share JSON:** **Export** writes `appearance.json` in the config folder; place a shared file there and click **Import** to load it. Only appearance is shared—positions, drag lock, debug flags, and refresh interval are excluded.
  - **Independent Sniper look:** Tune your sniper look first and click **Capture**, then adjust your arcade look and **Apply**. **Recall** loads the saved sniper snapshot into the editor; **Link** makes sniper follow arcade again. Positions always remain independent.
  - **Reset positions:** **Center all views now** resets Arcade, Sniper and Artillery offsets to `(0, 0)`.
  - **Store, Export, Capture, Link, and Center act immediately.** Recall, Import, quick presets, and normal edits stay in the draft until you click **Apply** or **Cancel**.

Legacy **ModsSettingsAPI** and **Mods List** are not bundled in the release ZIP, but the mod still falls back to them automatically when installed alongside an existing mod pack. Without any menu, edit `config.json` while the game is closed.

You can also open [preview/index.html](preview/index.html) from a local checkout in any browser to test the same Canvas renderer offline with sample data (it never modifies game settings).

### Configuration file & keys

File path: **`mods/configs/RealtimeDispersion&AimTimeRemaining/config.json`**

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `enabled` | bool | `true` | Built-in switch to show or hide the HUD. |
| `language` | string | `"auto"` | UI language: `"auto"` (follow client) or `"en"`, `"zh_cn"`, `"zh_tw"`, `"ru"`, `"uk"`, `"de"`, `"pl"`, `"fr"`, `"cs"`, `"es"`. |
| `disable_dragging` | bool | `false` | Lock all HUD positions without hiding the HUD. |
| `hud_style` | string | `"Minimal"` | Theme: `Minimal`, `Classic`, `Arc`, `Bracket`, or `Ribbon`. |
| `minimal_labels` / `label_size` | bool / int | `true` / `14` | Show `DISP` / `AIM` labels across all five styles and set their size (`8–36` px). |
| `hud_layout` / `reverse_order` / `label_gap` | string / bool / number | `"Auto"` / `false` / `6` | `Auto` (`Arc`/`Ribbon` horizontal, others vertical), `Vertical`, or `Horizontal`; show aim time first; gap between value and label (`0–32` px). |
| `line_spacing` | float | `0.02` | Vertical spacing as a fraction of screen height (`0–0.2`) for stacked rows. |
| `font_family` / `font_weight` / `font_size` | string / int / float | `"Sans"` / `600` / `24` | `Sans`, `Condensed`, or `Mono`; weight `400`, `500`, `600`, or `700`; size `8–48` px. |
| `split_time` | bool | `false` | Style aim time independently via `time_size` (`8–48`), `time_weight` (`400–700`), `time_color`, and `time_alpha` (`0–1`). |
| `show_dispersion` / `show_aim_time` | bool | `true` / `true` | Toggle the dispersion readout and remaining aim-time readout. |
| `decimal_dispersion` / `decimal_aim_time` | int | `3` / `2` | Decimal places for dispersion (`0–6`) and aim time (`0–4`). |
| `show_meters` / `show_seconds` | bool | `false` / `true` | Append `m` to dispersion and the localized seconds suffix to aim time. |
| `text_color_hex` / `text_alpha` / `color` | string / float / `[R,G,B,A]` | `"EBF8FF"` / `1.0` / `[235,248,255,255]` | Six-digit RGB hex color (overrides `color` RGB) and opacity (`0–1`). |
| `outline_color` / `outline_width` / `outline_alpha` | string / number / number | `"10181C"` / `3` / `1` | Text outline RGB hex, width (`0–8`), and opacity (`0–1`). |
| `text_shadow` / `text_shadow_alpha` | bool / float | `false` / `0.45` | Enable drop shadow behind numbers and set shadow opacity (`0–1`). |
| `animations` / `state_colors` | bool | `true` / `false` | Smooth visual transitions; override colors by aiming state using `ready_color` (`"A1FFCF"`), `moving_color` (`"FFDA88"`), and `accent_color` (`"A1FFCF"`). |
| `preview_demo` | bool | `true` | Loop sample dispersion and countdown values in the Aslain menu preview. |
| `slot` / `sniper_profile` | int / object or null | `1` / `null` | Selected personal profile slot (`1–3`); saved Sniper appearance snapshot (`null` follows Arcade). |
| `offset_x_arcade` / `offset_y_arcade` / `offset_x_sniper` / `offset_y_sniper` | float | `0.0` | Saved screen-center offsets (`-0.5` to `0.5`) updated by Ctrl+dragging (`offset_x`/`offset_y` mirror Arcade). |
| `offset_x_arty` / `offset_y_arty` | float | `0.0` | Screen-center offsets (`-0.5` to `0.5`) shared by the overhead and trajectory views of SPGs. |
| `display_update_interval` | float | `0.033` | Minimum seconds between HUD updates (`0` = every frame). |
| `font_name` | string | `"default_medium.font"` | `GUI.Text` fallback only: `default_small.font`, `default_medium.font`, `default_large.font`. |
| `debug_aim_logging` / `debug_drag_logging` | bool | `false` / `false` | Write throttled `[AIM_DEBUG]` / `[DRAG_DEBUG]` diagnostics to `python.log`. |

## Changelog

### 2.0.2

- **Fixed dual- and twin-gun aiming:** Zooming in on vehicles such as the Serpente now uses the Sniper HUD position and appearance. Dragging while zoomed in no longer moves the Arcade HUD.
- **Independent Artillery position:** Overhead and trajectory views share a separate position, initially copied from Arcade on upgrade. The position lock and reset now cover all three positions.

### 2.0.1

- **Manual UI language selector:** Added a **Language** dropdown (`language`, default `"auto"`) in Aslain Mod Menu (**General** tab) and ModsSettingsAPI to manually override the interface language among all 10 supported languages without changing the WoT client language. Rebuilds the settings menu template automatically when changed and previews localized seconds units live.

### 2.0.0

- **Native Gameface (HTML + Canvas) HUD replacing Flash:** Rebuilt the battle HUD using WoT’s native HTML/Canvas Gameface renderer bundled directly in the main `.wotmod` (no OpenWG loader needed in battle), with automatic fallback to GUIFlash or `GUI.Text` and battle UI visibility sync.
- **Five HUD styles & quick presets:** Added `Minimal`, `Classic`, `Arc`, `Bracket`, and `Ribbon` themes with optional `DISP` / `AIM` labels (independent `label_size`, 4× supersampled for small sizes) and screen-bounds clamping when dragged or resized.
- **Deep visual customization:** Added typeface/weight selection, text outlines, horizontal/vertical/auto layouts, independent aim-time styling, state-based colors, unit toggles, optional smooth transitions, and separate Sniper appearance support.
- **Aslain Mod Menu live preview & profiles:** Added a tabbed Aslain settings panel with a live Canvas preview (shared with the offline browser editor `preview/index.html`), 3 personal profile slots, shareable `appearance.json` import/export, and one-click position reset.

<details>
<summary>Previous releases</summary>

### 2.0.0-alpha.2

- In Aslain Mod Menu 2.1.22, the preview updates when you change the style, pick a text color or move the font size slider. It shows those three settings using fixed samples `0.327` and `1.24s`.
- Pick a preset for style, size and color together. Minimal uses ice white at 24, Classic uses amber at 30 and Arc uses mint at 26. Fine-tune the result, then Apply to save or Cancel to discard. Positions and decimal precision are preserved.

### 2.0.0-alpha.1

- Added a standalone Gameface HUD with three styles, in-game style selection and an offline preview. Existing positions and numeric precision are preserved. Hiding the battle interface also hides the HUD.

### 1.3.0

- **Optional Aslain Mod Menu support in the release ZIP.** The distribution ZIP includes four separate `.wotmod` files: this mod and the optional third-party GUIFlash 0.6.7, OpenWG Gameface 1.2.2, and **Aslain Mod Menu 2.1.22**. Aslain Mod Menu is an optional separate install and is not required—only this mod's `.wotmod` is needed for the HUD. Legacy `izeberg.modssettingsapi` and `me.poliroid.modslistapi` are not included in the ZIP to avoid duplicate menus, while runtime fallback support remains intact for mod packs that still use them.
- **Fixed remaining aim time calculation for special vehicle mechanics.** Removed the fragile reverse-division ideal dispersion estimate and now calculate stationary ideal dispersion directly from the active vehicle descriptor (`__getDetailedVehicleDescriptor()`), `dispersionInfo[0]`, and `DualAccuracy.getCurrentDualAccuracyFactor()`.
- **Fixed gun-cooling / dual-accuracy vehicles getting stuck above `0.0s`.** Remaining aim time now uses the primary reticle dispersion (`result[0]`) instead of mixing in the outer dual-accuracy angle (`result[2]`), and transitions smoothly between uncooled and cooled states.
- **Improved accuracy for autocannons, siege-mode vehicles, and WG/Lesta clients.** Siege-mode state changes, autocannon burst dispersion, dynamic aiming boosters, and both WG (`dispersionInfo[5]`) and Lesta (`dispersionInfo[4]`) aiming-time layouts are now handled accurately by prioritizing the `updateTargetingInfo` `aimingTime` argument.

### 1.2.2

- **Use `s` for seconds in Chinese.** Simplified and Traditional Chinese clients now display remaining aim time as `0.31s`, keeping the unit aligned with the digits. Other languages retain their own units, such as `сек` in Russian.

### 1.2.1

- **Native Aslain Mod Menu support.** When both menus are installed, use Aslain’s panel to change the HUD settings. It shows the mod author, version and project link. If Aslain is unavailable, the original ModsSettingsAPI and Mods List integration remains available. The HUD still works with `config.json` alone.
- **Updated optional dependencies for WoT 2.4.2.1.** The release ZIP includes separate third-party files GUIFlash 0.6.7, ModsSettingsAPI 1.7.1, Mods List 1.8.0 and OpenWG Gameface 1.2.2. Aslain Mod Menu is optional and installed separately.
- **Upgrading from 1.2.0.** Keep your `config.json`. Switching menus preserves the arcade and sniper HUD positions. Remove the older main `.wotmod` and keep only one copy of each shared dependency.

### 1.2.0

- **Fixed accidental HUD movement when using the minimap.** A slight mouse movement during a **Ctrl + click** on the minimap could shift the HUD. A drag now starts only when you press the left mouse button over the HUD text. Dragging from the minimap across the text leaves it in place.
- **Added a HUD position lock.** Use **Ctrl + left drag** to position the text separately in arcade and sniper modes, then select **Disable mouse dragging** in the mod settings to lock both positions. The values keep updating while locked. The lock is off by default. You can also enable it by setting `disable_dragging` to `true` in the configuration file.
- **The interface now supports 10 languages.** Settings, tooltips, the mod list description and the seconds suffix follow the game client’s language. This release adds Simplified Chinese, Traditional Chinese, Russian, Ukrainian, Czech, French, Polish, German and Spanish. Other languages use English.
- **Simplified the on/off controls.** Use the built-in ModSettingsAPI switch to show or hide the HUD. The duplicate checkbox is gone. Upgrading preserves your previous on/off setting and both HUD positions without a configuration reset.

Thank you to [@AVPromo](https://github.com/AVPromo) for contributing seven translations and proposing the HUD position lock and the single on/off switch in [PR #2](https://github.com/Caph-dev/Realtime-Dispersion-Aim-Time-Remaining/pull/2).

### 1.1.5

- Fix WoT `2.4.0.0` compatibility: the client changed `AvatarInputHandler.handleMouseEvent(dx, dy, dz)` into `handleMouseEvent(event)`, which made the mod's hook raise before forwarding the call and left the mouse unable to steer the vehicle or camera in battle.
- Forward every hooked client call with `*args`/`**kwargs` so a future signature change degrades the HUD instead of breaking the client.
- Update the target game version to WoT `2.4.0.0`.

### 1.1.4

- Hide and tear down the HUD immediately when the player's vehicle is destroyed or crew is deactivated.
- Prevent later dispersion refresh callbacks from recreating the HUD while the player vehicle is dead.
- Update the target game version to WoT `2.2.1.1`.

### 1.1.3

- Fix WoT `2.2.1.0` compatibility by rebuilding the package as Python 2.7 bytecode for the new game version.
- Avoid `SoftException('Operation is not allowed')` from legacy item component wrappers by no longer depending on direct `gun.get(...)` access for `shotDispersionAngle` / aiming time reads.
- Add one-time renderer backend diagnostics to `python.log` to speed up post-update troubleshooting.
- Include **`gambiter.guiflash_0.6.3.wotmod`** in the release zip as an optional separate install and recommend the GUIFlash backend on WoT `2.2.1.0+`, where the legacy `GUI.Text` fallback can fail to show the in-battle HUD.

### 1.1.2

- Fix HUD position not persisting after battle/game exit when old ModSettings data exists.
- Set the default HUD position for fresh installs to the screen center.
- Remove position options from ModSettings; HUD position is now drag-only.

### 1.1.1

- Skipped.

### 1.1.0

- Rename mod display name to **Realtime Dispersion & Aim Time Remaining**.
- Add HUD drag support during battle with **Ctrl + Left Mouse**.
- Add visual options: text color, alpha, and shadow toggle.
- Fix Gambiter default halo issue by clearing default label shadow filter.
- Improve drag reliability across clients with normalized-cursor handling and fallback start path.
- Fix drag Y-axis direction and drag speed matching (text now follows mouse movement precisely).
- Add independent HUD offsets for **Arcade** and **Sniper** modes.
- Add optional **`debug_drag_logging`** (`[DRAG_DEBUG]`) for troubleshooting in `python.log`.

</details>

---

## Dependencies, acknowledgments & references

Thanks to the authors and maintainers of the following projects.

### Optional Dependencies

The HUD runs standalone. Install these components only if you need their features.

- **[GUIFlash](https://github.com/CH4MPi/GUIFlash)** — fallback text renderer if the native Gameface HUD is unavailable.
- **[Aslain Mod Menu](https://github.com/Aslain/modmenu)** — in-game settings, live HUD preview and mod list.
- **[OpenWG Gameface](https://gitlab.com/openwg/wot.gameface/)** — UI loader required by Aslain Mod Menu.
- **[ModsSettingsAPI](https://github.com/izeberg/modssettingsapi)** — legacy in-game settings framework.
- **[Mods List](https://gitlab.com/wot-public-mods/mods-list)** — access to settings through the legacy mod list.

### Inspiration & Acknowledgments

- **[NextGen Reticle](https://github.com/VagueDustin/wot-nextgen-reticle)** by [VagueDustin](https://github.com/VagueDustin) inspired our Gameface HUD rendering and live preview in Aslain Mod Menu.
- **[true-server-reticle](https://github.com/Archie-osu/true-server-reticle)** — a reference for how to display live dispersion and remaining aim time.

### Technical References

- **[wot-src](https://github.com/izeberg/wot-src)** — decompiled client reference (EU branch).

## License

This program is free software: you can redistribute it and/or modify it under the terms of the **GNU General Public License v3.0** as published by the Free Software Foundation. See the [`LICENSE`](LICENSE) file.

**Copyright (C) 2026 Caphhh** <[caph42@gmail.com](mailto:caph42@gmail.com)>
