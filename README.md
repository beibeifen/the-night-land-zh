# 《夜之地》（The Night Land）— 双译风中文精校全译本 & 双语平行珍藏阅读站

> *“And having read that which I set down, then shall one and all have looked towards Eternity with me—unto its very portals.”*  
> *“等读完了我写下的这一切，每一个人便都与我一同望向了永恒——一直望到永恒的大门前。”*  
> —— 威廉·霍普·霍奇森（William Hope Hodgson），《夜之地》（1912）

本仓库收录 1912 年哥特宇宙恐怖（Cosmic Horror）与“垂死地球”（Dying Earth）流派开山史诗 **《夜之地》（*The Night Land*，全书 17 章、2,288 自然段、196,903 英文词）** 的首个开源 **中文双译风（现代文学白话版 + 古雅史诗珍藏版）全译本（双版合计逾 56 万中文字）**、**多模式平行珍藏阅读站**与**零依赖三版 EPUB 3.0 电子书构建流水线**。

---

## 一、原著背景与双译风设计缘起

威廉·霍普·霍奇森于 1912 年出版的《夜之地》，比洛夫克拉夫特开创克苏鲁神话早逾十年，被洛夫克拉夫特盛赞为“整个怪奇虚构文学史上最令人敬畏的奇想巨构之一”。然而，由于霍奇森全书刻意模仿十七世纪钦定版《圣经》式的仿古英语写就，动辄出现百词多重从句与首创复合专名，一百一十余年来中文世界始终缺乏完整、统一的高质量全译本。

为兼顾**现代长篇阅读的流畅纯粹**与**原著十七世纪手稿的复古苍凉**，本项目基于 [Standard Ebooks](https://standardebooks.org/ebooks/william-hope-hodgson/the-night-land) 校勘的 CC0 公有领域权威底本，独立精铸了两套完整对齐的全译本：

1. **【现代文学白话版】**（[`docs_spec/MODERN_STYLE_GUIDE.md`](./docs_spec/MODERN_STYLE_GUIDE.md) · 遵循通用译制五原则）：
   - 以克制、端正、干净的当代文学标准书面语译写，既剥离文言虚词与仿古腔，也剔除地域方言与市井轻浮词；主动消解英式句壳与原著同义赘语，扣紧跨段时序递进与第一人称感官还原。
2. **【古雅史诗珍藏版】**（[`docs_spec/STYLE_GUIDE.md`](./docs_spec/STYLE_GUIDE.md)）：
   - 复刻原著跨越亿万年永夜的古典庄严与苍凉史诗质感，同时彻底铲除`“一个xxx的xx”`欧化翻译腔与现代理工科伪术语。

两套译本共享同一份先行锁定的 **《全书统一专有名词总表》**（[`docs_spec/GLOSSARY.md`](./docs_spec/GLOSSARY.md)），支持在阅读站内逐段无缝切换或并排对照阅读。

---

## 二、阅读站特性与三版电子书

- **双主题书籍排版设计**：提供 **黑曜永夜版（Obsidian Monolith & 24K Gold）** 与 **典藏棉纸版（Warm Archival Cotton Vellum）** 两种书页主题。
- **四种阅读版式 + 双译风实时切换**：
  - `中英对读`（英文原著 ‖ 当前所选中文译本 逐段水平同步）
  - `纯中文`（单栏沉浸书籍排版，支持一键切换 **现代白话 ⇄ 古雅史诗**）
  - `古白双译`（左栏古雅史诗版 ‖ 右栏现代白话版 逐段平行对照，无需阅读英文即可对比两种文学语体）
  - `英文原著`（1912 校勘原版单栏阅读）
- **页边典藏专名笺注 & 101 条译注**：点击正文中虚线标注的世界观专名（如“地脉灵流”“静默之屋”“守望巨灵”“真言密咒”），右侧页边即刻浮现设定笺注卡。
- **三版 EPUB 3.0 电子书（零依赖构建，可直接导入微信读书 / Apple Books / Kindle）**：
  - `docs/downloads/the-night-land-zh-modern.epub`（现代文学白话全译本）
  - `docs/downloads/the-night-land-zh.epub`（古雅史诗珍藏全译本）
  - `docs/downloads/the-night-land-bilingual.epub`（中英双语平行珍藏版）

---

## 三、目录结构与本地构建

```text
the-night-land-zh/
├── book/
│   ├── modern/                 # 全书 17 章「现代文学白话版」分章 Markdown
│   ├── chapter-01..17.md       # 全书 17 章「古雅史诗版」分章 Markdown
│   ├── THE_NIGHT_LAND_COMPLETE_ZH_MODERN.md
│   └── THE_NIGHT_LAND_COMPLETE_ZH.md
├── corpus/
│   ├── en/                     # Standard Ebooks 提取的 17 章结构化英文原著 JSON
│   ├── zh/                     # 合卷后的 17 章三语段对齐（en + zh + zh_modern）JSON
│   └── manifest.json
├── docs/                       # 零依赖静态双译风双语珍藏阅读站（GitHub Pages 就绪）
├── docs_spec/
│   ├── GLOSSARY.md             # 全书统一专有名词与十七章标准章名总表
│   ├── MODERN_STYLE_GUIDE.md   # 现代文学白话版通用译制五原则与标杆参照
│   └── STYLE_GUIDE.md          # 古雅史诗版反翻译腔宪章
└── scripts/
    ├── ingest_corpus.py        # Standard Ebooks XHTML 语料提取与专名频次扫描
    ├── prepare_chunks.py       # 带前文窗口的章节均衡切块工具
    ├── assemble_book.py        # 双译本合卷、段落 1:1 校验与 Markdown 导出
    ├── deep_audit.py           # 双译本全书 4,576 段跨章一致性与违禁词深度审计
    └── build_epub.py           # 零外部依赖纯 Python 三版 EPUB 3.0 编译器
```

```powershell
# 1. 合卷校验并更新双译本阅读站数据
python scripts/assemble_book.py

# 2. 执行双译本全书深度一致性审计
python scripts/deep_audit.py

# 3. 编译三版 EPUB 3.0 电子书
python scripts/build_epub.py

# 4. 启动本地阅读站预览
python -m http.server 4598 --directory docs
```

---

## 四、版权与授权协议

- **英文原著底本**：William Hope Hodgson, *The Night Land* (1912)，校勘底本源自 [Standard Ebooks](https://github.com/standardebooks/william-hope-hodgson_the-night-land)，属 **公有领域（Public Domain / CC0 1.0）**。
- **中文双译本、专名典藏注释、阅读站界面与构建脚本**：采用 **CC BY-SA 4.0 / MIT** 开源协议发布。
