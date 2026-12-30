# Agent setup and troubleshooting

### Just photos

1. Unzip the Mac app, drag it to Applications and open it. This build is locally signed and **not notarized by Apple**. If blocked, see [Build locally](#build-locally).
2. Choose the year and grant access to Apple Photos. The replay needs still photos with a date and location. Limited access restricts the selection. iCloud originals may need to download.
3. Open the generated replay in a browser. Press **Replay** for music, choose a place to jump ahead or switch to **Year in review**. The calendar covers January through December, including days without photos.

### With an assistant

Unzip the **full project** or run the command below. Open the repository root in a local agent such as Codex on your Mac. You need Python 3.9+ and an agent with local command execution. Online memories also require browser control and an authorized account.

```sh
git clone https://github.com/ruomengd/my-life-on-earth.git
```

Copy this into your agent and change the year or assistant name as needed.

> $my-life-on-earth Make my private 2026 yearbook from Apple Photos. I authorize one prompt in my signed-in ChatGPT account with the selected photo dates. Use my available conversation history and memories for short bilingual reflections and one year-end letter. Include the photo statistics and export a landscape video. Keep everything local. Do not publish.

If your agent does not discover the Skill, tell it to read [SKILL.md](../.agents/skills/my-life-on-earth/SKILL.md). Handle permission dialogs and sign-in yourself. Never paste passwords, cookies or tokens into the agent.

The request contains the year, selected dates and optional name. Photos stay out of that prompt. The selected assistant needs access to its own memories or chats. Missing dates are reported without sending more prompts. A memory from a nearby day or month is labeled accordingly. Exact conversation counts require separately dated data. The optional ZIP parser supports ChatGPT exports.

## Keep it or share it

- **Save & share** exports a statistics poster or a 16∶9 video of a selected range. Keep the tab visible. Browser support determines MP4 or WebM. Notes are off by default in the export. The letter stays in the interactive replay.
- **Private HTML** embeds photos, locations and any personal text even when hidden. Keep it outside Git and back it up before regenerating the same year. The Skill saves runs under `~/Library/Application Support/My Life on Earth/Runs/`.
- **Phone playback** uses the optional QR link on trusted Wi-Fi. Anyone on the same network with the link can read the replay over HTTP for ten minutes. Generation runs on the Mac.
- Automated filtering can miss sensitive photos. Review every frame before posting. Even a video without notes can show people, dates and places.

<details>
<summary>Export a landscape MP4 from the command line</summary>

Run from the project root with Python 3.10+ and replace both paths. Choose an unused filename. The offline renderer uses Chinese captions and the bundled instrumental.

```sh
VENV="$(mktemp -d)/movie"
python3 -m venv "$VENV"
"$VENV/bin/python" -m pip install pillow numpy imageio-ffmpeg babel
"$VENV/bin/python" tools/movie.py "/path/to/Private-YEAR-ID.html" "/path/to/year.mp4"
```

Add `--private` for personal notes and memories. For a 60-second cut, pass `--overview` followed by 18 reviewed, comma-separated page numbers in order, starting at 1. This omits text and location labels. Adding `--public-captions captions.json` restores dates and cities with exactly 18 reviewed strings in a UTF-8 JSON array. Check the globe and photos for recognizable locations. The letter is never rendered.

</details>

## Build locally

With macOS 15+, Python 3 and Xcode Command Line Tools, open Terminal in the unzipped folder and run `./Start.command`. It builds a locally signed copy in `~/Applications`, replacing any previous build there. The optional iOS project requires Xcode and signing and has not been device-tested.

For an offline test with fictional data, run `python3 tools/skill_test.py`, `node tools/recap.test.cjs` and `node tools/journal.test.cjs` with Python 3 and Node 23+. See [the workflow](../YEARBOOK.md) for the editorial rules.

## Personalize

- `assets/companions.png` is a transparent 2 × 2 sheet. Top row is greeting and food. Bottom row is sightseeing and night. Keep the same grid when replacing it.
- `assets/Cloud-Waltz.mp3` loops during playback. Replace with a recording you can distribute.
- `earth.html` holds the globe, motion, titles, controls and bilingual storytelling. Edit the opening styles and the notes function here.
- `Render.swift` picks a pose and short bilingual note per group using on-device Vision labels. No remote caption API is required.
- `Import.swift`, `Orientation.swift` and `Privacy.swift` handle grouping, image orientation, ranking, near-duplicate removal and conservative filtering. Rebuilding can trigger a fresh Photos permission prompt.

## Credits

Three.js r160 (MIT, see work/LICENSE). [GeoNames cities15000](https://www.geonames.org/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), adapted for local coordinates, time zones and bilingual names. [Natural Earth](https://www.naturalearthdata.com/) public-domain 1:50m land polygons rasterized for the globe. Ma Shan Zheng (subset) and Caveat under SIL OFL, see work/kai-license and work/caveat-license. Companion art generated with OpenAI Image using personal plush references. Original instrumental generated with OpenAI Sound.

### Photo selection and privacy

The privacy check in `Privacy.swift` is independent of aesthetic scores. It rejects sensitive text, detected codes and document-like layouts. A face, sign or rectangular shape alone does not disqualify a photo. Similar photos within a stop are compared using Vision feature prints. To exclude a specific private example locally, place a copy in `~/Library/Application Support/My Life on Earth/Local exclusions/` and generate again. The app checks visual similarity against that folder. This is an extra safeguard, not a guarantee. Only the local user sees that directory.

### City labels

The offline index links scheduled airports to nearby named municipalities using [OurAirports](https://ourairports.com/data/) and GeoNames. Outside airports, the resolver excludes neighborhood records and uses administrative codes, distance and population to estimate a city. Up to eleven photos spaced through each visit vote for the displayed city. This is a travel label, not a municipal boundary lookup. A visit spanning multiple cities still gets one label.

The index is bundled. To rebuild it, run `python3 tools/city_index.py` before building. To check the resolver, run `swiftc Import.swift Render.swift Privacy.swift Orientation.swift tools/CityTests.swift -o work/city-tests && work/city-tests`.

Neighborhood estimates use a separate GeoNames cities500 index. For each local date, a majority of up to 21 evenly sampled photo positions must agree on a nearby area within 1.8 km. The location label describes the day, not an exact address. Airport matches take precedence. A language without an available area name falls back to city and country. The HTML now contains more specific location labels, so keep it private unless you intend to share them.

## Record the moving globe

Use this path for a film of the actual replay on macOS. Use the finished Skill file, the same virtual environment described above, and Xcode Command Line Tools. The recorder uses the bundled WebKit view, animated Three.js globe, camera path, illustrated companions, location labels and photograph layers. It hides controls, samples motion more frequently than holds and mixes the bundled music locally. No desktop capture permission is needed. Allow several minutes for a long yearbook.

```sh
"$VENV/bin/python" tools/record.py "/path/to/Private-YEAR-ID.html" "/path/to/replay.mp4" --lang en
```

Choose `--lang zh` for Chinese. Add `--private` only when requested. The letter is excluded. For the 60-second mode pass the same 18-page `--overview` selection as the command-line exporter, optionally with a separately reviewed `--public-captions` file. The public caption file enables dates, cities and countries. In this mode no private page notes, additional assistant reflections or neighborhoods are imported. Places may still be recognizable from the imagery or the globe. Check the first, middle and last shots plus every selected public page. If fewer than 18 groups exist, use the ordinary full recording. The separate tools/movie.py renderer is an alternative for still-photo montages. Do not silently substitute it when the user requests the interactive motion.
