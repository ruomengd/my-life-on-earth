# My Life on Earth

[English](README.md) · **简体中文**　　[下载 Mac 应用](https://raw.githubusercontent.com/ruomengd/my-life-on-earth/v1.6.0/downloads/My-Life-on-Earth-Mac.zip) · [下载完整项目](https://github.com/ruomengd/my-life-on-earth/archive/refs/tags/v1.6.0.zip)

把一年的相册铺在水彩地球上。两只熊和一只兔子，陪你从一月翻到十二月。

![打开回放，跟着三只小伙伴转动地球](docs/images/map-zh.jpg)

到了一个城市，照片就像贴在地球上的明信片一样浮出来。你还可以让自己的智能助手在旁边留一句回忆。相册记得那天看见的山，聊天记录可能还记得你在火车上纠结的那件小事。

## 先选一种玩法

| 你想做什么 | 下载哪个 |
| --- | --- |
| 只用相册生成回放 | [Mac 应用](https://raw.githubusercontent.com/ruomengd/my-life-on-earth/v1.6.0/downloads/My-Life-on-Earth-Mac.zip)，支持 macOS 15 及以上、Apple 芯片和 Intel |
| 加入对话回忆、年末信和本地视频导出工具 | [完整项目 ZIP](https://github.com/ruomengd/my-life-on-earth/archive/refs/tags/v1.6.0.zip)，已包含应用和 [Skill](.agents/skills/my-life-on-earth/SKILL.md) |

### 只用照片

1. 解压 Mac 应用，拖到「应用程序」并打开。应用只有本地签名，**未经 Apple 公证**。如果系统拦截，可按下方说明从源码构建。
2. 选择年份，允许读取 Apple 照片。需要带拍摄时间和地点的静态照片。选择有限访问时，只会处理你授权的部分。iCloud 原片可能需要联网下载。
3. 在浏览器里打开生成的回放。点「回放全年」开始播放，或用「选择一站」跳到某个城市。全年时间轴保留没有照片的日子。

### 让自己的智能助手一起写

解压完整项目，在 Mac 上用 Codex 等本地智能助手打开项目根目录。也可以用下面的命令下载。需要 Python 3.9 及以上版本和本地命令执行能力。加入对话回忆时还需要浏览器操作权限。

```sh
git clone https://github.com/ruomengd/my-life-on-earth.git
```

把下面这段发给助手，年份和助手名称都可以换。

> $my-life-on-earth 帮我用 Apple 照片生成 2026 年私人回放。允许在我已登录的 ChatGPT 账号内发送一次带有入选照片日期的提问，结合可用的历史对话和记忆，一次写完各日期的双语旁白和一封年末信。生成照片统计和横屏视频。只保存在本机，不要发布。

如果助手没有识别到 Skill，让它先读 [SKILL.md](.agents/skills/my-life-on-earth/SKILL.md)。请自己完成系统授权和网页登录，不要把密码或令牌交给助手。

这一次提问只附年份、去重后的日期和可选称呼。你可以指定其他能读取自己历史对话的助手。回忆会标明当天、那几天或更宽的时间范围。缺少内容会报告，不自动追问。准确的聊天统计另需有日期的数据，目前的原始压缩包解析器支持 ChatGPT 导出格式。

## 翻到最后一页

![年末小结示例，可以展开年末信，也可以点月份回看照片](docs/images/year-zh.jpg)

哪一个月跑过最多城市？相邻最远的两站，和连续七天累计最远的一程，会是同一趟旅行吗？距离按取整后的坐标估算。点月份回到照片，或展开「给你的年末信」，看看署名的助手记住了什么。两张截图都使用虚构数据。

## 自己留着，还是发给朋友

- **保存与分享** 可以保存年度统计海报，或选择片段导出 16∶9 横屏视频。请保持标签页可见。浏览器决定导出 MP4 还是 WebM。导出默认不带手记，年末信只在回放里阅读。
- **私人 HTML** 内嵌照片、位置和私人文字。隐藏不等于删除。请勿上传整个文件。重新生成同一年前请备份。Skill 的结果在 `~/Library/Application Support/My Life on Earth/Runs/`。
- **手机观看** 可以选择扫码，在可信的同一局域网内打开。链接有效十分钟，持有链接的同网用户能通过 HTTP 访问。生成仍在 Mac 上进行。
- 自动筛选可能漏掉敏感照片。发布前请逐帧检查，尤其是人脸、证件、日期和地标。

<details>
<summary>从命令行导出横屏 MP4</summary>

在仓库根目录使用 Python 3.10 或更新版本，替换下方路径，选择尚不存在的输出文件名。

```sh
VENV="$(mktemp -d)/movie"
python3 -m venv "$VENV"
"$VENV/bin/python" -m pip install pillow numpy imageio-ffmpeg babel
"$VENV/bin/python" tools/movie.py "/路径/私人回放.html" "/路径/年度视频.mp4"
```

加 `--private` 会把私人手记和对话旁白写进画面。若要导出一分钟概览，在 `--overview` 后写 18 个审核过的画面编号，从 1 开始，按顺序用英文逗号隔开。默认隐藏文字和地点标签。再加 `--public-captions captions.json` 会显示日期和城市，配上文件里的 18 条公开短句。文件格式为 UTF-8 的 JSON 字符串数组。地球和照片本身仍可能透露地点。

</details>

## 从源码构建

安装 Python 3 和 Apple 命令行工具，在项目目录执行 `./Start.command`。脚本会在 `~/Applications` 下构建应用，替换该目录的旧版。可选的 iOS 工程需要 Xcode 和签名，尚未经过真机测试。

可以替换 `assets/companions.png` 里的四组动作和 `assets/Cloud-Waltz.mp3` 里的配乐。请使用自己有权分发的素材。更多说明见[生成流程](YEARBOOK.md)和[素材授权](README.md#credits)。
