---
name: 公众号爆款文案生成器
description: 将碎片内容一键转化为爆款公众号图文，支持去AI味优化和HTML排版输出
---

# 公众号爆款文案生成器

将任意碎片内容素材，经过三阶段处理，输出可直接发布的公众号HTML文案。

## 工作流程

```
碎片素材 → [阶段1: 爆款初稿] → [阶段2: 去AI味] → [阶段3: HTML排版] → 成品HTML
```

## 使用方法

### 快速开始
1. 将素材文件放入 `inputs/` 目录
2. 告诉我："用 wechat-viral-writer 处理 inputs/xxx.md"
3. 我会依次执行三个阶段，最终输出HTML并打开

### 单独执行某阶段
- "只做爆款初稿"
- "只做去AI优化"  
- "只做HTML排版"

## 阶段说明

### 阶段1：爆款初稿生成
**输入**：任意碎片内容（笔记、想法、大纲）
**输出**：结构化的爆款文案（含标题、摘要、金句、情绪标注）

核心能力：
- 开头场景化钩子
- 反直觉/争议性观点
- 情绪曲线设计（好奇→共鸣→转折→升华）
- 金句埋点

详细Prompt见：[prompts/01-viral-draft.md](file:///prompts/01-viral-draft.md)

### 阶段2：去AI味优化
**输入**：阶段1的初稿
**输出**：更自然、更像真人写作的文案

核心规则：
- 短句至上（每句≤13字）
- 意群完整，逗号链路
- 禁用模板词（首先/其次/总之等）
- 口语化插入语
- 节奏变化

详细Prompt见：[prompts/02-de-ai.md](file:///prompts/02-de-ai.md)

### 阶段2b：视觉策划与配图 (必选)
**输入**：优化后的文案
**输出**：配图提示词 + 自动生成的图片文件

流程：
1. 使用 `prompts/02b-image-prompts.md` 分析文章并生成图片提示词（保存为 `outputs/xxx/02b_image_prompts.json`）。
2. **尝试调用内置图片生成工具**。
3. **重要**：如果内置工具失败（如报错 429），**必须**立即运行 `python scripts/jimeng_gen.py` 使用即梦 API 生成图片。
   - 脚本会自动读取 `02b_image_prompts.json`
   - 图片将保存在 `outputs/images/` 目录
   - 脚本运行完毕后，继续进行 HTML 排版。

### 阶段3：HTML排版输出
**输入**：阶段2的优化稿 + 图片列表
**输出**：可直接粘贴到公众号后台的HTML代码

排版特性：
- 绿色主题配色（#16a34a）
- 首字母装饰
- 章节编号分隔符
- 标题卡片区块
- 重点高亮标注
- 响应式适配

详细Prompt见：[prompts/03-html-format.md](file:///prompts/03-html-format.md)

## 输出规范

### 文案结构
```
【标题】：xxxxx
【摘要】：xxxxx（不超过120字）
【主情绪】：xxx + xxx

---

【开场钩子】
【痛点铺垫】
【正文第一段】「金句」
【正文第二段】
【转折/高潮】「金句」
【结尾】+ 互动引导
```

### 字数参考
- 短文案：800-1200字
- 中等文案：1500-2500字
- 长文案：3000-5000字

## 避坑红线

❌ 绝对化用语（最好、第一、100%）
❌ 诱导性表达（不转不是XX）
❌ 虚假承诺（保证有效）
❌ 敏感话题
❌ 搬运抄袭

## 目录结构

```
wechat-viral-writer/
├── SKILL.md              # 本文件
├── prompts/
│   ├── 01-viral-draft.md # 爆款初稿Prompt
│   ├── 02-de-ai.md       # 去AI味Prompt
│   ├── 02b-image-prompts.md # 图片策划Prompt
│   └── 03-html-format.md # HTML排版Prompt
├── scripts/
│   ├── output_manager.py # 输出目录管理工具
│   └── jimeng_gen.py     # 备用：即梦API生图脚本
├── inputs/               # 素材输入目录
├── outputs/              # 成品输出目录
│   └── YYYYMMDD_HHMMSS_项目名称/  # 每次运行的独立输出
│       ├── 01_draft.md            # 阶段1输出
│       ├── 02_deai.md             # 阶段2输出
│       ├── 02b_image_prompts.json # 阶段2b提示词
│       ├── images/                # 阶段2b图片
│       │   ├── illustration_1.webp
│       │   └── illustration_2.webp
│       └── 03_final.html          # 阶段3最终HTML
└── examples/             # 示例文件
```

**输出目录命名规则**：
- 格式：`YYYYMMDD_HHMMSS_项目名称`
- 项目名称从文章标题自动提取（前6个字符）
- 每次运行创建独立目录，不会覆盖历史输出

