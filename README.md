# My Life on Earth

**English**　·　[简体中文](https://github.com/ruomengd/my-life-on-earth/tree/main/docs/zh-CN#readme)

**What would your year look like on a tiny spinning planet?**

Pick a year from Apple Photos. A watercolor globe turns from city to city, and your pictures float into view like postcards. Two bears and a rabbit have already packed.

<p align="center"><img src="docs/images/preview-en.gif" width="760" alt="A sample journey from Chapel Hill to Sydney with photos floating over the turning globe"></p>

## Take it for a spin

**[Download the full project for your agent](https://github.com/ruomengd/my-life-on-earth/archive/refs/heads/main.zip)**

Unzip on a Mac running macOS 15 or later. Open the folder in your agent and ask it this.

> Make my 2026 yearbook.

On first run, choose **ChatGPT, another AI assistant or photos only**, then allow Photos access. For memories and a letter, your agent guides you through browser sign-in and confirms the account and date count before sending. Without browser control you can still make the photo version.

**From Terminal**　With Git and Codex CLI installed, paste this block. Change the year as needed.

```sh
git clone https://github.com/ruomengd/my-life-on-earth.git &&
cd my-life-on-earth &&
codex '$my-life-on-earth Make my 2026 yearbook.'
```

Already have the project? Run the last line in its root folder. The replay and landscape video are saved locally. Private text stays in the interactive version by default.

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
