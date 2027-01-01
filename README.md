# 星芽村 · StarSprout ｜ MKWord星球

一颗 Roblox 低多边形积木风格的微型星球，以及一座围绕它搭建的单页展示网站。

## 打开网站（本机预览）

1. 双击项目根目录的 [打开网站.bat](打开网站.bat)：它会在本机启动一个只监听 `127.0.0.1` 的静态服务器，并自动打开浏览器。
2. 地址：<http://127.0.0.1:7413/>。如果端口已被占用，说明服务已在运行，直接打开地址即可。
3. 停止服务：关闭最小化的 **StarSprout Web Server** 命令行窗口；也可以在该窗口按 `Ctrl+C`。

也可以手动启动（在项目目录中执行）：

```powershell
python -m http.server 7413 --bind 127.0.0.1
```

> 网站全部使用**相对路径**：除了通过本机服务器，直接双击 `index.html` 也能看到图片；上传到 GitHub Pages 后，无论仓库叫什么、部署在 `/mkword/` 还是其他子路径，都能正常显示。

## 上传到 GitHub Pages

网站里的图片、脚本与下载链接全部是**相对路径**（`assets/web/...`、`renders/...`），不依赖仓库名或部署子路径，因此不需要再把路径改成 `/mkword/`。下面假设仓库名为 `mkword`（用其他名字也可以）：

1. 在 GitHub 新建仓库（例如 `mkword`；不要勾选自动生成 README）。
2. 把本文件夹里的**全部内容**上传到仓库根目录——`index.html` 要在仓库最外层，不要再套一层 `mkword/` 文件夹；`assets/`、`renders/` 必须和 `index.html` 一起上传。用 Git 命令行：

   ```powershell
   cd "D:\my  do\html\mkword"
   git init
   git add -A
   git commit -m "Publish MKWord planet site"
   git branch -M main
   git remote add origin "https://github.com/<你的用户名>/mkword.git"
   git push -u origin main
   ```

3. 打开仓库的 **Settings → Pages**，Build and deployment 的 Source 选 **Deploy from a branch**，Branch 选 **main**、目录选 **/(root)**，点击 **Save**。
4. 等待约 1–2 分钟，访问 `https://<你的用户名>.github.io/<仓库名>/`（仓库名为 `mkword` 时即 `https://<你的用户名>.github.io/mkword/`）。注意要打开 **Pages 地址**，而不是 `github.com` 的仓库文件页面。
5. 注意事项：
   - 站内链接是相对路径，所以仓库改名、使用自定义域名、放到子目录都不需要改代码；只有 `index.html`、`assets/`、`renders/` 保持相对位置即可。
   - 已加入 `.nojekyll`：GitHub Pages 会跳过 Jekyll，让 `.md` 说明、`.blend` 工程与 `scripts/` 等按原文件提供（下载链接不会变成渲染后的网页）。如果用网页拖拽上传，请确认隐藏文件 `.nojekyll` 也在仓库里；缺失时可在仓库页面 **Add file → Create new file**，文件名填 `.nojekyll`，内容留空后提交。
   - 如果图片仍不显示，请在仓库中确认 `assets/web/planet.webp`、`assets/web/stage_08.webp` 等图片文件确实已上传，并确认 `assets` 与 `index.html` 在同一级目录。
   - `打开网站.bat` 只用于 Windows 本机预览，GitHub Pages 上线后不需要运行它。

| 深色首屏 | 浅色首屏 |
| --- | --- |
| ![深色首屏](renders/website_preview_dark.png) | ![浅色首屏](renders/website_preview_light.png) |
| **深色 · 外观设置 drawer** | **浅色 · 外观设置 drawer** |
| ![深色抽屉](renders/website_drawer_dark.png) | ![浅色抽屉](renders/website_drawer_light.png) |
| **移动端首屏（390×844）** | **移动端 drawer** |
| ![移动端首屏](renders/website_mobile_dark.png) | ![移动端抽屉](renders/website_mobile_drawer.png) |

## 网站做了什么

- **左上角品牌**：像素风橡树徽标 + 像素字标「MKWord星球」+ 副标题 `STARSPROUT · 星芽村`。橡树由 112 个像素方块拼成，树冠里藏着一颗橡果；字标为 5×7 点阵自绘字形，`星球` 使用青绿与森林绿。
- **页面正中央**：从 Blender 主镜头渲染的透明底星球（`assets/web/planet.webp`，1700×1700，附 PNG 兜底），带缓慢漂浮、鼠标视差倾斜、虚线轨道、像素小星与星野 canvas。
- **左下角设置按钮**：齿轮 + 「设置」+ 橡木金像素点；点击后从左侧滑出 **drawer**。
- **drawer 三种网页背景**：**浅色 / 深色 / 跟随背景**，使用原生单选控件，选中立即生效并自动记忆。
  - **浅色**：暖纸、橡木与森林绿。**深色**：星夜深蓝、青绿与橡木金。
  - **跟随背景**：按「自动匹配系统外观」实现——读取 `prefers-color-scheme`，系统为浅色就用浅色、系统为深色就用深色；当系统外观变化时，只有当前选中「跟随背景」才会实时切换。状态条会显示“当前跟随背景：系统为浅色/深色，自动匹配中”。
  - 选择会保存到 `localStorage["mkw-theme"]`（`light` / `dark` / `follow`），下次打开自动恢复。
  - 可用 `?theme=light`、`?theme=dark`、`?theme=follow` 在**本次打开时**强制指定外观（不写入存储）；之后在抽屉里重新选择仍会正常保存，便于分享链接或测试。
- **drawer 交互**：右上关闭按钮、点击遮罩、按 `Esc` 均可关闭；`↑` `↓` `←` `→` / `Home` / `End` 切换选项；有焦点陷阱与焦点归还（关闭后回到设置按钮），打开时主内容 `inert` 并锁定页面滚动，`aria-expanded` / `aria-hidden` 保持同步。
- **内容板块**：
  1. **星球档案**：湖畔特色卡 + 4 个数据卡（4.39 最高峰、≈2.8 雪线、−0.83 湖心深度、327,680 三角面）+ 3 个地形卡。
  2. **居民与村庄**：村庄大图灯箱 + Luma、Milo、Pip 三张头像与人物设定卡。
  3. **八步制作**：00 基准 + 01–08 共 9 个可切换步骤，含上一/下一步、进度条、键盘方向键、数据要点与按步骤打开的大图灯箱。
  4. **镜头**：全景 / 村庄 / 湖畔三张图，点击进入 `<dialog>` 灯箱（`Esc`、点背景、关闭按钮）。
  5. **下载**：Blender 工程、制作说明、九步过程图与高清主视觉的直接下载。
- **响应式与无障碍**：1440 桌面与 390 手机宽度均无横向溢出；≤1000px 隐藏顶部胶囊导航；`prefers-reduced-motion` 下关闭动效；图片有替代文本；所有图标为内联 SVG 或 CSS，无外部字体、CDN、统计脚本，离线可用。
- **部署路径**：`styles.css`、`app.js`、全部图片、灯箱大图与下载链接均使用相对路径（如 `assets/web/planet.webp`、`renders/final_hero.png`），可在任意仓库名、任意子路径（包括 `/mkword/`）及本机直接打开时正常显示；CSS 只含内联 data URI，没有外部资源。

## 网站文件结构

```text
roblox_planet/
├─ index.html                    # 页面结构与文字内容（像素字标 SVG 已内嵌）
├─ styles.css                    # 双主题变量、布局、动效与响应式
├─ app.js                        # 主题/drawer、星野 canvas、视差、步骤 tabs、灯箱
├─ .nojekyll                     # GitHub Pages：关闭 Jekyll，按原文件提供下载
├─ 打开网站.bat                  # Windows 一键启动本机预览
├─ assets/web/
│  ├─ planet.webp / planet.png   # 透明底星球主视觉（PNG 为兜底）
│  ├─ hero_full.webp、closeup_*.webp、stage_00–08.webp、avatar_*.webp、contact_sheet.webp
│  ├─ favicon.svg、oak_tree.svg  # 站点图标与固定配色橡树
│  ├─ mkword_inline.svg          # 内嵌字标的生成源（oak_tree_inline.svg 同为构建中间件）
│  └─ planet_cutout.png          # 透明渲染原图，供 make_web_assets.py 重新裁切
├─ scripts/make_web_assets.py    # 从 renders/ 生成全部网站图片（需 Pillow）
├─ scripts/make_brand_svgs.py    # 生成像素橡树、MKWord 字标与 favicon
└─ renders/website_*.png         # 网站实际截图（1440×1000 与 390×844）
```

网站运行只使用 `index.html`、`styles.css`、`app.js` 与 `assets/web/`。`renders/` 存放可下载的原高清渲染图与网站截图；`星芽村_StarSprout_Planet.blend`、制作说明 Markdown 也作为下载项由网站链接。

## 星球作品

- **最终主视觉（2000×2000）**：[renders/final_hero.png](renders/final_hero.png)
- **00–08 九步过程总览**：[renders/星芽村_八步制作过程.png](renders/星芽村_八步制作过程.png)
- **村庄低机位近景**：[renders/closeup_village.png](renders/closeup_village.png)
- **湖畔水面近景**：[renders/closeup_lake.png](renders/closeup_lake.png)
- **可编辑 Blender 工程**：[星芽村_StarSprout_Planet.blend](星芽村_StarSprout_Planet.blend)
- **完整制作说明（设计与八步拆解）**：[星芽村_制作说明.md](星芽村_制作说明.md)

### 八步与文件对应

| 步骤 | 要求 | 单张渲染 |
| --- | --- | --- |
| 01 | 一些倒角，增加受光面 | [01_bevel.png](renders/stages/01_bevel.png) |
| 02 | 明确主光，保留暗部 | [02_key_light.png](renders/stages/02_key_light.png) |
| 03 | 加强接触位置的层次 | [03_contact.png](renders/stages/03_contact.png) |
| 04 | 区分一下粗糙度与反射 | [04_materials.png](renders/stages/04_materials.png) |
| 05 | 为水面添加波纹、反射与边缘过渡 | [05_water.png](renders/stages/05_water.png) |
| 06 | 统一风格，拉开疏密 | [06_style_density.png](renders/stages/06_style_density.png) |
| 07 | 统一冷暖与饱和度 | [07_color_grade.png](renders/stages/07_color_grade.png) |
| 08 | 开远近补足局部光 | [08_local_lights.png](renders/stages/08_local_lights.png) |

另附 [00_blockout.png](renders/stages/00_blockout.png) 作为倒角前的白模基准。

工程由 `scripts/` 中的 Blender Python 脚本程序化搭建，使用 Blender 5.3.1 + Cycles（本机 OptiX），所有渲染、倒角、材质、灯光与合成节点都真实保留在工程里。
