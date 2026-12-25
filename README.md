# World History in Motion · 世界历史演进

![The Siege of Constantinople, 22 April 1453](previews/constantinople-en.webp)

![The Napoleon series, with every entry in order](previews/series-en.webp)

A map of world history that moves, from 500 BC to 1945. Zoom from the globe to countries to provinces, press play and watch the borders change, and read 483 battles and events, each told as a short story. In English, German, French, Chinese, Japanese, Korean, Spanish and Portuguese. Made for fun, not for profit.

一张会动的世界历史地图，从公元前 500 年到 1945 年。可以从全球放大到国家和省，按下播放看疆域变化，也可以阅读 483 场战役和历史事件，每一篇都是一个短故事。支持中、英、德、法、日、韩、西、葡八种语言。做着玩的，不商用。

> **AI-assisted project.** Claude Opus 5.6 assists the author in writing and maintaining the content, the code and the artwork.
>
> 本项目由 AI 辅助制作，内容由 Claude Opus 5.6 辅助作者编写和维护。

**Contents · 目录**: [What is in it](#what-is-in-it--内容) · [Install and run](#install-and-run--安装与运行) · [How to use it](#how-to-use-it--使用教程) · [Troubleshooting](#troubleshooting--常见问题) · [Repository layout](#repository-layout--仓库结构) · [Licence](#licence--许可)

## What is in it · 内容

- **Borders for every year** from 500 BC to 1945, with flags, capitals, rulers and the colour used for each country
- **483 battles and events**, grouped into 46 series such as the Roman Empire, the Enlightenment, the French Revolution and Napoleon
- **More than 230 battles shown in stages** on the map: front lines, areas of control, arrows, unit badges and silhouettes that move together
- **Terrain, rivers, contour lines and modern provinces**, each of which can be switched on or off
- Everything runs in the browser. Nothing is sent anywhere, and no account is needed

- **逐年疆域**：公元前 500 年到 1945 年，附旗帜、首都、统治者和各国的表示色
- **483 场战役和事件**，归入 46 个系列，例如罗马帝国、启蒙运动、法国大革命、拿破仑
- **230 多场战役分阶段演示**：战线、控制范围、行军箭头、部队标志和剪影同步变化
- **地形、河流、等高线、现代省界**，可以分别开关
- 全部在浏览器里运行，不上传任何数据，也不需要账号

## Install and run · 安装与运行

You need a desktop computer, a recent version of Chrome, Edge, Firefox or Safari, and about 500 MB of free space. There is nothing to compile.

需要一台电脑、较新版本的 Chrome、Edge、Firefox 或 Safari，以及大约 500 MB 的空间。不需要编译。

**1. Get the files · 下载**

Click the green **Code** button at the top of this page, choose **Download ZIP**, and unpack it. If you use Git:

点本页上方绿色的 **Code** 按钮，选 **Download ZIP**，下载后解压。会用 Git 的话：

```bash
git clone --depth 1 https://github.com/ScatteringFirmament/world-history-in-motion.git
```

**2. Start a local server · 启动本地服务**

The page can't be opened by double-clicking `index.html`, because browsers don't let a local file load the map data. Open a terminal in the unpacked folder and run one of these.

不能直接双击 `index.html` 打开，因为浏览器不允许本地文件读取地图数据。请在解压后的文件夹里打开终端，任选一种运行。

With Python, on macOS or Linux · 用 Python（macOS、Linux）：

```bash
python3 -m http.server 8000 --directory app
```

With Python, on Windows · 用 Python（Windows）：

```bash
py -m http.server 8000 --directory app
```

With Node.js · 用 Node.js：

```bash
npx serve app -l 8000
```

**3. Open the map · 打开**

Go to <http://localhost:8000>. The first load takes a few seconds. Leave the terminal open while you use the map, and press `Ctrl` + `C` in it when you have finished.

在浏览器里打开 <http://localhost:8000>。第一次载入需要几秒钟。使用期间不要关闭终端，用完后在终端里按 `Ctrl` + `C` 结束。

## How to use it · 使用教程

**Moving around the map**

- Scroll to zoom: the globe, then countries with their flags, then provinces. Drag to move
- Hold the pointer over a country to see its name. Click it to select it

**移动地图**

- 滚轮缩放：先是全球，再是带旗帜的国家，然后是省。按住拖动可以移动地图
- 指针停在国家上会显示名称，点一下就选中它

**Travelling through time**

- Drag the red marker on the timeline at the bottom, or click anywhere on it. The narrow bar underneath always shows the whole span
- Press ▶ or the space bar to play. The buttons next to *per sec* set the speed, from one day to fifty years per second
- ⏮ and ⏭ jump to the previous and the next entry

**切换时间**

- 拖动底部时间轴上的红色标记，或直接点时间轴。下面的细条始终显示完整的时间范围
- 点 ▶ 或按空格键播放。“每秒”旁边的按钮调整速度，从每秒一天到每秒五十年
- ⏮ 和 ⏭ 跳到上一件、下一件

**Looking at one country**

- When a country is selected, the card at the top left shows its flag, dates, ruler and capital, and the timeline shrinks to its lifetime and shows only its own entries
- Opening an entry from the timeline or from the list on the left keeps that country selected
- The buttons at either end of the timeline go to the state before it and the state after it, for example from the Kingdom of France to the First Republic
- Click × on the card, or *World* under the play button, to go back to the whole world

**查看某个国家**

- 选中国家后，左上角的卡片显示旗帜、起止年份、统治者和首都；时间轴缩短到这个国家存在的年代，只留下与它有关的条目
- 从时间轴或左侧列表打开条目，仍然停留在这个国家
- 时间轴两端的按钮跳到前一个、后一个政权，例如从法兰西王国到第一共和国
- 点卡片上的 ×，或播放按钮下面的“全球”，回到全世界

**Reading battles and events**

- Click a marker on the map, a dot on the timeline, or a title in the list on the left. In the list, the first click shows a summary and *Open* shows the full story
- A battle with several stages has tabs above the map. Click them in order to watch the front lines and the troops move
- Click a portrait to read about the person. *Hide people and forces* leaves more room for the text
- Press `Esc` or × to close the entry

**阅读战役和事件**

- 点地图上的标记、时间轴上的圆点或左侧列表里的标题都可以打开。在列表里，点一下先显示简介，再点“打开”看全文
- 分阶段的战役在地图上方有标签，依次点击可以看到战线和部队的变化
- 点头像可以看人物介绍；“收起人物和部队”可以给正文留出更多位置
- 按 `Esc` 或点 × 关闭

**Searching**

- The search box finds countries, battles, events and series, in any of the eight languages
- Type `series` on its own to list all 46 series. Inside a series the map and the timeline show only its entries, in order

**搜索**

- 搜索框可以查国家、战役、事件和系列，八种语言都能用
- 单独输入“系列”会列出全部 46 个系列。进入系列后，地图和时间轴只显示其中的条目，按时间排列

**Display options**

- *Map layers*, on the left, switches terrain, contour lines and modern provinces on and off
- *Battles*, *Events* and *Flags*, at the top, show or hide the markers and flags
- The language menu is at the top right. Your choice is remembered

**显示选项**

- 左侧的“地图图层”可以开关地形、等高线和现代省界
- 顶部的“战役”“历史事件”“旗帜”控制地图上的标记和旗帜
- 语言菜单在右上角，选择会被记住

**Links to a particular place**

Add the name of an entry or a series to the address to open it directly. When you open an entry its address appears in the address bar, so it can be copied.

在网址后面加上条目或系列的名字就能直接打开。打开某个条目时，地址栏里会出现它的网址，可以直接复制。

- <http://localhost:8000/#constantinople> · the Siege of Constantinople · 君士坦丁堡围城
- <http://localhost:8000/#s-enlight> · the Enlightenment series · 启蒙运动系列

**Using your own portraits**

Portraits whose rights aren't yet confirmed show a grey figure. Open <http://localhost:8000/?edit>, click a portrait and choose a picture. It is stored only in your own browser.

许可尚未查清的头像显示为灰色人形。打开 <http://localhost:8000/?edit>，点头像选一张图片即可替换，图片只保存在你自己的浏览器里。

## Troubleshooting · 常见问题

| Problem | What to do |
| --- | --- |
| The page stays blank or says that it can't load | Check that you opened `http://localhost:8000` and not the file itself, and that the terminal is still running |
| *Address already in use* | Another program uses port 8000. Use another number, such as 8080, in the command and in the address |
| The map area is empty but the panels appear | The map needs WebGL. Switch on hardware acceleration in the browser settings, or try another browser |
| The map is slow | Switch off terrain or contour lines under *Map layers* |
| It doesn't fit on a phone | It is designed for desktop screens only |

| 问题 | 解决办法 |
| --- | --- |
| 页面空白或提示无法载入 | 确认打开的是 `http://localhost:8000`，而不是文件本身，并且终端还在运行 |
| 提示端口被占用（Address already in use） | 8000 端口已被其他程序使用，把命令和网址里的 8000 都换成别的数字，例如 8080 |
| 面板正常，地图是空的 | 地图需要 WebGL，请在浏览器设置里打开硬件加速，或换一个浏览器 |
| 运行缓慢 | 在“地图图层”里关闭地形或等高线 |
| 手机上显示不全 | 目前只适配电脑屏幕 |

## Repository layout · 仓库结构

- `app/`: the website itself, ready to run · 网站本身，可以直接运行
- `content/`: the Chinese and English texts and the battle maps, in a compact plain-text format · 中英文正文和战役地图的源文件
- `tools/`: scripts for borders, terrain, flags, silhouettes and tests · 疆域、地形、旗帜、剪影的生成脚本和测试
- `docs/`: the list of entries, and the portraits still needed · 条目清单和待补的头像
- `PROJECT.md`: requirements, design decisions and technical notes, in Chinese · 需求、设计决定和技术说明
- `mockup/`, `previews/`: early mockups and screenshots · 早期示意图和截图

## Sources and accuracy · 资料与准确性

Borders come from the Cliopatria dataset, simplified. They show actual control at the time and imply no political position. The earlier the period, the rougher the lines. The stories follow standard histories, with commonly accepted estimates for strengths and casualties. Where accounts differ, or a story is only a legend, the text says so. The translations have not yet been checked by native speakers. Corrections are welcome in [Issues](https://github.com/ScatteringFirmament/world-history-in-motion/issues).

疆域来自 Cliopatria 数据集，有简化，按当时的实际控制绘制，不代表任何立场，年代越早越粗略。正文依据通行史书编写，兵力与伤亡采用常见的估计；说法不一或属于传说的地方，在正文中注明。译文尚未经过母语者校对。发现错误，欢迎在 [Issues](https://github.com/ScatteringFirmament/world-history-in-motion/issues) 里指出。

Flags are shown as they were at the time, as part of the historical record. They express no political view.

旗帜按当时的原样显示，属于史实陈述，不代表任何立场。

## Contributors · 贡献者

- [ScatteringFirmament](https://github.com/ScatteringFirmament): idea, direction, design decisions, portraits and review · 创意、方向、设计决定、头像与审校
- Claude Opus 5.6: assistance with code, artwork, research and texts · 辅助代码、制图、查证与文案

## Licence · 许可

- **Code** (`app/*.js`, `app/*.css`, `app/index.html`, `tools/`, `mockup/`): [MIT](LICENSE)
- **Text** (the stories, event lists and map captions in `app/data/` and `content/`, and `docs/`, `PROJECT.md`, this page): [CC BY 4.0](LICENSE-TEXT). Please credit “World History in Motion” and link to this repository
- **Everything made by others** (flags, portraits, silhouettes, borders, terrain, fonts, libraries) keeps its own licence and is **not** covered by the two above. Some silhouettes are licensed for **non-commercial use only**. See [CREDITS.md](CREDITS.md)

代码采用 [MIT](LICENSE)，文字采用 [CC BY 4.0](LICENSE-TEXT)，转载时请写明“World History in Motion”并附上本仓库链接。旗帜、头像、剪影、疆域、地形、字体和程序库来自他人，各按原有许可，不在上面两份许可之内；其中部分剪影**仅限非商业使用**。详见 [CREDITS.md](CREDITS.md)。
