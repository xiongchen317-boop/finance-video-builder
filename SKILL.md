---
name: finance-video-builder
description: |
  财经热点竖屏短视频全流程自动化制作。从选题到成品渲染，涵盖 ObsidianKB 规则读取、数据收集、口播因果链编写、TTS 生成、Whisper 时间轴、Pexels 素材检索下载、build_video.py 渲染、check_video.py 质检。
  
  触发条件：用户说"做一期视频"、"财经热点视频"、"发布视频"、"做个短视频"、"竖屏视频"，或明确指定一个财经/产业/科技热点主题并要求制作视频。要求视频在 `C:\Users\Admin\WorkBuddy\视频项目\{主题}\` 下统一组织。
agent_created: true
---

# Finance Video Builder — 财经竖屏短视频全流程构建

## 核心原则

此 skill 封装从零到交付的财经竖屏短视频制作流水线，核心信源为 `D:\ObsidianKB\财经热点雷达\`。

**铁律：不做资讯搬运，必须输出干货判断。每期视频教观众一个可复用的判断方法。**

## 触发判断

当用户说出以下信号之一时，加载此 skill：
- "做一期视频"
- "发布视频"
- "财经热点视频"
- 给了明确主题 + "竖屏"/"短视频"/"抖音"
- 带有具体财经/产业/科技主题，且隐含制作视频意图

## 固定项目目录

```
C:\Users\Admin\WorkBuddy\视频项目\{主题名}\
```

每期视频在 `视频项目/` 下创建独立子目录。**成品统一输出到 `C:\Users\Admin\WorkBuddy\视频项目\成品\`。**

目录结构：

```
视频项目/
├── 成品/                   ← 所有完结 mp4 统一取件
├── 素材使用记录.json        ← SHA256 去重
├── {主题名}/
    ├── content_logic_chain.json
├── narration.txt
├── narration_clean.txt
├── tts_config.json
├── audio_text_manifest.json
├── audio_asr_check.json
├── sync_table.json
├── template_config.json
├── material_manifest.json
├── real_news_search_log.json
├── build_video.py
├── check_video.py
├── audio/
│   ├── narration.mp3
│   ├── edge_word_boundaries.srt
│   └── whisper.json
├── raw/           (素材视频，不同步 GitHub/Obsidian)
└── output/        (成品 mp4，不同步)
```

---

## 完整工作流（逐步执行，禁止跳步）

### 阶段一：规则渐进式披露（必须先做）

按顺序读取以下文件，不可跳步：

1. `D:\ObsidianKB\财经热点雷达\AGENTS.md`
2. `D:\ObsidianKB\财经热点雷达\00_规则\00_当前生效规则唯一入口_置顶.md`
3. `D:\ObsidianKB\财经热点雷达\00_规则\00_其他模型读取Obsidian后的视频执行入口_置顶.md`
4. `D:\ObsidianKB\财经热点雷达\00_规则\00_其他模型防跑偏强制门禁_置顶.md`
5. `D:\ObsidianKB\财经热点雷达\00_规则\任务读取清单.md`
6. `D:\ObsidianKB\财经热点雷达\00_规则\00_财经干货内核与长期关注规则_置顶.md`
7. `D:\ObsidianKB\财经热点雷达\00_规则\00_DeepSeek-V4-PRO视频制作逐步执行细则_置顶.md`
8. `D:\ObsidianKB\财经热点雷达\00_规则\字幕音频规则.md`
9. `D:\ObsidianKB\财经热点雷达\00_规则\00_无视觉模型视频排版与真实素材合规规则_置顶.md`
10. `D:\ObsidianKB\财经热点雷达\90_模板\黄白字透明标题栏_财经热点竖屏工程模板_无素材版\README.md`
11. `D:\ObsidianKB\财经热点雷达\skills\real-news-material-retrieval\SKILL.md`
12. **SKILL 内置规则：** `references/平台合规规则.md`（热点关联、7日时效红线、权威信源）

**完成必须输出：`读取规则commit: <hash>` 和 `读取规则文件清单`。**

### 阶段二：数据收集

**前置门禁：时效性检查。数据发布/事件发生后超过 7 日，不具备热点关联资格，选题作废。**

根据选题主题，WebSearch 搜索当前事件的最新数据。核心数据源优先级：
1. 财联社 / 东方财富（中国市场）
2. 新华社 / 国务院 / 发改委（政策文件）
3. 雪球 / 知乎（行业分析）

数据需满足：可核查数字、明确口径、具体日期。

### 阶段三：内容逻辑链

写 `content_logic_chain.json`，固定格式：

```json
{
  "surfaceEvent": "",
  "marketReaction": "",
  "coreData": "",
  "transmissionMechanism": "",
  "realVariable": "",
  "blockingRisk": "",
  "judgmentMethod": "",
  "cleanEnding": ""
}
```

硬要求：
- `surfaceEvent` 不超过 1 句
- `transmissionMechanism` 必须说明价格/成本/需求/订单/供给/估值/现金流中的至少一个传导方向
- `judgmentMethod` 必须告诉观众以后遇到同类新闻该盯哪个信号
- `cleanEnding` 禁止评论诱导（"你怎么看"、"评论区站队"等）

### 阶段四：口播稿

先写 `narration.txt`（带 role 标注的完整版），再写 `narration_clean.txt`（纯口播）。

**只允许 7 类 role：** `fact / data / mechanism / variable / risk / method / conclusion`

关键约束：
- 连续 `fact` 不得超过 2 句
- 禁止重复陈述冒充逻辑（不能把同一个意思换词说 3 句）
- 结尾禁止评论诱导
- 目标 15-28 秒，强题最多 32 秒，8 句以内

**经验：先写口播，TTS 测时长，超时回稿删废话。** 不要提前在脑子里估算时长——edge-tts 的 Chinese 语音停顿比预想长很多。

### 阶段五：TTS 生成

固定配置（不可私下修改）：
```json
{
  "engine": "edge-tts",
  "voice": "zh-CN-YunxiNeural",
  "rate": "+5%",
  "volume": "+0%",
  "boundary": "SentenceBoundary"
}
```

步骤：
1. 用 Python `edge_tts.Communicate` 读取 `narration_clean.txt`
2. 保存为 `audio/narration.mp3`
3. 用 `ffprobe -v error -show_entries format=duration` 实测时长
4. 如超时（>28s 或 >32s），回稿删废话，重跑 TTS
5. 写 `tts_config.json` 和 `audio_text_manifest.json`

**关键经验：** edge-tts 在中文句号后插入极长停顿。如果不想删废话但时长超了，先尝试把 `narration_clean.txt` 中多个句子合并成一行（减少换行 = 减少停顿）。如果仍超时，缩短每个句子到 10-15 字以内。

### 阶段六：Whisper 时间轴

1. 用 `whisper.load_model("small")` + `model.transcribe("audio/narration.mp3")`
2. 输出保存到 `audio/whisper.json`
3. 生成 `audio/edge_word_boundaries.srt`

**关键经验：** SRT 每句话拆得越短越好——aim for < 13 个汉字 per 字幕条目。build_video.py 会对 SRT 句子做 14-char split，但 check_video.py 的 Caption 上限是 13.5 单位。**避免触发这个边界，把 SRT 句子预先拆分到 <= 12 汉字。**

14-segment SRT 示例（7 句口播拆成 14 段）：
```
1
00:00:00,000 --> 00:00:01,900
前 6-8 字，

2  
00:00:01,900 --> 00:00:03,460
后 6-8 字。
```

### 阶段七：素材检索

**平台合规前置：画面与主题匹配。中国队经济不可用外籍人物/外国场景。**

按 6 级顺序检索：
1. 新闻主体真实公开视频
2. 官方发布会 / 官方活动
3. 事件相关真实场景
4. 行业 B-roll
5. Pexels 通用补充
6. 本地旧素材（默认禁用）

当前环境（无浏览器/视频下载能力）：直接进入 `pexelsFallbackMode=true`。

Pexels 检索步骤：
1. **先读去重：** 加载 `C:\Users\Admin\WorkBuddy\视频项目\素材使用记录.json`，获取所有历史已用 SHA256
2. 用 Python `requests` 调 Pexels API，搜索 5 个不同 query
3. 筛选 `quality=(hd|full_hd) and width>=1920` 的候选项
4. 用 PowerShell `Invoke-WebRequest` 下载（不是 curl！）
5. 对每个下载文件算 SHA256
6. **硬去重：** 如果 SHA256 命中历史记录，删掉已下载文件，取下一个候选项重试。确保 5 个素材的 SHA 全部不在历史记录中。
7. 写 `real_news_search_log.json` 和 `material_manifest.json`

**🔴 素材去重红线：** 近期使用过的素材 SHA256 严禁复用。`素材使用记录.json` 在 `C:\Users\Admin\WorkBuddy\视频项目\` 下统一管理。每期完成后必须追加当期素材记录。

**5 个素材 scene 映射建议（26.9 秒视频）：**
- 数据/服务器机房（事实 + 数据）
- 芯片/电路板（传导机制）
- 电力/能源设施（变量 + 风险）
- 光缆/通信网络（风险 + 方法）
- 科技/AI 数字（结论）

### 阶段八：配置和渲染

复制模板文件（从 ObsidianKB）：
```bash
cp "D:/ObsidianKB/财经热点雷达/90_模板/黄白字透明标题栏_财经热点竖屏工程模板_无素材版/build_video.py" .
cp "D:/ObsidianKB/财经热点雷达/90_模板/黄白字透明标题栏_财经热点竖屏工程模板_无素材版/check_video.py" .
cp "D:/ObsidianKB/财经热点雷达/90_模板/黄白字透明标题栏_财经热点竖屏工程模板_无素材版/make_audio_asr_check.py" .
cp "D:/ObsidianKB/财经热点雷达/90_模板/黄白字透明标题栏_财经热点竖屏工程模板_无素材版/template_config.json" .
```

写 `template_config.json`：
- 7 个 overlay 页面，每页 3 行
- 上面 2 行黄字（`MainAccent` + `BigNumber`），下面 1 行白字（`TagLine` 或 `PanelSmall`）
- 标准 y 坐标：`166 / 315 / 430`
- 标题文字盒间距 ≥ 18px，不压顶不伸入主画面
- 5 个 source，`mainVideoHeight=760`

写 `sync_table.json`：
- **行数必须与 SRT 段数一致**（14 行 = 14 段 SRT）
- 每行绑定：textId, audioStart, audioEnd, narration, caption, overlay, materialFile

### 阶段九：渲染和质检

```bash
python build_video.py
python make_audio_asr_check.py  # 等 Whisper 加载模型，约 20 秒
python check_video.py
```

### 阶段十：素材去重归档（每期必须执行）

check_video.py 通过后，立即将本期 5 个素材的 SHA256 追加到统一去重记录：

1. 读取 `C:\Users\Admin\WorkBuddy\视频项目\素材使用记录.json`
2. 从 `material_manifest.json` 提取本期的 `file` / `sha256` / `visualSubject`
3. 追加新项目条目到 `materials` 数组
4. 写回文件
5. 将成品 mp4 复制到统一取件目录

```bash
cp "output/{输出文件名}.mp4" "C:/Users/Admin/WorkBuddy/视频项目/成品/"
```

**所有完结视频最终统一在 `C:\Users\Admin\WorkBuddy\视频项目\成品\` 下取件。** 每期工程文件留在各自子目录，成品集中到这一个目录。

格式：
```json
{
  "project": "本期主题名",
  "date": "YYYY-MM-DD",
  "output": "输出文件名.mp4",
  "records": [
    {"file": "raw/shot_01.mp4", "sha256": "<hash>", "visual": "画面描述"},
    ...
  ]
}
```

check_video.py 的常见失败及修复：

| 失败信息 | 原因 | 修复 |
|---------|------|------|
| `caption text too long` | SRT 句子太长，split 出 ≥ 14 字 chunk | 把 SRT 句子拆到 ≤ 12 字 |
| `sync row does not match ASS` | sync_table 行数 ≠ ASS Caption 数 | sync_table 行数必须 = SRT 段数 |
| `title page has too few` | 某页标题不足 3 行 | 确保每页同时有黄字和白字 |
| `audio_asr_check.json missing` | 忘记跑 ASR 检查 | 先跑 `make_audio_asr_check.py` |
| `dateLabel must match YYYYMMDD...` | dateLabel 格式不匹配 | 严格格式：`20260616 公开资料整理 不构成投资建议`，不夹带其他文字 |
| `real_news_search_log.json missing topic/retrievalCapability/selectedMode/queries` | search_log schema 不符 | 必须含 `topic`(string)、`retrievalCapability`(bool)、`selectedMode`("pexelsFallbackMode")、`queries`(至少4条含level 1-3) |
| `sourceLevelName does not match sourceLevel` | 等级名不对 | Level 5 必须为 `Pexels 通用素材补充` |
| `sourceLevel 5 requires degradeReason` | 缺降级理由 | Level≥4 需 `degradeReason` 和 `upperLevelSearchEvidence` 两个字段 |
| `colorMode must be color` | 值错误 | `colorMode` 必须为 `"color"`，不是 `"natural"` |
| `missing historical/silent disclosure field: isHistoricalFootage` | 缺披露字段 | 每个source必填 `isHistoricalFootage`(false)、`isSilentSource`(false)、`historicalFootageDateOrPeriod`("N/A")、`historicalFootageDisclosure`、`materialType` |
| `looks black-white or low-saturation` | 素材色彩饱和度不足 | 替换为更丰富的素材（白色/灰色为主画面会被帧色彩分析拦截） |
| `caption text not found in final spoken script` | narration首字符为数字被误删 | `strip_role_prefixes` 正则把"5月"的5当role前缀删除。在narration前加非数字中文字符（如"我国"）绕过 |
| `pexelsFallbackMode requires top-level upperLevelSearchEvidence` | 顶层字段缺失 | `material_manifest.json` 顶层需 `upperLevelSearchEvidence`、`toolLimitationReason`、`fallbackDisclosure` 三个字符串字段 |

---

## 本期成功经验摘要

1. **edge-tts 停顿问题**：中文句号后的停顿极长。不要用段落分隔句子，先试合并成一行。如果仍超时，缩短句子到 ≤ 15 字。
2. **SRT 拆分粒度**：预先把每个口播句拆成 2 段 SRT（≤ 12 字），避免触发 14-char Caption 上限。
3. **sync_table 行数**：必须等于 SRT 段数（不是口播句数）。
4. **Pexels CDN**：在 Windows 上用 PowerShell `Invoke-WebRequest`，不要用 Git Bash 的 `curl`。
5. **Pexels 关键词匹配**：Pexels 搜中文主题时用英文关键词；点击率最高的英文词组合为 `data center`、`circuit board`、`power grid`、`fiber optic`、`CPU close-up`。
6. **先压缩后渲染**：TTS → ffprobe 测时 → 如果超时（>28s），回稿删废话重跑 TTS，不直接改 rate 或换音色。
7. **素材语义匹配**：宏观经济数据视频应使用工厂/港口/商场/工地等真实场景，避免服务器/芯片/网线等科技泛素材撑全片。只在"高技术制造"段落短暂出现科技画面。
8. **字幕不拆数字单位**：`社零同比-0.6%` 必须完整保留在同一字幕条内，不拆为"社零同比"+"-0.6%"。
9. **material_manifest 写入时机**：`make_audio_text_manifest.py` 会覆盖 `material_manifest.json`。配置写入→build→再补写 manifest→再 check。
10. **check_video.py strip_role_prefixes** bug：narration 开头为数字（如"5月"）会被误删。在 narration 前加非数字中文字符（如"我国"）绕过。修复应改 check_video.py 正则，但不能改模板文件。

## 参考资源

- 模板目录：`D:\ObsidianKB\财经热点雷达\90_模板\黄白字透明标题栏_财经热点竖屏工程模板_无素材版\`
- 素材检索 skill：`D:\ObsidianKB\财经热点雷达\skills\real-news-material-retrieval\SKILL.md`
- 失败案例库：`D:\ObsidianKB\财经热点雷达\03_失败案例\`
- 已发布视频：`D:\ObsidianKB\财经热点雷达\06_发布记录\`
- **平台合规规则：** `references/平台合规规则.md`（热点关联、7日时效、权威信源、正向引导）
- **视频制作经验库：** `references/视频制作经验库.md`（数据口径、素材匹配、三轨同步、技术踩坑、流程纪律）
