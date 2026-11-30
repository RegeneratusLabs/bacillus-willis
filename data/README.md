# data/

Nothing here ships. The corpus lives on the Passport drive and is never committed.

| Path | What | Built by |
|---|---|---|
| `inventory/` | corpus manifest, sampled frames, `summary.json` | `scripts/inventory_corpus.py` |
| — | the reference library lives on the drive: `/media/josh/MY_PASSPORT/bacillus-references/` | capture protocol + sorting |
| `labels/` | observation labels, human-checked and auto | labelling UI + auto-label pipeline |

The inventory scans `videos/` only — not `labels/clips/`, which holds 1,312 excerpts of the same
44 videos and would double-count them.

Rebuild the inventory:

```bash
python3 scripts/inventory_corpus.py --corpus /media/josh/MY_PASSPORT/augury-microbe-corpus
```
