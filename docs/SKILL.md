---
name: "html-teaching-doc"
description: "制作从零讲起、面向期末考试的单文件 HTML 教学文档：公式预渲染、自绘示意图、交互计算器、例题与自测，含数值复核和手机端验收流程。"
---

# HTML 教学文档制作流程

把一个或几个知识点/考题，做成一页「没学过也能看懂、能直接应付考试」的单文件 HTML 教学页。
本流程来自已经做完并验收过的《角焊缝计算入门》。**按顺序做，不要跳步，数字必须先算后写。**

适用：理工科课程（结构力学、土力学、钢结构、结构设计原理等）的知识点讲解、题型解法、例题。
不适用：只要一个简短回答（直接在对话里答）；需要多人共同编辑的文字稿（用 Docs 类型）。

---

## 0. 开工前：先问清楚再动手

用提问工具（没有就直接在对话里问）一次问完，只问你自己无法决定的事：

1. **知识点或题目是什么、哪门课。** 题目来自图片时，先把你读到的数据、方向、尺寸、受力位置**逐条写出来请用户确认**，确认前不要写长文。读图错一个数，后面全错。
2. **以哪本教材/规范版本为准。** 分配系数、系数取值、限值常因教材而异。用户说不清时：按通行规范写，并在页面里标注「以老师指定教材为准」。
3. **交付形式**（默认两种都能出，见第 5 节）：
   - 发布成 Artifact 链接（环境有 Artifact 工具时）；
   - 独立 .html 文件（要放 GitHub Pages、发给同学时）。
4. **环境能力**：先确认能不能运行 node 和浏览器（见第 4 节脚本）。不能就告诉用户缺什么，请用户帮忙（例如放开 npm 安装、或提供 KaTeX 文件）。

不要问这些：用什么颜色、分几节、要不要自测题。这些按本文件默认做。

用户已声明的偏好（来自项目记忆，若记忆里有更新以记忆为准）：
- 教学文档：**尽量详细，默认读者零基础，但不面面俱到**，让已有基础的人不觉得啰嗦。
- **考题题型优先，知识点理解其次。**
- 目标读者：优先国内同学和自学者，页面不能依赖境外 CDN（公式库和字体必须内嵌）。
- 不收录学校原始考卷；例题要用自己的话复述，练习题自编。

---

## 1. 页面固定结构

页面由这些章节组成，计算类课程全部保留，概念类课程把「计算器」换成「对比表/判断流程」。

| 序号 | 章节 | 必含内容 |
|---|---|---|
| 1 | 本节考什么 | 橙色「考点」框：列出常见问法（设计型、校核型、变形题）；再用三句话概括整套解法 |
| 2 | 前置知识 | 折叠块（`<details>`），写「没学过先点开，会了就跳过」；只放读懂后文必须的基础，含单位统一 |
| 3 | 概念与外形 | 一张自绘示意图；符号表（符号/名称/含义）；一个「为什么」框解释关键系数的来历 |
| 4 | 核心公式 | 符号表（含单位）；每个公式一张「公式卡」`.fml`，带一句用法说明 |
| 5 | 限制条件/构造要求 | 表格列出规定、数值、原因；每道题最后都要回头验算，这里要写明 |
| 6 | 解题方法 | 按题型分框：「题型 A：…的解题步骤」，用编号步骤 `ol.steps`，每步一句话加关键公式 |
| 7 | 例题 | 至少 2 道。每道：题干 + 自绘简图 + 分步解答 + 答案框 + 「动手试试」计算器 |
| 8 | 易错点 | 按出错频率排序的编号清单 |
| 9 | 小结与自测 | 五句话小结；自测题 5–6 道，**答案用 `<details>` 折叠**，含 1 道「会踩坑」的题 |

页脚必写：依据的规范/教材、**「以老师指定教材为准」、校对状态：未校对**、创建日期。没人校对过，就不能写「已校对」。

写作规则：
- 每节第一屏先给「考点/结论」，再讲道理。
- 句子短，一句只讲一件事；术语第一次出现时用括号或「为什么」框解释。
- 公式前先说它解决什么问题，公式后说每个量取什么。
- 例题的每一步标明「做了什么」再给计算；最后给「答案」框。
- 题目数据不自洽、或可能有两种读法时，在页面里单独放一个黄色「易错/争议」框说明，并给出另一种读法的结果。

---

## 2. 工作流（按序执行，用任务清单跟踪）

**步骤 1：确认题目与假设**（第 0 节）。

**步骤 2：先算再写。**
写一个独立脚本（Python 或 node），把所有例题、变体、自测题的数值全部算出来并打印。包括：
- 题目的最终答案和每个中间量；
- 「如果换另一种读法/另一个系数，结果是多少」的变体；
- 构造要求的上下限；
- 自测题答案。
页面里出现的每一个数字，都必须来自这份输出。不允许凭心算或记忆写数。
如果算出来发现题目条件互相矛盾或结果不合理（例如所需尺寸超过规范上限），**不要硬凑**，写进易错框并告诉用户。

**步骤 3：分块写 parts。**
建一个 `parts/` 目录，按序号命名，每块 5–20 KB，逐块写，不要一次写完整页：
```
parts/01-head.html   样式 + 页头 + 导航（见附录 C、D）
parts/02-*.html      第 1–5 节
parts/03-*.html      第 6 节
parts/04-*.html      例题
parts/05-*.html      易错点 + 自测 + 页脚 + 结束 </div>
parts/06-js.html     计算器脚本（<script id="calc"> 纯函数 + <script> 交互）
```
`.wrap` 容器在 01 里打开、在 05 里关闭。

**步骤 4：构建**：`node build.js parts out.html artifact`（或 `standalone`），见附录 A。构建会预渲染公式并内嵌 KaTeX 样式和字体。退出码非 0 就必须修好再继续。

**步骤 5：测计算器。** 用附录 E 的方法，把页面里的纯函数拿出来，对照步骤 2 的参考值逐项断言。全部 PASS 才能往下走。

**步骤 6：验收页面。** `node check.js out.html shots`，见附录 B。然后**用 Read 打开至少 3 张截图**（含 1 张深色）亲眼看：公式是否被截断、图是否重叠、表格是否可读。

**步骤 7：修复，最多再来一轮，然后交付**（第 5 节）。

---

## 3. 技术规范（必须遵守）

### 3.1 公式
- 行内 `$...$`，行间 `$$...$$`。构建时预渲染，页面里没有任何公式脚本。
- **正文里不要出现单独的 `$`**（例如价格）。写「元」或「¥」。构建会检查残留的 `$`。
- 中文放进 `\text{...}`；单位也用 `\text{kN}`、`\text{N/mm}^2`。
- 不等号用 `\le`、`\ge`，乘号用 `\times`。公式外的正文里，`<` 要写成 `&lt;`。
- **手机屏宽只有约 390px，一行公式超过 ~30 个字符就会被截断。**一律用 `\begin{aligned} ... \end{aligned}` 拆行，`&` 对齐在等号或不等号前，行间 `\\[6pt]` 留空。并排的两个公式要拆成上下两行。`check.js` 会列出仍然太宽的公式，必须清零。
- 代入数字的推导：每一步一行，最后一行带单位和结论（如 `=148.3<160\ \checkmark`）。

### 3.2 示意图（自绘 SVG，内联）
- 每个概念至少一张图，每道例题一张受力/布置简图。图下注明「自绘简图」，不要声称是原图。
- 颜色**只用 CSS 变量/类**（附录 C 里已有 `.plate .weld .wline .force .forceA .center .dim .dimt .acc`），不要写死颜色，否则深色模式看不见。
- 箭头用页面顶部一次性定义的 `<marker id="ah">`/`ahA`，引用 `marker-end="url(#ah)"`。
- 标尺线用 `.dim`，标尺文字用 `.dimt`；文字不得互相重叠，不得压在线上。画完用截图检查。
- 一定设 `viewBox`，不设固定 width/height，让它随屏宽缩放。
- 交互示意图（滑块改变尺寸）：用脚本更新 SVG 属性，初始状态必须是完整的、正确的图。

### 3.3 版式与组件（附录 C 已含样式）
- 单列，最大宽度 780px，正文 16px / 行高 1.8，字体栈含 PingFang SC、Microsoft YaHei、Noto Sans SC。
- 顶部粘性导航（`nav.toc`），横向滚动，每节一个锚点。
- 组件：`.box`（蓝，提示）、`.box.exam`（橙，考点/步骤）、`.box.warn`（黄，易错）、`.box.ok`（绿，答案/小结）；`ol.steps`（圆形编号）；`details`（折叠）；`.tbl`（可横滚的表格容器）；`.fml`（公式卡）；`.card.calc`（计算器）。
- 表格：窄表加 `class="narrow"`（取消最小宽度）；首列自动不换行。
- 结果大数字加 `white-space:nowrap`，避免窄屏折行。
- 不要用 emoji 当标题装饰；序号只在内容真的有顺序时用（步骤、章节号）。

### 3.4 深浅色主题
- 所有颜色是 `:root` 上的变量；深色值写在两处：`@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){…}}` 和 `:root[data-theme="dark"]{…}`，并设 `color-scheme:dark`。
- 组件里**禁止写死颜色字面量**（连 `#fff` 也不行，用 `var(--on-accent)`）。`body` 必须有明确的 `background:var(--bg)`。

### 3.5 手机适配
- 左右留白用 `--gl/--gr`（附录 C），页面本身不得横向滚动。
- 宽表格、宽图只能在各自容器内横滚。
- 粘性导航用 `top:env(safe-area-inset-top,0px)`，并用 `body::before` 涂满顶部安全区。

### 3.6 计算器（「动手试试」）
- 每道例题配一个。目的：改数据看结果，理解哪个量最敏感。
- **纯函数与界面分离**：`<script id="calc">` 里只放纯函数（输入对象 → 输出对象，不碰 DOM），界面脚本另放。这样才能独立测试（附录 E）。
- 提供 2–3 个「预设」按钮（本题原数据、常见变体、反例），第一个必须复现题目答案。
- 输入框 `inputmode="decimal"`；缺值时显示「请把所有输入框填完整」而不是 NaN。
- 页面加载时就渲染一次结果（不留空壳）。
- 同时给出构造要求/限值是否满足，用「满足/不满足」徽标。

---

## 4. 环境检查（开工第一件事）

```bash
node -v && python3 -V
find / -name katex.min.css -not -path '*/proc/*' 2>/dev/null | head   # 找 KaTeX
node -e "require('playwright')" 2>&1 | head -1                          # 找浏览器
```
- 找到 KaTeX 目录：用环境变量 `KATEX_DIR=<包含 dist 的目录>` 运行 build.js。
- 没有 KaTeX 且不能联网安装：**停下来问用户**（请求放开 npm 安装，或提供 katex 包）。不要退回成纯文本公式，也不要在 Artifact 里用 CDN 加载 KaTeX 样式（会被拦截）。
- 没有浏览器：跳过截图，但仍要跑构建、计算器断言和 grep 检查，并明确告诉用户页面没做真机/渲染检查。

---

## 5. 交付

**Artifact 模式**（环境有 Artifact 工具时的默认）：
1. 先加载它要求的页面设计规范 skill，再构建：`node build.js parts out.html artifact`。
2. artifact 模式的文件**开头不带** `<!DOCTYPE>/<html>/<head>/<body>`，第一行是 `<title>`，第二行是 `<meta name="claude:viewport-fit-sides" content="cover">`。
3. `<title>` 是 2–4 个字的名字，不是句子（例：「角焊缝计算入门」）。解释放在发布的 description 里。
4. 这类带公式和交互的教学页，用**手写 HTML 页面**发布，不要用 Docs 类型。
5. 发布时给一个通用的 icon 词（如 `formula`）。更新同一页面时用同一个文件路径，不要换名。

**独立文件模式**：`node build.js parts out.html standalone`，用 SendUserFile 发给用户。文件自带文档外壳，公式库和字体已内嵌，可直接放 GitHub Pages，不依赖境外 CDN。

用户没说形式时：优先发 Artifact，并在最后一句提示「需要独立 .html 可以导出」。

**最后给用户的话**（2–4 句，不复述步骤）：
1. 这页是什么、讲了哪些题型；
2. **你做过的假设和有分歧的数据**（读图假设、教材口径差异、题目不自洽处）；
3. 校验过什么、没验过什么（例如「未做真机测试」）；
4. 一个自然的下一步（如导出独立文件、补一个知识点）。

---

## 6. 验收清单（全部满足才交付）

- [ ] 页面所有数字都能在步骤 2 的计算输出里找到
- [ ] `build.js` 退出码 0，残留 `$` = 0，katex-error = 0，外部引用 = 0
- [ ] 计算器纯函数的断言全部 PASS，且「本题原数据」预设复现答案
- [ ] `check.js`：脚本报错为空；溢出元素为空；仍需横滚的公式为空
- [ ] 亲眼看过截图：浅色 + 深色各至少一张，图无重叠，表格可读
- [ ] 每道例题都验算了构造要求/限制条件
- [ ] 页脚写了「以老师指定教材为准」和「校对状态：未校对」
- [ ] 有争议的数据（读图、系数）已在页面和回复里说明
- [ ] artifact 模式的文件没有 `<html>`、`<head>`、`</head>`、`<body>`（注意 `<header>` 标签是正常的，grep 时别误判）

---

## 7. 做这类页面最容易踩的坑

1. **读图错误**：图中数字、力的方向、距离的起点。先复述请用户确认。
2. **心算出错**：所有数字来自脚本。
3. **系数因教材而异**：题目给了就按题目给的算，再附「按教材表取值」的另一结果。
4. **单位混用**：kN 与 N、kN·m 与 N·mm。页面统一一种单位制，并在前置知识里说明。
5. **公式太宽被截断**：必须 aligned 拆行，不要靠横向滚动糊弄。
6. **残留 `</head><body>`**：拼接 parts 时 01-head 里不要写这两个标签。
7. **深色模式写死颜色**：深色下文字消失。
8. **公式里的中文没放进 `\text{}`**：会渲染成乱码或斜体。
9. **题目条件不自洽仍硬算**：要主动指出，并给出合理读法。
10. **声称已校对**：没有人校对过就写「未校对」。

---

## 附录 A：build.js（保存为 build.js，与 parts/ 同级）

```js
#!/usr/bin/env node
// 用法: node build.js <parts目录> <输出.html> [standalone|artifact]
const fs = require('fs'), path = require('path');
const [, , partsDir, outFile, mode = 'standalone'] = process.argv;
if (!partsDir || !outFile) { console.error('用法: node build.js <parts目录> <输出.html> [standalone|artifact]'); process.exit(1); }

function findKatex() {
  const c = [process.env.KATEX_DIR, '/opt/npm-tools/node_modules/katex', path.join(process.cwd(), 'node_modules/katex')];
  try { c.push(path.join(require('child_process').execSync('npm root -g').toString().trim(), 'katex')); } catch (e) {}
  return c.filter(Boolean).find(d => fs.existsSync(path.join(d, 'dist/katex.min.css')));
}
const kdir = findKatex();
if (!kdir) { console.error('找不到 katex。先运行 find / -name katex.min.css 2>/dev/null；找不到就向用户说明并请求允许安装 npm 包 katex。'); process.exit(2); }
const katex = require(kdir), dist = path.join(kdir, 'dist') + '/';

let src = fs.readdirSync(partsDir).filter(f => /^\d+.*\.html$/.test(f)).sort()
  .map(f => fs.readFileSync(path.join(partsDir, f), 'utf8')).join('\n');

// KaTeX 样式：只留用到的字体，base64 内嵌 woff2
const keep = new Set(['Main-Regular', 'Main-Bold', 'Main-Italic', 'Main-BoldItalic', 'Math-Italic', 'Math-BoldItalic',
  'AMS-Regular', 'Size1-Regular', 'Size2-Regular', 'Size3-Regular', 'Size4-Regular']);
let css = fs.readFileSync(dist + 'katex.min.css', 'utf8');
css = css.replace(/@font-face\{[^}]*\}/g, blk => {
  const m = blk.match(/url\(fonts\/KaTeX_([A-Za-z0-9-]+)\.woff2\)/);
  if (!m || !keep.has(m[1])) return '';
  const b64 = fs.readFileSync(dist + 'fonts/KaTeX_' + m[1] + '.woff2').toString('base64');
  return blk.replace(/src:[^;}]*/, 'src:url(data:font/woff2;base64,' + b64 + ') format("woff2")');
});

// 公式预渲染：$$...$$ 行间，$...$ 行内；跳过 <script> 与 <style>
let nIn = 0, nDisp = 0;
const opt = d => ({ displayMode: d, throwOnError: true, strict: 'ignore' });
const render = seg => seg
  .replace(/\$\$([\s\S]+?)\$\$/g, (m, t) => { nDisp++; return katex.renderToString(t.trim(), opt(true)); })
  .replace(/\$([^$\n]+?)\$/g, (m, t) => { nIn++; return katex.renderToString(t.trim(), opt(false)); });
const SPLIT = /(<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>)/;
src = src.split(SPLIT).map((p, i) => (i % 2 ? p : render(p))).join('');
src = src.replace('/*__KATEX_CSS__*/', () => css);

if (mode === 'standalone') {
  src = '<!DOCTYPE html>\n<html lang="zh-CN"><head><meta charset="utf-8">'
    + '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n' + src + '\n</body></html>';
}
fs.writeFileSync(outFile, src);

const rest = src.split(SPLIT).filter((_, i) => i % 2 === 0).join('');
const left = (rest.match(/\$/g) || []).length;
const errs = (src.match(/katex-error/g) || []).length;
const ext = (src.replace(/xmlns="[^"]*"/g, '').match(/(?:src|href)="https?:\/\//g) || []).length;
console.log(`mode=${mode} math inline/display=${nIn}/${nDisp} size=${Math.round(fs.statSync(outFile).size / 1024)}KB`);
console.log(`leftover$=${left} katex-error=${errs} external-refs=${ext}`);
if (left || errs) { console.error('公式有问题：残留的 $ 或渲染错误，必须修掉再继续'); process.exit(3); }
```

## 附录 B：check.js（保存为 check.js）

```js
#!/usr/bin/env node
// 用法: node check.js <页面.html> <截图输出目录>   （找不到 playwright 时加 NODE_PATH=$(npm root -g)）
const fs = require('fs');
const [, , file, outDir = '.'] = process.argv;
if (!file) { console.error('用法: node check.js <页面.html> <截图目录>'); process.exit(1); }
fs.mkdirSync(outDir, { recursive: true });
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require('playwright-core')); }

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1 });
  const errs = [];
  p.on('pageerror', e => errs.push('pageerror: ' + e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
  p.on('requestfailed', r => errs.push('requestfailed: ' + r.url().slice(0, 80)));
  await p.goto('file://' + require('path').resolve(file));
  await p.evaluate(() => document.fonts.ready);

  const r = await p.evaluate(() => {
    const vw = document.documentElement.clientWidth, bad = [];
    document.querySelectorAll('body *').forEach(el => {
      if (el.closest('.tbl, .katex-display, nav, svg, .katex-mathml, pre')) return;
      const q = el.getBoundingClientRect();
      if (q.width > 0 && (q.right > vw + 1 || q.left < -1)) bad.push(el.tagName + '.' + el.className + ' ' + Math.round(q.left) + '→' + Math.round(q.right));
    });
    const wide = s => [...document.querySelectorAll(s)].filter(e => e.scrollWidth > e.clientWidth + 1)
      .map(e => (e.closest('section')?.id || '?') + ': ' + e.textContent.trim().slice(0, 30).replace(/\s+/g, ' '));
    return { vw, sw: document.documentElement.scrollWidth, bad: bad.slice(0, 10),
      wideFormulas: wide('.katex-display'), scrollTables: wide('.tbl'), h: document.documentElement.scrollHeight };
  });
  console.log('页面宽/滚动宽:', r.vw, r.sw, ' 高:', r.h);
  console.log('溢出元素(应为空):', r.bad);
  console.log('仍需横向滚动的公式(应为空，请拆成多行):', r.wideFormulas);
  console.log('需横向滚动的表格(宽表可接受):', r.scrollTables);
  console.log('脚本/加载错误(应为空):', errs);

  for (const scheme of ['light', 'dark']) {
    await p.emulateMedia({ colorScheme: scheme });
    await p.evaluate(() => window.scrollTo(0, 0));
    await p.screenshot({ path: `${outDir}/top-${scheme}.png` });
    for (const el of await p.$$('section[id]')) {
      const id = await el.getAttribute('id');
      if (scheme === 'dark' && !/^(s3|s8)$/.test(id)) continue; // 深色只抽查两节；按你的章节 id 调整
      await el.screenshot({ path: `${outDir}/${id}-${scheme}.png` });
    }
  }
  console.log('截图已存到', outDir);
  await b.close();
  if (r.sw > r.vw + 1 || r.bad.length || errs.length) process.exit(4);
})().catch(e => { console.error(e); process.exit(1); });
```

## 附录 C：样式模板（放进 parts/01-head.html，`<title>` 与 `<meta>` 之后）

先写这三行（artifact 模式的文件就从这里开头，**不要**写 doctype/html/head/body）：
```html
<title>你的页面名（2–4 个字）</title>
<meta name="claude:viewport-fit-sides" content="cover">
<style>/*__KATEX_CSS__*/</style>
```
然后是自己的样式。颜色可按学科换主色，但保留这些变量名和深浅色结构：
```html
<style>
:root{
  --bg:#f5f3ee; --surface:#ffffff; --surface-2:#efece5; --ink:#1c2330; --muted:#5a6475; --line:#d9d4c8;
  --accent:#c2410c; --accent-soft:#fdeee4; --steel:#3b6a94; --steel-soft:#e4edf5;
  --ok:#2c7a4b; --ok-soft:#e3f3ea; --warn:#a16207; --warn-soft:#fbf1d9; --bad:#b42318; --bad-soft:#fde8e6;
  --on-accent:#ffffff;
  --shadow:0 1px 2px rgba(20,25,35,.06),0 4px 14px rgba(20,25,35,.05);
  --r:14px;
  --gl:max(16px,env(safe-area-inset-left,0px));
  --gr:max(16px,env(safe-area-inset-right,0px));
}
@media (prefers-color-scheme:dark){
  :root:not([data-theme="light"]){
    --bg:#14171c; --surface:#1c2027; --surface-2:#242a33; --ink:#e8eaee; --muted:#a0a9b8; --line:#333b48;
    --accent:#f59b62; --accent-soft:#3a2518; --steel:#7db4e3; --steel-soft:#1f2c3a;
    --ok:#6fcf97; --ok-soft:#18301f; --warn:#f2c25b; --warn-soft:#352c14; --bad:#ff8f84; --bad-soft:#3a1b19;
    --on-accent:#1a1208; --shadow:none; color-scheme:dark;
  }
}
:root[data-theme="dark"]{
  --bg:#14171c; --surface:#1c2027; --surface-2:#242a33; --ink:#e8eaee; --muted:#a0a9b8; --line:#333b48;
  --accent:#f59b62; --accent-soft:#3a2518; --steel:#7db4e3; --steel-soft:#1f2c3a;
  --ok:#6fcf97; --ok-soft:#18301f; --warn:#f2c25b; --warn-soft:#352c14; --bad:#ff8f84; --bad-soft:#3a1b19;
  --on-accent:#1a1208; --shadow:none; color-scheme:dark;
}
*{box-sizing:border-box}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
body::before{content:"";position:fixed;inset:0 0 auto;height:env(safe-area-inset-top,0px);z-index:10;background:var(--bg)}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);
  font:16px/1.8 system-ui,-apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif}
.wrap{max-width:calc(780px + var(--gl) + var(--gr));margin:0 auto;padding:0 var(--gr) 80px var(--gl)}
header.hero{padding:34px 0 18px}
.kicker{color:var(--accent);font-weight:700;letter-spacing:.08em;font-size:13px}
h1{font-size:28px;line-height:1.3;margin:6px 0 10px}
.lead{color:var(--muted);margin:8px 0}
.meta{color:var(--muted);font-size:13px;margin:8px 0 0}
nav.toc{position:sticky;top:env(safe-area-inset-top,0px);z-index:5;margin:0 calc(-1*var(--gr)) 0 calc(-1*var(--gl));padding:8px var(--gr) 8px var(--gl);white-space:nowrap;overflow-x:auto;
  background:color-mix(in srgb,var(--bg) 90%,transparent);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);
  border-bottom:1px solid var(--line)}
nav.toc a{display:inline-block;padding:3px 12px;margin-right:6px;border-radius:99px;background:var(--surface);
  border:1px solid var(--line);color:var(--ink);text-decoration:none;font-size:14px}
section{margin:38px 0;scroll-margin-top:56px}
h2{font-size:22px;line-height:1.4;margin:0 0 12px;display:flex;gap:10px;align-items:baseline}
h2 .no{color:var(--accent);font-variant-numeric:tabular-nums}
h3{font-size:17px;margin:24px 0 6px}
p{margin:10px 0}
ul,ol{padding-left:1.3em}
li{margin:4px 0}
.small{font-size:14px;color:var(--muted)}
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:16px;box-shadow:var(--shadow);margin:14px 0}
.box{border-left:4px solid var(--steel);background:var(--steel-soft);border-radius:0 10px 10px 0;padding:10px 14px;margin:14px 0}
.box.exam{border-color:var(--accent);background:var(--accent-soft)}
.box.warn{border-color:var(--warn);background:var(--warn-soft)}
.box.ok{border-color:var(--ok);background:var(--ok-soft)}
.box .t{display:block;font-size:13px;font-weight:700;letter-spacing:.06em;margin-bottom:2px}
.box>p:first-of-type{margin-top:2px}
.box>p:last-child,.box>ul:last-child,.box>ol:last-child{margin-bottom:2px}
ol.steps{counter-reset:s;list-style:none;padding:0;margin:12px 0}
ol.steps>li{counter-increment:s;position:relative;padding:2px 0 10px 40px;margin:0}
ol.steps>li::before{content:counter(s);position:absolute;left:0;top:3px;width:26px;height:26px;border-radius:50%;
  background:var(--accent);color:var(--on-accent);font-weight:700;font-size:14px;display:grid;place-items:center}
details{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);margin:14px 0;box-shadow:var(--shadow)}
details>summary{cursor:pointer;padding:12px 16px;font-weight:600;list-style:none}
details>summary::-webkit-details-marker{display:none}
details>summary::before{content:"▸";display:inline-block;width:1.2em;color:var(--accent);transition:transform .15s}
details[open]>summary::before{transform:rotate(90deg)}
details>.in{padding:0 16px 14px}
.tbl{overflow-x:auto;margin:12px 0;border:1px solid var(--line);border-radius:10px;background:var(--surface)}
.tbl td:first-child{white-space:nowrap}
table.narrow{min-width:0}
table.narrow th{white-space:normal}
table{border-collapse:collapse;width:100%;min-width:460px;font-size:15px;line-height:1.6}
th,td{padding:8px 12px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{background:var(--surface-2);font-weight:600;white-space:nowrap}
tr:last-child td{border-bottom:0}
.katex-display{overflow-x:auto;overflow-y:hidden;padding:4px 0;margin:.7em 0}
.katex{font-size:1.06em}
.fml{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:6px 12px;margin:12px 0}
.fml .cap{font-size:13px;color:var(--accent);font-weight:700;margin-top:6px}
.fig{margin:14px 0;text-align:center}
.fig figcaption{color:var(--muted);font-size:14px;margin-top:6px}
svg{max-width:100%;height:auto}
svg text{fill:var(--ink);font-size:13px;font-family:inherit}
svg .dim{stroke:var(--muted);stroke-width:1;fill:none}
svg .dimt{fill:var(--muted);font-size:12px}
svg .plate{fill:var(--steel-soft);stroke:var(--steel);stroke-width:1.5}
svg .weld{fill:var(--accent);stroke:var(--accent);stroke-width:1}
svg .wline{stroke:var(--accent);stroke-width:5;stroke-linecap:round;fill:none}
svg .force{stroke:var(--ink);stroke-width:2.2;fill:none;marker-end:url(#ah)}
svg .forceA{stroke:var(--accent);stroke-width:2.6;fill:none;marker-end:url(#ahA)}
svg .center{stroke:var(--muted);stroke-width:1;stroke-dasharray:6 4;fill:none}
svg .acc{fill:var(--accent);font-weight:700}
.calc .grid{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.calc label.f{display:flex;flex-direction:column;gap:2px;font-size:13px;color:var(--muted)}
.calc input[type=number],.calc select{font:inherit;color:var(--ink);background:var(--bg);border:1px solid var(--line);
  border-radius:8px;padding:7px 10px;width:100%;min-width:0}
.calc input[type=range]{width:100%;accent-color:var(--accent)}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 12px}
.chips button{font:inherit;font-size:14px;color:var(--ink);background:var(--surface-2);border:1px solid var(--line);
  border-radius:99px;padding:4px 12px;cursor:pointer}
.res{margin-top:14px;border-top:1px solid var(--line);padding-top:8px}
.res .row{display:flex;justify-content:space-between;gap:12px;padding:4px 0;border-bottom:1px dashed var(--line);font-variant-numeric:tabular-nums}
.res .row span:first-child{color:var(--muted)}
.res .row b{text-align:right;white-space:nowrap}
.res .big{font-size:22px;color:var(--accent)}
.badge{display:inline-block;padding:1px 10px;border-radius:99px;font-size:13px;font-weight:700}
.badge.ok{background:var(--ok-soft);color:var(--ok)}
.badge.bad{background:var(--bad-soft);color:var(--bad)}
.bar{height:10px;border-radius:99px;background:var(--surface-2);overflow:hidden;margin:2px 0 8px}
.bar>i{display:block;height:100%;background:var(--steel);border-radius:99px}
.bar>i.full{background:var(--accent)}
.k{white-space:nowrap}
footer{margin-top:48px;padding-top:16px;border-top:1px solid var(--line);color:var(--muted);font-size:13px}
@media (max-width:420px){h1{font-size:25px}.calc .grid{gap:8px}}
</style>
```

## 附录 D：页头骨架（紧接在样式之后，仍在 01-head.html 里）

```html
<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
  <defs>
    <marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" style="fill:var(--ink)"/></marker>
    <marker id="ahA" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" style="fill:var(--accent)"/></marker>
  </defs>
</svg>
<div class="wrap">
<header class="hero">
  <div class="kicker">课程名 · 章节</div>
  <h1>页面标题</h1>
  <p class="lead">一句话说明这页教会什么，列出两类常考题型。</p>
  <p class="meta">依据：规范/教材名称，公式与系数以老师指定教材为准 · 校对状态：未校对 · 创建：YYYY-MM-DD</p>
</header>
<nav class="toc" aria-label="目录">
  <a href="#s1">考什么</a><a href="#s2">前置知识</a> <!-- 每节一个 -->
</nav>
```
每一节写成 `<section id="s1"><h2><span class="no">1</span>标题</h2>…</section>`。

## 附录 E：计算器脚本骨架与独立测试

页面里（parts/06-js.html）：
```html
<script id="calc">
/* 纯函数：输入对象 → 输出对象。不碰 DOM。单位统一用 N 和 mm。 */
function calcEx1(p){
  /* …按步骤 2 的算法实现，返回 {需要显示的各中间量, ok:true/false} … */
}
</script>
<script>
(function(){
  var $=function(i){return document.getElementById(i);};
  var num=function(i){var v=parseFloat($(i).value);return isFinite(v)?v:NaN;};
  var f1=function(x){return (Math.round(x*10)/10).toFixed(1);};
  var row=function(a,b){return '<div class="row"><span>'+a+'</span><b>'+b+'</b></div>';};
  var ids=['c1a','c1b'];            // 输入框 id 列表
  function render(){
    var p={a:num('c1a'),b:num('c1b')};
    for(var k in p){ if(!isFinite(p[k])){ $('c1o').innerHTML='<p class="small">请把所有输入框填完整。</p>'; return; } }
    var r=calcEx1(p);
    $('c1o').innerHTML=row('结果 X',f1(r.x)+' mm')+row('是否满足',
      '<span class="badge '+(r.ok?'ok':'bad')+'">'+(r.ok?'满足':'不满足')+'</span>');
  }
  ids.forEach(function(i){$(i).addEventListener('input',render);});
  $('c1p').addEventListener('click',function(e){          // 预设按钮：data-set 决定填什么
    var t=e.target.closest('button'); if(!t) return;
    if(t.dataset.set==='base'){ $('c1a').value=300; $('c1b').value=240; }
    render();
  });
  render();                                                  // 加载即渲染
})();
</script>
```
对应的 HTML：`<div class="card calc" id="c1"><div class="chips" id="c1p"><button type="button" data-set="base">本题原数据</button>…</div><div class="grid"><label class="f"><span>说明 (单位)</span><input id="c1a" type="number" value="300" inputmode="decimal"></label>…</div><div class="res" id="c1o" aria-live="polite"></div></div>`

独立测试（保存为 test-calc.js，运行 `node test-calc.js out.html`）：
```js
const vm = require('vm'), fs = require('fs');
const html = fs.readFileSync(process.argv[2], 'utf8');
const code = html.match(/<script id="calc">([\s\S]*?)<\/script>/)[1];
const ctx = { Math }; vm.createContext(ctx); vm.runInContext(code, ctx);
let fail = 0;
const near = (a, b, tol, name) => { const ok = Math.abs(a - b) <= tol; if (!ok) fail++; console.log(ok ? 'PASS' : 'FAIL', name, a, 'vs', b); };
// 参考值必须来自步骤 2 的独立计算脚本，不能抄计算器自己的输出：
// near(ctx.calcEx1({ /* 题目原数据 */ }).x, 参考值, 容差, '例1 答案');
// 同时测：变体、边界（无解/极限）、预设按钮对应的输入
process.exit(fail ? 1 : 0);
```

---

## 附录 F：遇到这些情况怎么办

| 情况 | 做法 |
|---|---|
| 用户只给了图，图不清 | 逐条写出读到的数据请用户确认；用户可以人工读数 |
| 同一系数不同教材不一样 | 按题目给的算；页面里并列给出另一种取法的结果 |
| 算出来所需尺寸超出规范上限 | 先怀疑读图/读题，再说明题目数据不自洽，并给出合理读法 |
| 没有 node/浏览器/KaTeX | 停下来告诉用户缺什么并请求帮助；不要改成纯文本公式 |
| 一页内容太多 | 保留考点和例题，把次要条文放进折叠块，写「了解即可」 |
| 概念类知识点（无计算） | 用对比表、判断流程、概念图替换计算器；其余结构不变 |
| 用户要同一课程再做新知识点 | 沿用同一套样式和章节顺序，保证站内风格一致 |
| 用户说有问题要改 | 小改动直接编辑对应 part 重新构建；改完重跑 build、计算器断言和 check |