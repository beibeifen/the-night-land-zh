# 《夜之地》（The Night Land）— 中文全译本 & 中英对照阅读站

本仓库收录威廉·霍普·霍奇森（William Hope Hodgson）1912 年长篇幻想小说 **《夜之地》（*The Night Land*，全书 17 章、2,288 自然段、196,903 英文词）** 的开源中文白话全译本（共 295,807 字）、中英逐段对照静态阅读站及零依赖 EPUB 3.0 电子书构建脚本。

---

## 一、关于原著与译本

《夜之地》（1912）是早期宇宙恐怖（Cosmic Horror）与“垂死地球”（Dying Earth）题材的代表性设定作品（前半部描绘太阳熄灭后人类最后金属巨堡被“静默之屋”“守望巨灵”“默行者”围困的宏大永夜图景，后半部则是极具爱德华时代言情通俗趣味的孤身跨荒原寻爱与返程记叙——这一头重脚轻的反差也是该书百余年来在欧美书评界毁誉参半的原因）。

原著英文采用刻意模仿十七世纪英语的仿古散文体写成，句式高度缠绕冗长。本译本基于 [Standard Ebooks](https://standardebooks.org/ebooks/william-hope-hodgson/the-night-land) 校勘的 CC0 公有领域底本，按 **《译名总表》**（[`docs_spec/GLOSSARY.md`](./docs_spec/GLOSSARY.md)）与 **《现代文学白话译制五原则》**（[`docs_spec/STYLE_GUIDE.md`](./docs_spec/STYLE_GUIDE.md)）完成全书 17 章 1:1 段落对齐翻译。

---

## 二、目录结构与本地使用

```text
the-night-land-zh/
├── book/
│   ├── chapter-01..17.md             # 全书 17 章纯中文 Markdown
│   ├── chapter-01..17-bilingual.md   # 全书 17 章中英对照 Markdown
│   └── THE_NIGHT_LAND_COMPLETE_ZH.md # 单卷合订本中文全译本（29.58 万字）
├── corpus/
│   ├── en/                           # Standard Ebooks 提取的 17 章英文 JSON
│   ├── zh/                           # 17 章中英逐段对齐 JSON
│   └── manifest.json
├── docs/                             # 零依赖静态中英对照阅读站（支持永夜黑/棉纸白双主题）
│   └── downloads/
│       ├── the-night-land-zh.epub
│       └── the-night-land-bilingual.epub
├── docs_spec/
│   ├── GLOSSARY.md                   # 全书专有名词统一译表
│   └── STYLE_GUIDE.md                # 现代文学白话译制五原则与标杆参照
└── scripts/                          # 语料提取、切块、合卷审计与 EPUB 3.0 构建脚本
```

```powershell
# 合卷审计并编译纯中文版与中英对照版 EPUB 3.0
python scripts/assemble_book.py
python scripts/deep_audit.py
python scripts/build_epub.py

# 启动本地阅读站预览
python -m http.server 4598 --directory docs
```

---

## 三、授权协议

- **英文原著底本**：William Hope Hodgson, *The Night Land* (1912)，源自 Standard Ebooks（Public Domain / CC0 1.0）。
- **中文译文、阅读站前端与构建脚本**：CC BY-SA 4.0 / MIT 开源协议。
