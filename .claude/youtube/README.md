# YouTube agent skills on your PC

The 11 `yt-*` skills (from github.com/Jakeschincariol/youtube-agent-skill, MIT) live in
`.claude/skills/` of this repo. Claude Code loads them automatically whenever you open Claude Code
inside this repo folder.

## 1. Get the repo onto your PC (once)

```bash
git clone https://github.com/seetuuweek/uzon.git
cd uzon
git checkout claude/video-analysis-5mtmd8
```

Later updates: `git pull` inside the folder.

## 2. Copy the voice profile to where the skills read it (once, and after every edit)

Windows (PowerShell, inside the `uzon` folder):

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\youtube" | Out-Null
Copy-Item .claude\youtube\voice.md "$HOME\.claude\youtube\voice.md" -Force
```

macOS / Linux:

```bash
mkdir -p ~/.claude/youtube && cp .claude/youtube/voice.md ~/.claude/youtube/voice.md
```

## 3. Optional: make the skills global (work in every folder, not only this repo)

Windows: `Copy-Item -Recurse -Force .claude\skills\yt-* "$HOME\.claude\skills\"`
macOS / Linux: `mkdir -p ~/.claude/skills && cp -r .claude/skills/yt-* ~/.claude/skills/`

## 4. Use

Open Claude Code in the folder and type a command, e.g. `/yt-package`, `/yt-seo`, `/yt-script`,
`/yt-viral`. The Python helpers need Python 3 (no extra packages).

Nothing here uploads to YouTube. The skills write; you upload from YouTube Studio.
