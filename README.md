<p align="center">
  <a href="https://www.premierecopilot.com/en/skill?utm_source=github&utm_medium=skill">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="media/wordmark-dark.png">
      <img src="media/wordmark-light.png" alt="PremiereCopilot" width="520">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://www.premierecopilot.com/en/skill?utm_source=github&utm_medium=skill"><img src="https://img.shields.io/badge/Agent%20Skill-video--editing-000000" alt="Agent Skill"></a>
  <a href="https://github.com/premierecopilot/video-editing-skill/releases/latest"><img src="https://img.shields.io/github/v/release/premierecopilot/video-editing-skill?label=release&color=00c97b" alt="Release"></a>
  <a href="https://www.premierecopilot.com/en/mcp?utm_source=github&utm_medium=skill"><img src="https://img.shields.io/badge/MCP-PremiereCopilot-D97757" alt="MCP server"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-0080ff" alt="License MIT"></a>
  <a href="https://github.com/premierecopilot/video-editing-skill/stargazers"><img src="https://img.shields.io/github/stars/premierecopilot/video-editing-skill?style=flat&color=f5c518" alt="Stars"></a>
  <a href="https://discord.gg/WyBNCbZhBD"><img src="https://img.shields.io/badge/Discord-Join-5865F2?logo=discord&logoColor=white" alt="Discord"></a>
</p>

<h3 align="center">The video editing skill for AI agents: Claude, Codex, Cursor, Gemini and more.</h3>

<p align="center">Measured editing, not guesses. Edits your real Premiere Pro and DaVinci Resolve timeline.</p>

<p align="center">
  <a href="https://www.premierecopilot.com/en/download?utm_source=github&utm_medium=skill">Download the panel</a> ·
  <a href="#install">Install</a> ·
  <a href="https://www.premierecopilot.com/en/mcp?utm_source=github&utm_medium=skill">MCP server</a> ·
  <a href="https://docs.premierecopilot.com/integrations/mcp?utm_source=github&utm_medium=skill">Docs</a> ·
  <a href="https://discord.gg/WyBNCbZhBD">Discord</a> ·
  <a href="https://x.com/premierecopilot">X</a> ·
  <a href="https://www.youtube.com/@PremiereGPT">YouTube</a> ·
  <a href="https://www.instagram.com/premierecopilot">Instagram</a>
</p>

<p align="center">
  <a href="https://www.premierecopilot.com/en/skill?utm_source=github&utm_medium=skill"><img src="media/hero.jpg" alt="PremiereCopilot: an AI agent editing Premiere Pro" width="100%"></a>
</p>

## Video Editing Skill for AI agents: edit in Premiere Pro and DaVinci Resolve like a senior editor

An open source agent skill for Claude, Codex, Cursor, Gemini CLI, GitHub Copilot and any agent that reads `SKILL.md`. One skill, one MCP server, every assistant. It gives your AI measured editing numbers per genre (cuts per minute, words per shot, hook timing, loudness), style sheets with fonts, colors and animation timings, and drives your real timeline through the [PremiereCopilot MCP server](https://www.premierecopilot.com/en/mcp?utm_source=github&utm_medium=skill).

## Install

**Let your AI do it.** Paste this into any assistant that can run commands:

```
Read https://www.premierecopilot.com/skill.md and install the video editing skill for me.
```

Each plugin below installs the skill **and** the PremiereCopilot MCP server in one step.

**Claude Code**

```
/plugin marketplace add premierecopilot/video-editing-skill
/plugin install video-editing@premierecopilot
```

**Codex**

```bash
codex plugin marketplace add premierecopilot/video-editing-skill
codex plugin add video-editing@premierecopilot
```

**Gemini CLI**

```bash
gemini extensions install https://github.com/premierecopilot/video-editing-skill
```

**Cursor:** the repository ships a Cursor plugin manifest (`.cursor-plugin/`). Until it is listed in the Cursor marketplace, add the skill with the skills CLI below and the MCP server from the [setup guide](https://www.premierecopilot.com/en/mcp/cursor?utm_source=github&utm_medium=skill).

**Any other agent** (Cursor, GitHub Copilot, OpenCode, Windsurf...), skill only:

```bash
npx skills add premierecopilot/video-editing-skill
```

**Claude app (claude.ai or desktop):** download [video-editing.zip](https://github.com/premierecopilot/video-editing-skill/releases/latest/download/video-editing.zip), then upload it in Settings under Skills.

## Connect your editor

The skill edits through the PremiereCopilot panel inside Premiere Pro or DaVinci Resolve.

1. [Install the free panel](https://www.premierecopilot.com/en/download?utm_source=github&utm_medium=skill) and sign in.
2. Add the MCP server `https://mcp.premierecopilot.com/mcp` (OAuth, no API key). The Claude Code, Codex and Gemini CLI plugins do this for you. Other assistants: [setup guide](https://www.premierecopilot.com/en/mcp?utm_source=github&utm_medium=skill).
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

Style names describe an editing look. This project is not affiliated with or endorsed by the people or companies named, nor by Adobe, Blackmagic Design, Anthropic, OpenAI, Google or Cursor.

## Evals

Three scenarios, with and without the skill, live in [`evals/`](evals). Two need no editor.

## FAQ

**Can an AI agent edit videos in Premiere Pro?** Yes. With the PremiereCopilot MCP server, Claude, ChatGPT, Codex, Cursor or Gemini reads your timeline and edits it: cuts, captions, zooms, reframing, music, exports. This skill adds the editing judgment. Setup per assistant: [Claude](https://www.premierecopilot.com/en/mcp/claude?utm_source=github&utm_medium=skill), [ChatGPT](https://www.premierecopilot.com/en/mcp/chatgpt?utm_source=github&utm_medium=skill), [Codex](https://www.premierecopilot.com/en/mcp/codex?utm_source=github&utm_medium=skill), [Cursor](https://www.premierecopilot.com/en/mcp/cursor?utm_source=github&utm_medium=skill), [Gemini](https://www.premierecopilot.com/en/mcp/gemini?utm_source=github&utm_medium=skill).

**Does it work with DaVinci Resolve?** Yes, with fewer tools. See [DaVinciClaude](https://www.davinciclaude.com/en/mcp?utm_source=github&utm_medium=skill).

**Is my footage uploaded?** Your edits run in your own project on your computer.

## Links

| | |
|---|---|
| Website | [premierecopilot.com](https://www.premierecopilot.com/en?utm_source=github&utm_medium=skill) |
| MCP server | [premierecopilot/premiere-pro-mcp](https://github.com/premierecopilot/premiere-pro-mcp) |
| Panel installer | [premierecopilot/premierecopilot](https://github.com/premierecopilot/premierecopilot) |
| DaVinci Resolve version | [davinciclaude.com](https://www.davinciclaude.com/en?utm_source=github&utm_medium=skill) |
| Install guide | [premierecopilot.com/skill](https://www.premierecopilot.com/en/skill?utm_source=github&utm_medium=skill) |
| MCP server | [premierecopilot.com/mcp](https://www.premierecopilot.com/en/mcp?utm_source=github&utm_medium=skill) |
| Documentation | [docs.premierecopilot.com](https://docs.premierecopilot.com/integrations/mcp?utm_source=github&utm_medium=skill) |
| YouTube | [@PremiereGPT](https://www.youtube.com/@PremiereGPT) |
| Instagram | [@premierecopilot](https://www.instagram.com/premierecopilot) |
| X | [@premierecopilot](https://x.com/premierecopilot) |
| Discord | [Join the community](https://discord.gg/WyBNCbZhBD) |
| Support | admin@premierecopilot.com |

MIT licensed. Built by [PremiereCopilot](https://www.premierecopilot.com/en?utm_source=github&utm_medium=skill).
