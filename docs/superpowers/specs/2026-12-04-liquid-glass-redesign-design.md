# 设计规格：Liquid Glass 双主题改版（macOS 毛玻璃 + 黑曜棱镜）

- 日期：2026-12-04
- 站点：https://1193700079.github.io/（仓库 `1193700079.github.io/`，Jekyll + GitHub Actions）
- 状态：已获用户批准（方案级）。批准记录：用户在主题范围（浅色 macOS 玻璃为默认 + 深色棱镜手动切换）与改版范围（首页 + CV + 博客全套）两个决策点均选择推荐项，随后批准完整设计。

## 1. 目标与约束

### 目标
1. 将站点整体视觉从"浅色纸面编辑风"迁移到 **macOS 液态玻璃（Liquid Glass）** 设计语言。
2. 提供 **深色黑曜棱镜（Smoked Obsidian / Obsidian Prism 风格）** 主题，手动切换，localStorage 持久化。
3. 首页、CV、博客三套布局视觉统一，同一玻璃系统。
4. 内容、URL 路由、双语切换、CI 校验契约 **零改动**。

### 硬约束（不可违反）
- `scripts/check_site.py` 的全部断言保持通过：文章正文 `<!-- article-body:start/end -->` 区内 SHA-256 不变；`POST_PATHS`（/rl-diffusion-survey.html、/leapquant.html、/qwen-sft-6x.html）保留；每页恰好 1 个 h1；index/cv 必含文案（"including cached tokens"、"含缓存"、"Voxora"、"Xcoder"、CV 页模型名 "MiniMax H3"、"Qwen-Image 2.1"、"Qwen3.8-27B"、"Qoder"、"Qwen3.6-35B-A3B"、"智慧绿通"、日期 2025.02/2024.12/2024.03/2023.08）；全站无重复 ID；本地链接与锚点全部有效。
- `_data/profile.json`、`_data/blog.json` 内容不改。
- 不引入前端框架/构建链（React/Next/Vite/Tailwind 均不引入）；改动文件仅为现有产物的 CSS/JS/布局层。
- CI required outputs 文件名不变：`assets/profile/profile.css`、`assets/profile/profile.js`、`assets/profile/portrait.jpg`、`assets/css/main.css`。
- 打印规则保持 A4 白底无 blur。
- `prefers-reduced-motion: reduce` 时所有动画关闭。
- 旧 Hexo 遗留 `dist/`、`css/`、`js/`、`images/` 不受影响（profile 布局不加载它们）。
- 性能纪律（借鉴 obsidian-prism 的零退化工程）：无持续 requestAnimationFrame；背景动效用纯 CSS transform/opacity（GPU 合成）；空闲时 GPU 不工作。
- 只借鉴 obsidian-prism 的视觉理念（GPL-3.0），不搬运其代码。

## 2. 背景层

- 固定全视口 `body::before`（`position: fixed; inset: 0; z-index: -1`）承载 mesh 渐变。
- 浅色主题：4 个大型 radial-gradient 色斑——macOS 系统蓝（约 #6aa6ff）、靛紫（约 #9d8cff）、青绿（约 #6fd8c8）、暖粉（约 #ffb3c8），低饱和低不透明度（0.28–0.42），底色 #eef3f8。
- 深色主题：smoked obsidian 底 #0b0d12，冷蓝 aurora #2f4dff + 紫 #7b5cff + 青 #22d3ee 色斑（0.10–0.18）。
- 漂移动画：背景色斑用 `background-position` 或额外色层的 transform 缓慢移动，周期 60s 以上，`animation-play-state` 默认 running；`prefers-reduced-motion` 下停。
- 噪点 dither 层：`body::after` 叠加一张 128×128 SVG feTurbulence 数据 URI 噪点，opacity 0.02–0.03，mix-blend 默认，用于消除暗部渐变 banding。
- mesh 渐变随主题切换（`html[data-theme]` 选择器控制 body::before/::after 的 background 与 color），0.6s 过渡（background-image 不可过渡则用两层 opacity 交叉淡入淡出：`.bg-light`/`.bg-dark` 两个固定层叠放，主题切换只动 opacity——这是最终采用方案，保证过渡平滑且 GPU 合成）。

## 3. 玻璃表面系统

### 配方（浅色主题）
```css
.glass {
  background: rgba(255, 255, 255, 0.55);
  -webkit-backdrop-filter: blur(24px) saturate(1.5);
  backdrop-filter: blur(24px) saturate(1.5);
  border: 1px solid rgba(255, 255, 255, 0.65);
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.7),   /* 顶部 specular 亮线 */
    0 10px 30px rgba(30, 50, 90, 0.10), 0 2px 8px rgba(30, 50, 90, 0.06);
  border-radius: 16px;
}
```

### 配方（深色棱镜主题）
```css
html[data-theme="dark"] .glass {
  background: rgba(18, 18, 24, 0.62);
  backdrop-filter: blur(24px) saturate(1.3);
  border: 1px solid rgba(140, 160, 255, 0.22);   /* 冷色棱镜描边 */
  box-shadow:
    inset 0 1px 0 rgba(160, 180, 255, 0.18),
    0 12px 32px rgba(0, 0, 0, 0.45);
}
```
- 深色主题的分隔线与强调处用青→紫 conic/linear 渐变棱镜高光（致敬切面水晶条），仅用于：区块编号下划线、项目卡顶部 hairline、hover 态边框。
- 回退：`@supports not ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px)))` 时 `.glass` 用不透明底（浅色 #ffffff、深色 #14161c），不破坏排版。

### 文字对比度保底
- 浅色主题玻璃底不透明度 ≥ 0.55（白雾）；正文 ink #1c2733。
- 深色主题正文 #e8ebf4，muted #a6adc4。
- 所有玻璃面板上的文字不依赖背景色直接对比（WCAG 思路：不透明回退时依然可读）。

## 4. 组件清单

作用域：`.glass-site` 类挂在 `<body>`（profile 与 blog 布局都加），所有玻璃选择器限定在此作用域内，避免污染 Academic Pages 旧组件。

| 组件 | 浅色 | 深色 | 行为 |
|---|---|---|---|
| 顶栏 header | 全宽玻璃条，sticky，blur 24 | smoked 玻璃 | 现有 menu/nav/切换按钮组保留 |
| 侧栏 profile-aside | 玻璃面板（头像、角色、地点、公司、链接、"Building across research and practice."） | 同上 | sticky 行为不变 |
| metrics 3 格 | 玻璃 tile，大数字 Newsreader | 棱镜描边 tile | 无 |
| focus 2×2 网格 | 玻璃 tile | 同上 | 无 |
| 项目卡 Voxora/Xcoder | 玻璃卡，hover translateY(-4px) + 阴影加深 | 同上 | 链接/标签/highlights 结构不变 |
| publication AAAI | 玻璃卡，venue 列保留 | 同上 | 无 |
| 经历/教育 timeline | 玻璃行，日期列保留 | 同上 | 无 |
| contact 区 | 玻璃面板 | 同上 | 无 |
| 博客 site-header | 玻璃条（现有 blur 12 升级为 24） | 同上 | 无 |
| 博客文章卡 / TOC 侧栏 / 正文容器 | 玻璃 tile | 同上 | 正文排版与 article-body 区不动 |
| 按钮（primary/ghost） | 白玻璃胶囊，顶部镜面高光，:active scale(0.98) | smoked 胶囊 | 打印/菜单/切换 |
| 主题切换按钮 | 太阳/月亮 SVG 图标，aria-label + title | 同 | 见 §5 |
| 入场动画 | IntersectionObserver 触发，300ms opacity+translateY(12px)，缓出 | 同 | reduced-motion 关闭；元素默认可见（JS 失败不破相） |

字体：Newsreader 衬线标题 + DM Sans 正文不变。强调色：浅色主题从墨绿 #176447 迁移到 macOS 系统蓝紫（accent #3b82f6 → 渐变 #6366f1），favicon 与 "ry." 字标保留绿/原色不动（CI 不检查颜色，但保持品牌连续性）。

## 5. 主题切换机制

- 属性：`html[data-theme="light" | "dark"]`。
- 默认值：跟随 `prefers-color-scheme`；用户手动切换后写入 `localStorage('profile-theme')`。
- 内联恢复脚本（放在每个布局 `<head>` 的 CSS link 之前，与现有 profile-language 恢复脚本同位置同模式）：
```js
(function () {
  var t = null;
  try { t = localStorage.getItem('profile-theme'); } catch (e) {}
  if (t !== 'light' && t !== 'dark') {
    t = (window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches) ? 'dark' : 'light';
  }
  document.documentElement.setAttribute('data-theme', t);
  var m = document.querySelector('meta[name="theme-color"]');
  if (m) m.setAttribute('content', t === 'dark' ? '#0b0d12' : '#eef3f8');
})();
```
  - `meta[name=color-scheme]` 固定为 `light dark`（两种主题都被声明，浏览器 UI 自适应）。
- 切换函数（`profile.js` 增加；博客页用布局内联小脚本，避免为博客单独建 JS 文件）：点击 → 翻转 `data-theme` → 写 localStorage（try/catch，Safari 隐私模式静默失败）→ 更新 theme-color meta。
- 按钮位置：顶栏切换组（profile 页在 language-button 旁；博客列表/正文页在 site-header 右侧）。SVG 图标内联，不新增图片资源。
- localStorage 异常路径：读失败 → 系统偏好；写失败 → 仅本次会话生效，不报错不弹窗。

## 6. 文件改动清单

| 文件 | 改动 |
|---|---|
| `assets/profile/profile.css` | 重写：mesh 背景双层、玻璃系统、全部组件玻璃化、双主题 token、@supports 回退、打印规则保留、reduced-motion 保留 |
| `assets/profile/profile.js` | 增：主题切换函数 + 按钮绑定 + IntersectionObserver 入场（含 reduced-motion 守卫）；原语言/菜单/打印逻辑不动 |
| `_layouts/profile.html` | 增：data-theme 内联恢复脚本、主题切换按钮、body.glass-site、meta color-scheme 改 light dark；其余结构/内容不变 |
| `assets/blog/blog.css` | 重写（minified 单文件）：博客组件玻璃化 + 双主题 token + @supports 回退；保留 reading-grid/blog-grid 布局参数与 article-body 相关排版 |
| `_layouts/blog-list.html`、`_layouts/blog-post.html` | 增：data-theme 恢复脚本 + 主题切换按钮 + body.glass-site |
| 不改 | `_data/*.json`、`scripts/check_site.py`、`.github/workflows/pages.yml`、`assets/profile/fonts.css`、`assets/profile/portrait.jpg`、`assets/css/main.scss`、所有文章 .md 正文 |

产物文件名不变 → CI required outputs 不受影响。

## 7. 验证路径

1. `bundle exec jekyll build --trace` 无错。
2. `python3 scripts/check_site.py _site` 全绿。
3. Playwright 整页截图（本机既有工具链：`/opt/homebrew/Caskroom/miniconda/base/bin/python3` + playwright）：浅色首页、深色首页、浅色 CV、深色 CV、浅色博客列表、深色文章页，共 6 张，人工检查玻璃质感、对比度、布局不破相。
4. `@supports` 回退：截图时注入不支持 backdrop-filter 的模拟环境（或临时 UA）确认不透明底不破相。
5. 旧浏览器兜底：Safari < 17.2 无 -webkit-backdrop-filter → 回退层生效。
6. 提交并推送 main，GitHub Actions 自动部署 + 自动 CI 校验。

## 8. 风险与对策

| 风险 | 对策 |
|---|---|
| backdrop-filter 不支持 | @supports 回退不透明底（§3） |
| 深色 aurora 8bit 色带 | body::after 噪点 dither 层（§2） |
| 玻璃上文字对比度不足 | 底色不透明度 ≥ 0.55 + 不透明回退时依然可读（§3） |
| FOUC（主题闪烁） | 内联恢复脚本在 CSS 前执行（§5） |
| localStorage 隐私模式异常 | try/catch 静默，回退系统偏好（§5） |
| 入场动画 JS 失败 | 元素默认可见，observer 只负责加 .is-visible（§4） |
| 性能退化 | 无持续 rAF；背景仅 transform/opacity 合成层（§2、约束） |
| 旧 Hexo dist 污染 | 不加载，不动 |

## 9. 明确不做

- 不引入 React/Next.js/Tailwind/构建链/任何 npm 依赖。
- 不改内容、URL、双语结构、文章正文。
- 不动 CI 脚本、workflow、Jekyll 配置。
- 不搬 obsidian-prism 源码（GPL-3.0）。
- 不做移动端专项重构（现有响应式断点 1440/1100/800/560 保留，玻璃在小屏同样生效）。
- 不新增图片素材（噪点用内联 SVG 数据 URI，主题图标用内联 SVG）。
