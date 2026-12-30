# My Life on Earth · 我在地球上的日子

A personal photo yearbook on a watercolor globe. Choose a year, then follow two bears and a rabbit through the places in your Photos library.

**[下载 Mac 版 · Download for Mac](https://raw.githubusercontent.com/ruomengd/my-life-on-earth/d68b3a466b58217d6b82c97685b3e6160df98988/downloads/My-Life-on-Earth-Mac.zip)** · v1.3.0 · macOS 15+ · Apple silicon & Intel

**[完整仓库 v1.4.0 · Skill + MP4](https://github.com/ruomengd/my-life-on-earth/archive/refs/tags/v1.4.0.zip)** · 需要一次生成每日旁白、年末信和视频时，请下载完整仓库。独立 Mac 应用仍为 v1.3.0。

## 用自己的 Agent 生成 · Run with your agent

[下载完整仓库 ZIP · Download repository](https://github.com/ruomengd/my-life-on-earth/archive/refs/heads/main.zip) · [Skill](.agents/skills/my-life-on-earth/SKILL.md) · [生成规范 · Workflow](YEARBOOK.md)

在 Mac 上解压完整仓库，或运行 `git clone https://github.com/ruomengd/my-life-on-earth.git`。用本地 Codex 打开仓库根目录，新建对话，发送下面一句话。仓库自带 Skill 和预编译应用，无需全局安装 Skill。单独的 Mac 应用 ZIP 不含 Skill。

> $my-life-on-earth 帮我生成 2026 年私人回放。允许读取我的 Apple 照片和当前登录的 ChatGPT 里与这一年有关的对话，只发送一次提问，附上去重后的照片日期，让 ChatGPT 结合历史对话和记忆一次写完每天的双语旁白和年末信。生成中英文手记、照片与对话统计和一封信。只保存在本机，不要发布。

换成年份和自己的称呼即可。首次使用请本人处理 macOS 照片权限和必要的网页登录。无需提供密码或 Cookie。多人共用浏览器时请指定账号。只想看照片可以直接说「只用照片」。如果看不到 Skill，要求 Agent 先读 `.agents/skills/my-life-on-earth/SKILL.md` 再按上述范围执行。需要让 Agent 有权在这台 Mac 上执行命令，处理本地文件，使用 Python 3.9+。若选择在线对话，还需浏览器操作能力。应用未经 Apple 公证，遇到拦截时可按下方步骤从源码构建。

Open the full checkout in a local Mac agent. In Codex, start a new chat in the repository and invoke the [repository skill](https://learn.chatgpt.com/docs/build-skills). Other agents can read the linked SKILL.md and follow the same steps. Requires macOS 15+, Python 3.9+ and local command execution. Browser control is needed for signed-in chat history. You handle system permission prompts and sign-in.

> $my-life-on-earth Make my private 2026 yearbook. Use Apple Photos and relevant chats in my current ChatGPT account. Send one prompt with the unique photo dates for daily bilingual memories and my year-end letter together. Include bilingual notes, photo and chat insights, and one letter. Keep everything local and do not publish.

The agent may process selected text through its model. The prompt includes photo dates and an optional name. The agent imports the response locally. Missing days are reported without another prompt. Chat counts require independently dated data. Use Photos alone if you prefer to avoid online processing. Never give the agent passwords, cookies or tokens. Each run creates a new folder under `~/Library/Application Support/My Life on Earth/Runs/`. The final private HTML embeds personal data. Hiding a panel does not redact the file.

## 竖屏视频 · Local MP4

给 Agent 的追加指令可以写「再导出竖屏 MP4，包含私人手记和对话旁白，只保存到本机」。只需要照片时，省略私人内容。脚本在本地生成中文 720 × 1280 照片翻页视频，配有地球定位、插画和音乐。每组停留五秒，片头和片尾共九秒。年末信单独保留。照片本身、日期和地点也可能涉及隐私，分享前请检查。

To export a portrait film from a finished Skill replay, run the following from the repository root with Python 3.10+ on macOS. Replace the two paths with local paths outside the checkout. Choose a new output filename.

```sh
ENV_DIR="$(mktemp -d)/movie"
python3 -m venv "$ENV_DIR"
"$ENV_DIR/bin/python" -m pip install pillow numpy imageio-ffmpeg babel
"$ENV_DIR/bin/python" tools/movie.py "/path/to/Private-YEAR-ID.html" "/path/to/year.mp4"
```

Append `--private` to include the scene notes and ChatGPT memories in the pixels. They cannot be hidden afterwards. Optionally pass `--font "/path/to/Chinese.ttf"`. The movie uses Chinese captions. The interactive HTML retains both languages and the separate year-end letter.

### 统计页 · Interactive yearbook

- **日历 · Days** — 点月份查看入选照片数和所在城市。可回到入选最多的一天、最长连续拍照记录。Counts use selected photos for streaks, weekday patterns and monthly highlights.
- **足迹 · Places** — 同日多城、反复往来的城市组合、重访与常拍城市。相邻两站最远只比较连续站点。七天内累计最远按出发站最后一张到抵达站第一张的日期累计各段球面距离，跨多段时显示。Repeated pairs are consecutive selected cities in either direction. They do not imply direct flights.
- **镜头 · Scenes** — 以照片组为单位统计美食、夜景、风景等场景。Each group gets one scene label.
- **对话 · Chats** — 只对有数据的私人回放显示。网页检索是抽样，不能当作全部历史。可选提供本机 ChatGPT 导出 ZIP，按 Mac 本地日期统计当前对话分支的用户发言数、聊天日、重合日和特别日子。照片按拍摄地日期，跨时区时可能差一天。Matched dates show overlap, not proof of what a chat was about. A supplied export gives counts for that file. Browser samples are labeled separately. Hiding notes also hides this panel.

For an offline smoke test from the root, run `python3 tools/skill_test.py` with Node.js installed. This uses a temporary home directory, fictional data and the actual packaged template. It never requests Photos or ChatGPT access.

## 单独使用 Mac 应用 · Standalone app

解压后把应用拖到「应用程序」，打开后选择年份，授权访问照片并生成。无需安装开发工具。需要含日期和定位的照片，iCloud 原片可能需要联网下载。生成后可在 Mac 上播放，或用同一可信 Wi-Fi 下的手机扫码观看。此版本只有本地签名，未经 Apple 公证，首次打开可能被系统拦截。下方提供源码构建方法。

Unzip, drag the app to Applications, open it and choose a year. Grant Photos access to generate your replay. Use geotagged photos with capture dates. iCloud originals may require a connection. No developer tools are needed for the download. This build is ad hoc signed and has no Apple notarization. macOS may block it. Source build instructions follow.

已有旧版回放时，请用新应用重新生成，先备份需要保留的同年 HTML。安装包仅含应用与通用素材。个人照片、聊天导出包和生成的回放请保存在仓库之外。

Back up any replay you want to keep, then regenerate your year with the updated app. Existing HTML files do not update automatically. Keep your own exports outside this repository.

### 一封私人年末信 · One private letter

[年度回放规范 · Annual workflow](YEARBOOK.md) covers photo selection, conversation matching, writing, names, privacy and exports.

在本机打开回放，进入「年末小结 → 导入年末信」，选择 UTF-8 TXT。年末页只展示一封信。可另存文字或单独导出无声信件视频。普通旅行视频和海报不会带信。隐藏手记也会隐藏信件入口。导入仅对当前标签页生效。私有 HTML 副本内嵌信件，隐藏不等于删除，请不要发送此文件。

In a local replay, open **Year in review → Import letter** and select a UTF-8 text file. Save the text or export a separate silent letter video. The travel video never includes the letter. Imported letters last until reload. A private HTML copy created with the optional tools embeds the letter, even when hidden. Never share that file.

Mac 应用不会自行登录或操作 ChatGPT。需要生成信件时，可让已授权的浏览器助手按规范使用本机模板和指定称呼。也可以直接使用任意来源的成稿。生成旅行回放不需要 ChatGPT。

A browser-capable assistant with your permission can follow the workflow to request a letter using your local prompt and preferred spelling. The app itself does not sign in to ChatGPT or require an account. You can also bring a finished letter from any source.

### 保存与分享 · Save & share

- **统计图** · 在右上角点「保存与分享」，保存 1080 × 1440 PNG。只含年度汇总数字、月份和插画，不含照片、地名、路线或手记。
- **视频** · 选择第一帧和最后一帧，可选配乐。每帧约四秒，末尾三秒展示全年统计图，即使只截取一段也会包含全年统计。导出期间保持标签页在前台，预览后再保存。长视频占用更多内存。
- **手记** · 回放默认显示，可随时隐藏。每次打开导出面板都默认不带手记。勾选并确认后，文字会直接出现在视频里。视频仍含所选照片和城市名，分享前请逐帧检查。不要公开原始 HTML。

Choose **Save & share** to save a 1080 × 1440 PNG with aggregate statistics and artwork only. For a 720 × 1280 video, choose the first and last frames, music and optional notes. Allow four seconds per frame plus a three-second full-year poster, even for short clips. Keep the tab visible. Preview before saving. Recent Chrome is recommended. Format depends on the browser’s MediaRecorder support (MP4 or WebM). Playback starts with notes visible. Video export excludes notes by default each time you open the panel. Videos still show photos and city names.

### 年末小结 · Year in review

「最忙的行李箱」按各月入选照片涉及的不同城市数统计，并列时海报列出月份或并列月数。「相机先吃」统计识别出食物、餐具或饮品场景的日期数。夜景与餐饮同一天只表示两种画面都出现过。绕地球圈数按约 40,030 公里一圈换算。

The busiest month counts distinct cities with selected photos, including ties. Food days count dates with food, tableware or drink scenes. Scene labels are estimates. One lap represents about 40,030 km.


点「年末小结」或播放到最后，查看城市、国家和地区、回放中的日期数，以及相邻站点的球面距离之和。可切换公里和英里。坐标经过取整，里程是估算值。每站以城市和国家代码去重，社区不单独计数。

Open Year in review or play to the end. Distance sums great-circle arcs between rounded stop coordinates. Switch between km and miles. City names are counted once per country code. Days count distinct dates in the replay.

### 从 ChatGPT 一键整理 · ChatGPT export

在任意个人账号中[申请导出数据](https://help.openai.com/en/articles/7260999-exporting-your-chatgpt-history-and-data)，把 ZIP 保存在项目目录之外。用 Mac 打开新生成的本地回放，点 **年末小结 → 从 ChatGPT 导出包生成**，选择 ZIP 或 conversations.json。无需解压、登录或提供密钥。

每月最多一条双语手记。程序按 Mac 本地日期筛选当年用户发言，优先当前对话分支，按主题出现的天数选取模板，标在该主题第一次出现的日期。没有匹配时只统计有可用发言的天数。结果可能误读上下文，可随时移除。不会把原话写入回放。

[Export ChatGPT data](https://help.openai.com/en/articles/7260999-exporting-your-chatgpt-history-and-data) and store the ZIP outside this project. In a new local replay, choose **Year in review → Use ChatGPT export** and select the ZIP or conversations.json. Processing stays in the browser tab. A keyword heuristic counts distinct days per theme in eligible user messages and picks one bilingual template per month. Dates use the Mac time zone. Review before showing anyone.

Use a modern browser with DecompressionStream. Archives can contain conversations.json or numbered chunks, stored or deflated, up to 128 MiB per JSON and 512 MiB total. ZIP64 and encrypted archives are unsupported. Test with Node 23+ and Python 3 using `node tools/journal.test.cjs` and `node tools/recap.test.cjs`.

### 可选手记 · Optional notes

可用任意工具整理你愿意保留的对话片段，也可以自己写。在 Mac 本地回放的「年末小结」点「导入手记」，选择 UTF-8 JSON 文件。每个日期一条，中英文各不超过 180 字符，年份与回放一致。手记按日期列在末页，播放时随照片显示，优先匹配当天，否则找前后七天内最近的手记并标为「那几天还在想」。ChatGPT 自动月记还可回退到同月，并标为「本月手记」。没有匹配时保留照片配文。只在当前页面生效，刷新后清除，不随扫码分享。无需提供账号或完整聊天记录。

Write your own notes or ask any assistant to summarize selected conversations. In the local file on Mac, choose **Year in review → Import notes**. Use one bilingual entry per date in the selected year, up to 180 characters per language. Notes appear during playback and in the yearbook. Exact dates take priority, followed by the nearest note within seven days marked “Around then”. Automatic ChatGPT summaries can also fall back to the same month marked “This month”. Unmatched photos keep their captions. Reload to clear. Notes stay in the tab and are excluded from QR sharing.

```json
[
  {
    "date": "2026-04-12",
    "zh": "上个月还在练习怎么开口。今天，居然是我先打的招呼。",
    "en": "Last month I was rehearsing what to say. Today I said hello first."
  }
]
```

## 从源码构建

需要 Mac、macOS 15 或更新版本、Python 3 和 Apple 命令行工具。缺少 Swift 编译器时可运行 `xcode-select --install`。首次构建需要这些工具。后续直接在个人的“应用程序”目录打开 My Life on Earth。

1. 下载源码并解压。打开终端，进入项目文件夹，运行 `./Start.command`。也可在系统允许的情况下双击该文件。
2. 选择年份和语言，点击生成并授权照片访问。限制访问时只能使用获准访问的照片。只处理含定位、拍摄日期的静态照片，iCloud 原片可能需要网络。
3. 等待回放在浏览器中打开。点播放才会启动配乐，右上角可静音。打开系统的“减少动态效果”后会关闭云朵起伏。

## Build from source

On a Mac with macOS 15+, Python 3 and Xcode Command Line Tools, run `./Start.command`. The script builds a locally signed app under `~/Applications`, replacing an earlier build of the same name. Select a year, grant Photos access and generate. The photo library remains unchanged. Run the script again after editing. The optional iOS Swift Playgrounds project is populated by the build. It needs Xcode and signing and has not been device-tested.

## Personalize

- `assets/companions.png` is a transparent 2 × 2 sheet. Top row is greeting and food. Bottom row is sightseeing and night. Keep the same grid when replacing it.
- `assets/Cloud-Waltz.mp3` loops during playback. Replace with a recording you can distribute.
- `earth.html` holds the globe, motion, titles, controls and bilingual storytelling. Edit the opening styles and the notes function here.
- `Render.swift` picks a pose and short bilingual note per group using on-device Vision labels. No remote caption API is required.
- `Import.swift`, `Orientation.swift` and `Privacy.swift` handle grouping, image orientation, ranking, near-duplicate removal and conservative filtering. Rebuilding can trigger a fresh Photos permission prompt.

## 隐私与限制 · Privacy

分享前请检查内容。生成的 HTML 内嵌照片、位置和日期，保存在本机 `~/Library/Application Support/My Life on Earth/`。不要上传 HTML 到 Git 或公开网站。自动过滤可能漏掉敏感图，也会排除普通照片。扫码分享默认关闭，开启后同一网络里持链接者可通过 HTTP 访问当年回放，10 分钟后停止服务。仅在可信网络使用。地点根据附近的地名和时区估算，部分地点为街区。

Keep generated HTML private. It embeds personal photos, times and approximate locations. Automated screening can miss sensitive images. Optional QR sharing serves a private replay over plain HTTP for ten minutes to anyone with the link on a reachable network. Use trusted networks only. City labels are nearest-place estimates. No personal library or replay is included in this repository.

## Credits

Three.js r160 (MIT, see work/LICENSE). [GeoNames cities15000](https://www.geonames.org/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), adapted for local coordinates, time zones and bilingual names. [Natural Earth](https://www.naturalearthdata.com/) public-domain 1:50m land polygons rasterized for the globe. Ma Shan Zheng (subset) and Caveat under SIL OFL, see work/kai-license and work/caveat-license. Companion art generated with OpenAI Image using personal plush references. Original instrumental generated with OpenAI Sound.

### Photo selection and privacy

The privacy check in `Privacy.swift` is independent of aesthetic scores. It rejects sensitive text, detected codes and document-like layouts. A face, sign or rectangular shape alone does not disqualify a photo. Similar photos within a stop are compared using Vision feature prints. To exclude a specific private example locally, place a copy in `~/Library/Application Support/My Life on Earth/Local exclusions/` and generate again. The app checks visual similarity against that folder. This is an extra safeguard, not a guarantee. Only the local user sees that directory.

### City labels

The offline index links scheduled airports to nearby named municipalities using [OurAirports](https://ourairports.com/data/) and GeoNames. Outside airports, the resolver excludes neighborhood records and uses administrative codes, distance and population to estimate a city. Up to eleven photos spaced through each visit vote for the displayed city. This is a travel label, not a municipal boundary lookup. A visit spanning multiple cities still gets one label.

The index is bundled. To rebuild it, run `python3 tools/city_index.py` before building. To check the resolver, run `swiftc Import.swift Render.swift Privacy.swift Orientation.swift tools/CityTests.swift -o work/city-tests && work/city-tests`.

Neighborhood estimates use a separate GeoNames cities500 index. For each local date, a majority of up to 21 evenly sampled photo positions must agree on a nearby area within 1.8 km. The location label describes the day, not an exact address. Airport matches take precedence. A language without an available area name falls back to city and country. The HTML now contains more specific location labels, so keep it private unless you intend to share them.
