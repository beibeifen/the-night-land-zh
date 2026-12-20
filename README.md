# 《夜之地》（The Night Land）— 中文文学精校全译本 & 中英双语平行珍藏版

> *“And having read that which I set down, then shall one and all have looked towards Eternity with me—unto its very portals.”*  
> *“凡读过我所录下之言者，便都已随我一同望向永恒——直抵那永恒之门阙。”*  
> —— 威廉·霍普·霍奇森（William Hope Hodgson），《夜之地》（1912）

本仓库收录 1912 年哥特宇宙恐怖（Cosmic Horror）与“垂死地球”（Dying Earth）流派开山史诗 **《夜之地》（*The Night Land*，全书 17 章、2,288 自然段、196,903 英文词）** 的首个开源**中文文学双审精校全译本**、**中英双语逐段平行珍藏阅读站**与**零依赖 EPUB 3.0 电子书构建流水线**。

---

## 一、原著背景与译本缘起

威廉·霍普·霍奇森于 1912 年出版的《夜之地》，比洛夫克拉夫特（H. P. Lovecraft）开创克苏鲁神话早逾十年。洛夫克拉夫特曾在《文学中的超自然恐怖》中盛赞此书为**“整个怪奇虚构文学史上最令人敬畏的奇想巨构之一”**，克拉克·阿什顿·史密斯与杰克·万斯（《垂死地球》）亦深受其启发。

然而，由于霍奇森全书采用十七世纪英格兰复古散文体写就，动辄出现长达百词的多重从句嵌套与大量首创专有名词，一百一十余年来中文世界始终缺乏完整、统一且祛除机翻欧化腔的高质量全译本。

本项目基于 [Standard Ebooks](https://standardebooks.org/ebooks/william-hope-hodgson/the-night-land) 校勘的 CC0 公有领域权威文本，通过严格的**“全书专名先行锁定 + 初译拆句 + 反翻译腔文学重铸双审流水线”**完成全书 17 章 1:1 零删节精译。

---

## 二、译制规范与反翻译腔工程架构

### 1. 全书专有名词 100% 锁定（[`docs_spec/GLOSSARY.md`](./docs_spec/GLOSSARY.md)）
在启动首段翻译前，对全书 196,903 词执行大写专名与高频复合词组扫描，提前锁定人物称谓（如高频爱称 *Mine Own / Mine Own Maid* 统一译作“吾爱 / 我那少女”，严防误译为“我自己的女仆”）、两大金字塔堡垒设施（*Earth-Current*“地脉灵流”、*Tower of Observation*“观星高塔”、*Kilns*“焚化灵窑”）、器物灵觉（*Diskos*“旋刃轮盘”、*Master-Word*“真言密咒”、*Night-Hearing*“夜听灵觉”、大写 *Destruction*“神魂俱灭”）及永夜恐怖实体（*The Watchers*“守望巨灵”、*The House of Silence*“静默之屋”、*The Silent Ones*“默行者”）。

### 2. 双审反欧化翻译腔流水线（[`docs_spec/STYLE_GUIDE.md`](./docs_spec/STYLE_GUIDE.md)）
- **第一审（初译与复古长句拆解）**：将全书切分为 171 个带前文衔接窗口的语料块（每块约 1,150 词），拆解十七世纪百字从句迷宫，确保原书每一处景物、方位、色彩与心理细节零遗漏。
- **第二审（反翻译腔文学润色总审）**：逐段对照英文原文与初译稿，专项铲除英语“形容词 + 抽象名词”直译导致的`“一个巨大的/奇怪的 + xx”`、连环`“…的…的…”`与`“被…所…”`病句，化静态名词为鲜活汉语谓语动词与雅致四字节奏，严禁混入现代理工科词汇（如“模态、维度、机制、系统、能量场”）。
- **自动化质检与段落 1:1 校验（[`scripts/assemble_book.py`](./scripts/assemble_book.py)）**：自动校验全书 17 章 2,288 个段落 ID（`c01-p001` 至 `c17-p023`）严格对齐、零空段、零残留未译英文词串、零违禁现代术语及低“的”字密度。

---

## 三、目录结构与构建工具

```text
the-night-land-zh/
├── book/                       # 全书 17 章纯中文精校版与中英对照版 Markdown
├── corpus/
│   ├── en/                     # Standard Ebooks 提取的 17 章结构化英文原著 JSON
│   ├── zh/                     # 双审合卷后的 17 章中英逐段对齐 JSON
│   └── manifest.json           # 章节词数与段落统计总表
├── docs/                       # 零依赖静态双语平行珍藏阅读站（可直接部署 GitHub Pages）
│   ├── index.html              # 支持「黑曜永夜版 / 典藏棉纸版」双主题与三种阅读模式
│   ├── styles.css
│   ├── app.js
│   ├── data/                   # Web 阅读器章节 JSON 与专名典藏词典
│   └── downloads/              # 自动编译的纯中文版与中英双语版 EPUB 3.0 电子书
├── docs_spec/
│   ├── GLOSSARY.md             # 全书统一专有名词与十七章标准章名总表
│   └── STYLE_GUIDE.md          # 文学译制与反翻译腔五条铁律
└── scripts/
    ├── ingest_corpus.py        # Standard Ebooks XHTML 语料提取与专名频次扫描
    ├── prepare_chunks.py       # 带前文窗口的章节均衡切块工具
    ├── assemble_book.py        # 分块合卷、段落 1:1 校验、反翻译腔审计与 Markdown 导出
    └── build_epub.py           # 零外部依赖纯 Python EPUB 3.0 电子书编译器
```

### 本地预览与重新编译

```powershell
# 1. 合卷校验并生成 Markdown 与阅读站数据
python scripts/assemble_book.py

# 2. 编译纯中文版与中英双语版 EPUB 3.0 电子书
python scripts/build_epub.py

# 3. 启动本地阅读站预览
python -m http.server 4598 --directory docs
```

---

## 四、版权与授权协议

- **英文原著底本**：William Hope Hodgson, *The Night Land* (1912)，校勘底本源自 [Standard Ebooks](https://github.com/standardebooks/william-hope-hodgson_the-night-land)，属 **公有领域（Public Domain / CC0 1.0）**。
- **中文译文、专名典藏注释、阅读站界面与构建脚本**：采用 **CC BY-SA 4.0 / MIT** 开源协议发布，欢迎自由阅读、引用、制作有声书与衍生校勘。
