# Video Editing Skill for Claude: edit in Premiere Pro and DaVinci Resolve like a senior editor

An open source agent skill for Claude Code, Claude and any agent that reads `SKILL.md`. It gives your AI measured editing numbers per genre (cuts per minute, words per shot, hook timing, loudness), style sheets with fonts, colors and animation timings, and drives your real timeline through the [PremiereCopilot MCP server](https://www.premierecopilot.com/en/mcp?utm_source=github&utm_medium=skill).

[**Install guide**](https://www.premierecopilot.com/en/skill?utm_source=github&utm_medium=skill) · [**Premiere Pro MCP**](https://www.premierecopilot.com/en/mcp?utm_source=github&utm_medium=skill) · [**Download the free panel**](https://www.premierecopilot.com/en/download?utm_source=github&utm_medium=skill)

[![Claude editing a Premiere Pro timeline through the PremiereCopilot MCP](media/demo.gif)](https://www.premierecopilot.com/en/skill?utm_source=github&utm_medium=skill)

## Install

**Let your AI do it.** Paste this into Claude Code, Codex, Cursor or Gemini CLI:

```
Read https://www.premierecopilot.com/skill.md and install the video editing skill for me.
```

**Claude Code plugin** (skill + MCP server in one step):

```
/plugin marketplace add premierecopilot/video-editing-skill
/plugin install video-editing@premierecopilot
```

**Any agent with the skills CLI:**

```bash
npx skills add premierecopilot/video-editing-skill
```

**Claude app (claude.ai or desktop):** download [video-editing.zip](https://github.com/premierecopilot/video-editing-skill/releases/latest/download/video-editing.zip), then upload it in Settings under Skills.

## Connect your editor

The skill edits through the PremiereCopilot panel inside Premiere Pro or DaVinci Resolve.

1. [Install the free panel](https://www.premierecopilot.com/en/download?utm_source=github&utm_medium=skill) and sign in.
2. Add the MCP server `https://mcp.premierecopilot.com/mcp` (OAuth, no API key). The Claude Code plugin does this for you. Other assistants: [setup guide](https://www.premierecopilot.com/en/mcp?utm_source=github&utm_medium=skill).
3. Ask: *"Are you connected to Premiere?"*

Reading the timeline and most editing tools are free. Transcription, captions, AI rough cut and viral clips use credits. Without the panel, the skill still writes edit plans and measures exported videos.

## What you can ask

- "Cut the silences and caption this talking head for TikTok."
- "Turn this podcast into three vertical clips."
- "Edit this like Vox." / "Give it an Iman Gadzhi style."
- "Compare my export to what works in this genre and fix the gaps."

## What's inside

| Genres, with measured profiles | Craft | Styles |
|---|---|---|
| Talking-head Reels and Shorts | Hooks | Iman Gadzhi |
| Long-form educational YouTube | Captions | Arthur Brooks |
| Podcast clips | Motion graphics | Callaway |
| Documentary explainers | Transitions, composition | Minimal white |
| Motion design with voice-over | Color, sound design | Apple-style interfaces |

Everything lives in [`skills/video-editing`](skills/video-editing). The measuring scripts need Python and ffmpeg.

Style names describe an editing look. This project is not affiliated with or endorsed by the people or companies named, nor by Adobe, Blackmagic Design or Anthropic.

## FAQ

**Can Claude edit videos in Premiere Pro?** Yes. With the PremiereCopilot MCP server, Claude reads your timeline and edits it: cuts, captions, zooms, reframing, music, exports. This skill adds the editing judgment. See [Premiere Pro in Claude](https://www.premierecopilot.com/en/mcp/claude?utm_source=github&utm_medium=skill).

**Does it work with DaVinci Resolve?** Yes, with fewer tools. See [DaVinciClaude](https://www.davinciclaude.com/en/mcp?utm_source=github&utm_medium=skill).

**Is my footage uploaded?** Your edits run in your own project on your computer.

MIT licensed. Built by [PremiereCopilot](https://www.premierecopilot.com/en?utm_source=github&utm_medium=skill).
