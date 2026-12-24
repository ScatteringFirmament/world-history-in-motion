# World History in Motion · 世界历史演进

![The Siege of Constantinople, 22 April 1453](previews/constantinople-en.webp)

![The Napoleon series, with every entry in order](previews/series-en.webp)

A map of world history that moves, from 500 BC to 1945: zoom from the globe to countries to provinces, press play, and read battles and events told the way a friend would tell them. Made for fun, not for profit.

一张会动的世界历史地图，从公元前 500 年走到 1945 年。滚轮从全球放大到国家、再到省；可以自动播放；每场战役和事件都有一篇好好讲故事的短文。非商业项目，做着玩的。

> **AI-assisted project.** The code, artwork and texts are made with AI assistance, and this repository is maintained by Claude Opus 5.6 under the direction of its owner.
>
> 本项目由 AI 辅助制作。

## Status · 进度

**A playable trial is in `app/`.** All 2,445 years of borders, the timeline, the terrain and 459 battles and events, grouped into 46 series that you can search and open, each with its full story in English, German and Chinese. Most of the battles are told in stages on the map, with front lines, occupied areas, arrows, unit badges and silhouettes that all move together. Desktop only. French, Japanese, Korean, Spanish and Portuguese are being written.

**试玩版在 `app/`。** 两千四百多年的疆域、时间轴、地形，加上 459 场战役和事件，归成 46 个能搜索、能点开的系列，每一篇都有英文、德文和中文正文；多数战役在地图上分阶段演示，战线、占领区、穿插箭头、部队标志和剪影会一起动。只适配电脑。法、日、韩、西、葡五种语言正在写。

## Run it · 运行

It is a static site with no build step. Serve the folder and open the address it prints.

静态网页，不用编译。起一个本地服务，打开它给出的地址就行。

```bash
python3 -m http.server 8000 --directory app
```

Then open <http://localhost:8000>.

Click a portrait to read about the person. Portraits whose rights are not yet confirmed show a grey figure. To try your own picture, open the page with `?edit` added to the address; it stays in your own browser.

点头像可以看人物介绍。许可还没查清的头像显示灰色人形。想换成自己的图，在网址后面加 `?edit` 再点头像，图只留在你自己的浏览器里。

## What is where · 目录

- `app/`: the playable trial · 试玩版
- `PROJECT.md`: the full brief and the design decisions (Chinese) · 完整需求与设计决定
- `content/`: the texts and battle maps in a compact plain-text format · 正文与战役地图的文本源文件
- `docs/`: the list of entries and the portraits still needed · 条目清单、头像清单
- `tools/`: scripts for borders, terrain, flags, silhouettes and photos, the helmet adjuster, UI tests · 疆域、地形、旗帜、剪影、照片脚本，钢盔调整窗口，界面测试
- `mockup/`: the early design mockups · 早期示意图
- `previews/`: screenshots · 截图

## Contributors · 贡献者

- [ScatteringFirmament](https://github.com/ScatteringFirmament): idea, direction, design decisions, portraits and review · 创意、方向、设计决定、头像与审校
- Claude Opus 5.6: code, artwork, research and texts · 代码、制图、查证与文案

## Licence · 许可

- **Code** (`app/*.js`, `app/*.css`, `app/index.html`, `tools/`, `mockup/`): [MIT](LICENSE)
- **Text** (the stories, event lists and map captions in `app/data/`, and `docs/`, `PROJECT.md`, this page): [CC BY 4.0](LICENSE-TEXT). Please credit “World History in Motion” and link to this repository.
- **Everything made by others** (flags, portraits, silhouettes, borders, terrain, fonts, libraries) keeps its own licence and is **not** covered by the two above. See [CREDITS.md](CREDITS.md).

代码用 [MIT](LICENSE)，文字用 [CC BY 4.0](LICENSE-TEXT)，转载时请写明“World History in Motion”并附上本仓库链接。旗帜、头像、剪影、疆域、地形、字体和程序库来自他人，各按原来的许可，不在上面两份许可之内，详见 [CREDITS.md](CREDITS.md)。

## Credits · 署名

See [CREDITS.md](CREDITS.md). Some silhouettes are licensed for **non-commercial use only**.

署名与许可见 [CREDITS.md](CREDITS.md)，其中部分剪影**仅限非商业使用**。

Flags are shown as they were at the time, as part of the historical record. They express no political view.

旗帜按当时的原样显示，属于史实陈述，不代表任何立场。
