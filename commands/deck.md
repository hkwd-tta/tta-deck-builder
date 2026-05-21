The `/deck` workflow runs through the `deck` skill.

When the user invokes `/deck` (with or without arguments), trigger the `deck` skill via the Skill tool and pass any `$ARGUMENTS` as initial context. The skill will plan the slide sequence with the user before generating anything.

Do NOT shell out to `deck-tool/generate_deck.py` directly from this command — the skill owns that.
