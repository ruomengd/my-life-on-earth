# My Life on Earth

**English**　·　[简体中文](https://github.com/ruomengd/my-life-on-earth/tree/main/docs/zh-CN#readme)

**What would your year look like on a tiny spinning planet?**

Pick a year from Apple Photos. A watercolor globe turns from city to city, and your pictures float into view like postcards. Two bears and a rabbit have already packed.

<p align="center"><img src="docs/images/preview-en.gif" width="760" alt="A sample journey from Chapel Hill to Sydney with photos floating over the turning globe"></p>

## Take it for a spin

**[Download the full project for your agent](https://github.com/ruomengd/my-life-on-earth/archive/refs/heads/main.zip)**

Unzip the project on a Mac running macOS 15 or later. Open the folder in your agent and send the prompt below. Allow Photos access when asked. Sign in to your chat account only if you want memories and a letter.

> Make my 2026 yearbook from Apple Photos. Send the selected dates once to my signed-in ChatGPT account for memories and a year-end letter based on past chats. Write a note for each photo group. Save an interactive replay with annual stats and a landscape video with private notes locally. Do not publish anything.

Change the year or choose another assistant that can consult its chat history. For a photo-only replay with annual stats, tell your agent to skip chats and the letter.

**Start from Terminal with Codex CLI**　With Git and Codex CLI installed on your Mac, paste this block in the folder where you want the project. Change 2026 to your year first.

```sh
git clone https://github.com/ruomengd/my-life-on-earth.git &&
cd my-life-on-earth &&
codex '$my-life-on-earth Make my 2026 yearbook from Apple Photos. Send the selected dates once to my signed-in ChatGPT account for memories and a year-end letter based on past chats. Write a note for each photo group. Save an interactive replay with annual stats and a landscape video with private notes locally. Do not publish anything.'
```

Already have the project? Run just the last line from its root. Follow the permission and sign-in prompts. Memories and the letter require browser control and authorized chat access. Without them, the agent can still make the photo replay.

## Two ways to remember a day

Your camera caught the ocean. Your chat history remembers you asking, “Is an exclamation point too much for this email?” Both can turn up on the same page.

- **Photos trace the route.** Your Mac groups photos by date and place. Those groups also supply the city count, estimated distance between stops and share of photos taken on weekends.
- **Chats add a thought for the day.** Your agent sends the year, distinct photo dates and optionally your preferred name in one request. Photos and places stay on your Mac. The assistant looks for same-day conversations first, labels broader recollections and leaves gaps when it has no evidence.
- **Notes change with the pictures.** Your agent writes a sticky note for each group using the scene and any relevant memories. A morning at the beach and an evening over hot pot get different notes, even when they share a daily reflection.

## A letter on the last page

**The same reply includes your year-end letter.** Your assistant draws on the details and changes in mood it remembers. Your agent tucks the letter into the interactive recap. Open the envelope to read it. The letter stays out of videos.

For counts of chats across the year, you can also provide a ChatGPT export for local analysis. Memories and the letter work without an export.

![A sample map and itinerary](docs/images/map-en.jpg)

![The calendar and letter in a sample yearbook](docs/images/year-en.jpg)

Share a short film or a stats card. Keep the interactive file for yourself. It contains the photos, places and personal notes even when hidden. The previews above use a fictional trip.

[Credits and licenses](docs/AGENT-GUIDE.md#credits)
