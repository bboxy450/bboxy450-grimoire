---
name: grimoire
description: Discover, check and share executable Den spells in the bboxy450 Grimoire.
---

Start with `grimoire_orient` in Singularity or read [the catalog](README.md).
Run `python3 sources.py` to list configured repositories. Review a spell and its
companion code at a trusted revision before running its commands. Check each
output before using it in the next step.

To share a spell, run `python3 grimoire.py init my-spell acquire transform verify`.
Replace the prompts with inputs, commands and checks. Include a failing example,
run `make test` and follow [the contribution guide](CONTRIBUTING.md).
