# My Life on Earth · 我在地球上的日子

A personal photo yearbook on a watercolor globe. Choose a year, then follow two bears and a rabbit through the places in your Photos library.

**[下载 Mac 版 · Download for Mac](https://raw.githubusercontent.com/ruomengd/my-life-on-earth/v1.5.0/downloads/My-Life-on-Earth-Mac.zip)** · v1.5.0 · macOS 15+ · Apple silicon & Intel

**[完整仓库 v1.5.0 · Skill + MP4](https://github.com/ruomengd/my-life-on-earth/archive/refs/tags/v1.5.0.zip)** · 需要一次生成每日旁白、年末信和视频时，请下载完整仓库。独立 Mac 应用只负责照片回放。

## 用自己的 Agent 生成 · Run with your agent

[下载完整仓库 ZIP · Download repository](https://github.com/ruomengd/my-life-on-earth/archive/refs/heads/main.zip) · [Skill](.agents/skills/my-life-on-earth/SKILL.md) · [生成规范 · Workflow](YEARBOOK.md)

在 Mac 上解压完整仓库，或运行 `git clone https://github.com/ruomengd/my-life-on-earth.git`。用本地 Codex 打开仓库根目录，新建对话，发送下面一句话。仓库自带 Skill 和预编译应用，无需全局安装 Skill。单独的 Mac 应用 ZIP 不含 Skill。

> $my-life-on-earth 帮我生成 2026 年私人回放。允许读取我的 Apple 照片和当前登录的 ChatGPT 里与这一年有关的对话，只发送一次提问，附上去重后的照片日期，让 ChatGPT 结合历史对话和记忆一次写完每天的双语旁白和年末信。生成中英文手记、照片与对话统计和一封信。只保存在本机，不要发布。

可以把 ChatGPT 换成你授权的其他智能助手，前提是它能读取你的历史对话或记忆。生成时会按真实来源署名。首次使用请本人处理 macOS 照片权限和必要的网页登录。无需提供密码或 Cookie。多人共用浏览器时请指定账号。只想看照片可以直接说「只用照片」。如果看不到 Skill，要求 Agent 先读 `.agents/skills/my-life-on-earth/SKILL.md` 再按上述范围执行。需要让 Agent 有权在这台 Mac 上执行命令，处理本地文件，使用 Python 3.9+。若选择在线对话，还需浏览器操作能力。应用未经 Apple 公证，遇到拦截时可按下方步骤从源码构建。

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

Append `--private` to include the scene notes and assistant memories in the pixels. They cannot be hidden afterwards. Optionally pass `--font "/path/to/Chinese.ttf"`. The movie uses Chinese captions. The interactive HTML retains both languages and the separate year-end letter.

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

### 给你的年末信 · A year-end letter for you

地图和年末小结共用一个窗口。点「年末小结」切换，点「回到地图」回到原来的位置。展开信封即可阅读，署名来自实际写信的助手。隐藏手记会一起隐藏照片便签、对话旁白和信件。信件只在回放中阅读，分享视频和海报不会带上它。

You can replace ChatGPT in the example request with an assistant that can access your own conversation history. The Skill passes its actual name via `finish RUN-ID --assistant "Assistant name"`. When the source is unknown, attribution is omitted. The replay does not sign in to a service. A compatible response uses the same one-request text format, regardless of provider. The optional raw conversation ZIP statistics parser is specific to ChatGPT exports.

### 保存与分享 · Save & share

- **统计图** · 在右上角点「保存与分享」，保存 1080 × 1440 PNG。只含年度汇总数字、月份和插画，不含照片、地名、路线或手记。
- **视频** · 选择第一帧和最后一帧，可选配乐。每帧约四秒，末尾三秒展示全年统计图，即使只截取一段也会包含全年统计。导出期间保持标签页在前台，预览后再保存。长视频占用更多内存。
- **手记** · 回放默认显示，可随时隐藏。每次打开导出面板都默认不带手记。勾选并确认后，文字会直接出现在视频里。视频仍含所选照片和城市名，分享前请逐帧检查。不要公开原始 HTML。

Choose **Save & share** to save a 1080 × 1440 PNG with aggregate statistics and artwork only. For a 720 × 1280 video, choose the first and last frames, music and optional notes. Allow four seconds per frame plus a three-second full-year poster, even for short clips. Keep the tab visible. Preview before saving. Recent Chrome is recommended. Format depends on the browser’s MediaRecorder support (MP4 or WebM). Playback starts with notes visible. Video export excludes notes by default each time you open the panel. Videos still show photos and city names.

### 年末小结 · Year in review

「最忙的行李箱」按各月入选照片涉及的不同城市数统计，并列时海报列出月份或并列月数。「相机先吃」统计识别出食物、餐具或饮品场景的日期数。夜景与餐饮同一天只表示两种画面都出现过。绕地球圈数按约 40,030 公里一圈换算。

The busiest month counts distinct cities with selected photos, including ties. Food days count dates with food, tableware or drink scenes. Scene labels are estimates. One lap represents about 40,030 km.


点「年末小结」或播放到最后，查看城市、国家和地区、回放中的日期数，以及相邻站点的球面距离之和。距离以公里显示。坐标经过取整，里程是估算值。每站以城市和国家代码去重，社区不单独计数。

Open Year in review or play to the end. Distance sums great-circle arcs between rounded stop coordinates. Distances are in kilometres. City names are counted once per country code. Days count distinct dates in the replay.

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
