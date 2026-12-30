# Annual replay workflow · 年度回放规范

Use this as the runbook for a browser-capable assistant. The Mac app can run independently. Account access is optional. Never add login credentials, user data or local paths to the repository.

## 1 · Start with photos

- Use January 1 through December 31 of the selected year. Keep the entire date scale even with gaps. Let photo timestamps and GPS determine the route. Use city and country, with a neighborhood only when supported. Never infer a visit from a plan.
- Filter IDs, documents, codes, screenshots and private records before aesthetic ranking. Respect local exclusions. Keep meaningful faces, food, scenery, unusual sights and small personal objects. Normalize orientation, deduplicate within a visit and vary the number of pages with the material. Review sensitive selections locally before sharing.
- Retain the three companions, with poses driven by the scene. Check both languages and portrait as well as landscape photos.

## 2 · Write one note per photo group

Prefer the user's own words over assistant suggestions. Match date and context first. If an exact day is absent, look up to seven days either side and mark the line as a nearby thought. A monthly theme may be labeled as such. Avoid implying that the conversation happened at that location. Use a different detail on each page when available. Fall back to an observation about the photo. Never invent dialogue, emotions, accomplishments or visits. Write briefly, warmly and with gentle humor. Avoid grand lessons, generic inspiration and captions under every photo. Keep translations natural.

## 3 · Combined memories and letter

For the full Skill run, use the single request in SKILL.md after dates are locked. Keep recollections separate from scene notes and from verified message statistics. Preserve specific details and distinguish inferred feelings from quotations. Do not send a second letter request.

### Letter only

Only run this step for an authorized account and year. If the user has opted into an annual letter, use the same procedure each year without repeating editorial questions.

1. Check for a saved approved letter for the selected year. Reuse it unless a refresh is requested. An existing approved letter takes priority over drafts. Keep drafts outside the replay.
2. Use the preferred display name literally, preserving Latin spelling. Never reverse-transliterate a name. If absent, use no name. Read a locally provided prompt template if available. Replace {year} and {name} only. Without one, use the following general prompt in the user's language.

   > Please write me one personal letter for {year}. Use {name} exactly as written. Draw on what you remember from throughout that year, including ordinary moments and conflicting feelings. Distinguish what I told you from your impressions. Offer specific observations and honest encouragement without flattery, formulaic sections or invented details. Leave out private identifiers. Write in my preferred language.

3. In a new ChatGPT conversation on the user's authorized browser profile, send only the prompt. Do not paste photos, a chat export, a replay or another person's correspondence. Wait for completion. Capture only the full final response, excluding the prompt, progress notices, navigation and suggestions. Verify the opening, ending, year and spelling. If sign-in is unavailable, support importing a local TXT. Never claim full history access.
4. Save plain UTF-8 outside the repository. Attach to a separate private copy using `python3 tools/attach_letter.py REPLAY.html LETTER.txt NEW-PRIVATE.html` or use Import letter in the local yearbook for a tab-only preview. Keep the original QR playback file free of the letter. The yearbook has one final letter, no version chooser.

## 4 · End and share

Count distinct cities, regions and dates. In Skill output distinguish the longest consecutive hop from the largest sum across seven consecutive calendar dates. Use the last photo date at departure and first at arrival. Do not infer flights. Show the busiest month, return visits and food scenes. Label distances as estimates. Keep the letter out of the poster and travel video, including when export of notes is enabled. Opening the export panel defaults to notes off. Verify both languages, note visibility, separate letter export and a clean package using synthetic input only.

## 中文执行要点

以相册为时间线，按全年生成。先排除证件和敏感图，再处理质量、重复、方向与题材。保留人物、美食、风景、奇观和有意义的小物。每组照片配一张轻松温暖的便签。同日优先，前后七天作为旁白，月度内容明确标记。没有证据时写照片本身。计划和实际经历分开。

获准使用账号的助手可按以上步骤运行一次年末信流程。已有定稿就复用，需要重写时才重新提问。使用指定拼写，不猜姓名汉字。将原始提示词和称呼保存在用户本机。只在私人副本里附一封定稿。普通回放、私人信件视频和统计图分别导出。生成后检查两种语言、姓名、隐私开关和分享内容。无需每年重问已经确定的文风偏好。

### Browser assistant handoff

Keep `name.txt` (preferred spelling), `prompt.txt` (template with `{year}` and `{name}`) and one approved `YYYY.txt` in `~/Library/Application Support/My Life on Earth/Private/` on the Mac. With authorization, run `python3 tools/annual.py YYYY --prompt` locally to prepare a fresh request. Submit it in the selected ChatGPT account through the browser, save the completed answer as the year file and verify spelling. Then run `python3 tools/annual.py YYYY --replay ORIGINAL.html --output PRIVATE.html`. If a year file already exists, skip the prompt unless a new draft was requested. Never replace the unmodified original with the private copy. These helpers do not automate sign-in or access ChatGPT independently.
