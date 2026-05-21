# TTA Deck Builder

Brand-locked deck generation for The Thoughtful Agency. Plan a deck in conversation with Claude, get a `.pptx` ready to upload to Google Slides — every slide compliant with `design.md`.

---

## What you get

- **`/deck` slash command** in Claude Code
- **Natural-language triggers** ("build me a pitch deck for Acme", "draft a case study", "I need a monthly report deck")
- **20 brand-locked slide templates** — cover, callout, content split, image panels, full-page data, timeline, block list, our team, stats, table, closing, and more
- **Mandatory headline pair** structure on every content slide
- **35% template variety cap** — the planner won't let any single layout dominate a deck
- **Two modes:** Mode A produces a placeholder template you fill in; Mode B has Claude draft the copy

---

## One-time setup (per teammate, ~3 minutes)

### Prerequisites

You need two things on your machine:

1. **Claude Code** — install from [claude.com/code](https://claude.com/code) (or `brew install claude` on Mac)
2. **Python 3** — already installed on most Macs. If you're not sure, open Terminal and type `python3 --version`. If you get an error, install it from [python.org](https://www.python.org/downloads/) or run `brew install python3`.

(You do **not** need to install python-pptx or any other Python library yourself — the plugin does that the first time you generate a deck.)

### Install the plugin

Open Claude Code, then in the chat box paste:

```
/plugin marketplace add <YOUR-GITHUB-ORG>/tta-deck-builder
/plugin install tta-deck-builder@tta-internal
```

That's it. Replace `<YOUR-GITHUB-ORG>` with the actual GitHub org (e.g. `the-thoughtful-agency`).

> **Private repo?** You'll be prompted to authenticate with GitHub once — accept and you're done. After that the plugin updates automatically whenever a new version is pushed.

### Verify it worked

In Claude Code, type `/deck` and hit enter. Claude should respond by asking you a few questions about the deck you want to build. If it does, you're ready.

---

## How to use it

### Quick start

Just describe what you want in plain English:

> *"Build me a 10-slide pitch deck for Acme Corp. It's a new business pitch focused on their Q4 brand campaign. Decision-maker is their CMO."*

Claude will:

1. Ask a few clarifying questions (length, source material, deadline)
2. Propose a slide-by-slide sequence with template choices
3. Wait for your approval (or edits)
4. Generate a `.pptx` on your Desktop
5. Tell you how to upload it to Google Slides

### Two modes

- **Mode A — Template** — Say *"give me the template, I'll fill it in"* and you'll get a brand-styled `.pptx` with every copy field as a placeholder like `[HEADLINE]`, `[BODY — max 35 words]`. Open in Slides, over-type the placeholders, done.

- **Mode B — Populated** — Say *"draft the deck for me based on this brief"* and Claude will author the copy itself, following all brand rules. Any field where source material was missing shows as `[MISSING: short description]` so you can spot the gaps.

### Uploading to Google Slides

The plugin produces a `.pptx` only — it does not auto-upload (this is deliberate; you stay in control of where decks land in Drive). To convert:

1. Open Google Drive in your browser
2. Drag the `.pptx` from your Desktop into Drive
3. Right-click the file → **Open with → Google Slides**
4. In Slides: **File → Save as Google Slides**

You can now edit, share, and present it normally. Fonts (Poppins, Kaisei Decol) are native to Google Slides — no substitution.

---

## Brand reference

The plugin includes the canonical TTA brand source of truth at `design.md`. Claude reads it automatically on every deck. If you ever want to check a brand rule outside a deck context, ask Claude *"what does design.md say about [thing]?"* and it will quote the relevant section.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Claude says the `/deck` command doesn't exist | Run `/plugin list` to confirm `tta-deck-builder` is installed and enabled. If not, run the install commands again. |
| Generation fails with "Python 3 is required" | Install Python 3 from [python.org](https://www.python.org/downloads/) or `brew install python3`. |
| Generation fails with "pip install failed" | Open Terminal and run: `python3 -m pip install --user python-pptx lxml anthropic`. Then try again. |
| `.pptx` opens with the wrong fonts | Poppins and Kaisei Decol aren't on your local machine. The fonts will render correctly once you upload to Google Slides. No action needed. |
| Need a brand rule I think the plugin is missing | Open an issue on the repo, or message the TTA design lead. `design.md` is the source of truth — if it's not there, it's not a rule. |

---

## What's in the box

```
tta-deck-builder/
├── .claude-plugin/
│   ├── plugin.json              ← plugin manifest
│   └── marketplace.json         ← self-installable marketplace entry
├── skills/
│   └── deck/SKILL.md            ← the deck planning + generation skill
├── commands/
│   └── deck.md                  ← /deck slash command entry point
├── deck-tool/
│   ├── generate_deck.py         ← PPTX generator (do not edit unless you mean to)
│   ├── deck-style-guide.md      ← implementation spec (cm dimensions, per-slide rules)
│   ├── requirements.txt         ← Python dependencies
│   └── assets/                  ← logos
├── bin/
│   └── tta-generate-deck        ← wrapper script the skill invokes
├── design.md                    ← TTA brand source of truth (canonical)
└── README.md                    ← this file
```

---

## Updating

When a new version of the plugin is published, Claude Code picks it up automatically. To force a refresh:

```
/plugin marketplace update tta-internal
```

---

## Maintainers

This plugin is maintained by The Thoughtful Agency. Brand changes flow from `design.md` outward — to propose a brand or template change, open an issue on the repo or message the design lead directly.
