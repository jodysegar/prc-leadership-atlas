# PRC Leadership Atlas: maintenance rules

This repo is PUBLIC. The live sites are:
- GitHub Pages: https://jodysegar.github.io/prc-leadership-atlas/ (rebuilt by .github/workflows/pages.yml on every push to main)
- Claude page (private to Jody unless he shares it): https://claude.ai/artifact/W9Qkvyf4ESH3umTanQeMhP, artifact slug ec059cc1-d921-4d5d-bc2f-e29bd0db1c8e

## The review queue never goes in this repo

`pending[]` holds unconfirmed removals, investigations and disappearances awaiting Jody's approval. It lives ONLY in the Claude page's copy of data/atlas.json. In this repo `pending` is always `[]`.

Every data change follows this sequence:
1. Read the Claude page's data/atlas.json (artifact read_file, slug above) and save it to work/claude-page.json.
2. `python3 scripts/queue.py merge work/claude-page.json` gives work/atlas.full.json (repo data plus queue). Make all edits there.
3. `python3 scripts/queue.py split` writes data/atlas.json (queue emptied) and work/atlas.claude.json (queue kept), checks that every source id exists, and recomputes meta.counts.
4. Commit only data/atlas.json; `git pull --rebase origin main`; push to main.
5. Publish work/atlas.claude.json to the Claude page as data/atlas.json (list_files for base_version, then publish_files with mode "patch").

Approving queue items ("review the atlas queue") uses the same sequence: apply the approved proposedEdit and remove the item from pending in work/atlas.full.json.

If the GitHub step fails, still publish to the Claude page, and say so in the run's final message. If index.html changes, publish it to the Claude page too.

## Writing rules
American spelling; no em dashes; academic register; every evaluative claim attributed to a named scholar or outlet; no portrait images or image links.
