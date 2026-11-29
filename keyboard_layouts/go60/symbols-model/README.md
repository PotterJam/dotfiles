# symbols-model

The effort model, corpus pipeline and search scripts behind the Symbols-layer redesign of James's MoErgo Go60 (ZMK) layout.
The write-up with every table and recommendation is the Amp artifact "Go60 Symbols layer: research, measured model, three rounds
of recommendations"; this directory is the code that produced its numbers (Round 4 and its updates, plus what they depend on).

**Model in one paragraph.** A layout is scored by sliding over character trigrams from 2026 open-source Elixir, C#, TypeScript, JavaScript
and English text (counts in `corpus/agg/`), mapping every typed character to a key (letters on the Gallium base layer, the 27 layer
symbols on the Symbols layer, reached with the right thumb on key 59) and adding up key effort, same-finger, scissor, stretch, roll, skip-bigram
and trigram terms, layer-entry cost and a hold-cramp term for right-hand keys while the thumb is down. The score is effort per 1,000
keystrokes on James's mix (Elixir 30%, C# 25%, TS 15%, JS 10%, English 20%); **lower is better**. Every weight and its source (or
"ASSUME") is in `model/effort.py`, `DEFAULT_W`. Weights that are assumptions, not measurements: the right-thumb dock
(`colcramp`), thumb-to-finger cost, left-thumb efforts (54 = 1.3, 55 = 1.1, 56 = 1.8), the same-finger weight and the "sensible bracket pair" rule.

## Requirements

* Python 3.13.5 (what it was built and tested on; anything from 3.10 should do).
* numpy 2.5.5 (nothing else; the standard library covers the rest). `pip install numpy`.
* No GPU, no network, no git needed for scoring. The searches use `multiprocessing.Pool(2)`; on the 2-core orb a single job took roughly 20 s to 4 min.
* Rebuilding the corpus (optional) also needs `git` and, for the English comment sample, the GitHub CLI `gh` logged in.

## Layout of this directory

```
symbols-model/
  README.md
  james_c24777b.json, james_bab2dba.json   MoErgo exports of James's layout at those commits (base-layer letters, and two older Symbols layers)
  flashed/PotterJam-GO60-Gallium.json      export of the layout actually on the keyboard before Round 4 (reference only; flash.py hard-codes its Symbols layer)
  corpus/
    repos.txt            the 54 repos (language, owner/name)
    clone.sh             shallow clone of one repo since 2026-01-01
    build_corpus.py      tokenise and count typed characters -> per-repo npz
    aggregate.py         merge per-repo npz -> agg/<lang>.<all|nocs>.npz
    fetch_comments.sh, build_chat.py   2026 GitHub issue/PR comments as the "chat" English sample -> agg/chat.*.npz
    manifest.json        repos, HEAD commits, files and characters used (this is the record of what the counts came from)
    agg/*.npz            the aggregated counts (1.6 MB in total; everything scoring needs)
  model/                 (run everything from this directory)
```

### Model scripts (`model/`)

| file | what it does |
|---|---|
| `go60.py` | Go60 geometry (positions 0-59: row, column, hand, finger, coordinates) and the layer-JSON reader. |
| `effort.py` | The weights (`DEFAULT_W`, with sources) and the lookup tables built from them: key effort, same-finger, scissor, stretch, roll, skip, trigram. |
| `score.py` | `Scorer`: loads `corpus/agg`, scores a 60-key layout. Also holds `LAYOUTS` (committed, bab2dba) and `diagram()`. |
| `score2.py` | `Scorer2`: like `Scorer` but lets a layer symbol sit on a base-layer key and counts `_` and `/` windows (base-layer study). |
| `search.py` | Simulated annealing over symbol placement; `moves_vs` counts symbols on a different key. |
| `experiments2.py`, `experiments3.py` | Slot sets, thumb rankings, the bracket-pair rules (`build_pairs`: `tidyH` = strict, `loose`), `make_sc3` (the standard scorer: ranking A, your mix) and `dockW` (dock settings). |
| `flash.py` | The flashed layer as the model's 60-list (`FLASH`), and the Round 4 slot sets. |
| `layouts.py` | All named layouts as text diagrams (`NAMED`), `parse`/`render`, and `get(name)`. **Add new layouts here.** |
| `report.py` | `pos`, `relearn` (moved symbols and % of keystrokes), `seqcosts` (cost by term and by 3-key window), `rec_card` (by language, worst pairs). |
| `analyze.py`, `classify.py`, `worst.py` | Helpers for worst sequences and for labelling how a bigram is typed (roll, same-finger, ...). |
| `score_layout.py` | **Command-line scorer** (below). |
| `elixir_search.py` | Elixir-focused search: anneals on a 75% Elixir / 10% C# / 15% English mix with a penalty if C# goes over 330; `--prefs` forbids `}` on a thumb and `-` on the right. Results are the `elixir` and `elixir_free` named layouts. |
| `experiments7.py` | Round 4 annealing from the flashed layer (`main`: Backspace on 31 / 20, loose and strict pairs; `left`: `( )` kept on left fingers). |
| `exp8.py` | Round 4 update, row 5 and the number row forbidden: variants `M MS N NS X XS` (see its docstring). Batch `main`. |
| `r13_*.py` | Round 4: `r13_base` (flashed score and move counts of named layouts), `r13_seeds`/`r13_xseeds` (seed pools), `r13_ils` (hard-move-budget search), `r13_frontier` (best score per number of moved symbols), `r13_report` (cards). |
| `r14_*.py` | Row-5-out update: `r14_ils`, `r14_frontier`, `r14_base` (base-layer side study), `r14_reopt` (fair re-optimisation with a symbol on base key 12). |
| `r15_*.py` | Nav-pin update (`^` on 19, `$` on 21): `r15_lay` (the hand-built A1/A2/B1/B2), `r15_cards`, `r15_search`, `r15_round2`, `r15_frontier`, `r15_final`. |

Dropped from the original working directory (superseded rounds 1 to 3, report writers, one-off table builders). The named layouts they
produced are kept in `layouts.py`.

## Score a layout

From a fresh checkout (this directory is `keyboard_layouts/go60/symbols-model/`):

```
cd keyboard_layouts/go60/symbols-model/model
python3 -m pip install numpy
python3 score_layout.py final            # the layer James chose
python3 score_layout.py --list           # every named layout
python3 score_layout.py my_layout.txt    # your own diagram (format below)
```

A diagram file has four rows (top, home, bottom, left thumbs), whitespace-separated tokens; `·` is an empty key (or a key without a layer
symbol); `⌫ ␣ ⏎ ⌦ ⇥ ⇤` are Backspace, Space, Enter, Delete, Tab, Shift-Tab. Every one of the 27 symbols must appear once.
Symbols on the number row (keys 2, 3), key 47 or row 5 (48-50) are not in the diagram: pass them as `--extra '{"47": "\\"}'`.
Rows are: top = keys 12-17 then 18-22; home = 24-29 then 30-34; bottom = 36-41 then 42-44; thumbs = 54, 55, 56.

### Example: the final layer (committed in the repo at `5e8e5ef`)

```
·  *  ]  [  ;  `     #  ^  %  $  \
!  }  {  =  "  &     @  ⌫  )  ␣  ⏎
~  ?  |  <  >  +     ·  ⌦  ⇤
      (  :  -
```

**Score: 334.6** (334.613). By language: Elixir 440.5, C# 307.3, TS 427.5, JS 468.9, English 73.7. Dock 0.5 / 1.0 / 1.5: 334.6 / 340.3 / 346.0.
Worst pairs: `">` 0.79, `')` 0.68, `1}` 0.62. Moves: 18 symbols from the flashed layer, 17 from the committed layer c24777b, 14 from bab2dba.
For reference: flashed layer 430.7, committed 381.3, bab2dba 385.1, X15 336.6, MS18 332.3 (Round 4 update).
The two bracket pairs `[ ]` and `{ }` are closer-first, so the strict rule is violated twice and the loose rule (any sensible relationship) is satisfied.

## Run a search

Searches write JSON to `results7/`, `results8/`, `results9/` (created on first use, in the directory you run from). Run from `model/`. Seeds are fixed in
the code, so a rerun with the same seed list is repeatable; the original runs were also seeded from about 1,400 layouts found in
earlier rounds, which are not in this package, so a fresh run will land close to, not exactly on, the published numbers.

```
# 1. Round 4, from the flashed layer (annealing with a per-moved-symbol penalty)
python3 experiments7.py main
python3 experiments7.py left
# 2. hard move budgets: seeds from the named layouts and step 1 results, then cross-seeding between Backspace on 31 and on 20
python3 r13_seeds.py
python3 r13_ils.py 10
python3 r13_xseeds.py
python3 r13_ils.py 14
python3 r13_frontier.py                        # table: best score at each number of moved symbols
python3 r13_report.py F14:loose:31:free:14     # card for the best layout with at most 14 moves (name:variant:backspace:pattern:moves)
# 3. Round 4 update, row 5 and number row forbidden (variants M MS N NS X XS)
python3 exp8.py main
python3 r14_ils.py ils1 10
python3 r14_ils.py ils2 14 'M:9,10,11,12,13,14,15;N:9,10,12;X:12,13,14,15,16,17' ils1
python3 r14_frontier.py                        # table
python3 r14_frontier.py X15:X:15 MS18:MS:18    # cards (name:variant:max moved symbols)
# 4. base-layer side study and its fair re-optimisation
python3 r14_base.py X15,MS18                   # gain of a layer symbol on base keys 12/23/36/47, and `_` homes
python3 r14_reopt.py 'X15:X:#' 'MS18:MS:*'
# 5. nav-pin update (^ on 19, $ on 21, ? off 17)
python3 r15_cards.py                           # scores, term changes and `?` costs of A1/A2/B1/B2 against X15 / MS18
python3 r15_search.py s1 12
python3 r15_round2.py 14
python3 r15_frontier.py
python3 r15_final.py Ad6:A:dist:6 Bd8:B:dist:8
```

Standing constraints in these searches: `:` on key 55; `"` `?` `!` on the left hand (thumbs count as left); Space on 33, Enter on 34, Backspace on 31;
bracket pairs by the rule in `experiments2.py` (`loose`, or `tidyH` for strict); Delete and Shift-Tab left alone; Ctrl, Alt, Gui, Shift and Tab on the
right of the layer may be lost. Moves are symbols on a different key than in the flashed layer. Searches are best-found, not proven optimal; differences under about
1 unit are noise.

Quick smoke test of the search code (a few seconds):

```
python3 -c "from exp8 import *; r = worker8(dict(var='M', lam=2.0, seed=1, steps=500, T0=1.0)); print(round(r['score'], 1), r['mv'], r['feas'])"
```

## Rebuild the corpus (optional; `corpus/agg/` is already included)

Counts come from the HEAD of each repo as of 2026-11-28 (HEADs are in `corpus/manifest.json`). `clone.sh` does not pin a commit, so a rebuild
today will differ slightly; keep `agg/` if you want to reproduce the published scores exactly.

```
cd keyboard_layouts/go60/symbols-model/corpus
mkdir -p /tmp/corpus/repos
while read lang repo; do bash clone.sh "$lang" "$repo"; done < repos.txt      # shallow clones since 2026-01-01 into /tmp/corpus/repos
python3 build_corpus.py repos.txt /tmp/corpus/repos per_repo                  # per-repo n-gram counts (code, comments and string contents; 'nocs' variant without)
python3 aggregate.py per_repo                                                 # -> agg/<elixir|csharp|ts|js|prose>.<all|nocs>.npz
bash fetch_comments.sh /tmp/corpus/chat                                       # needs `gh auth login`; 2026 GitHub comments as a conversational sample
python3 build_chat.py /tmp/corpus/chat                                        # -> agg/chat.*.npz
```

How text is tokenised (`build_corpus.py`): for each repo, every file touched by a non-merge 2026 commit is read at HEAD, generated, vendored, fixture
and minified files are dropped, each file is split into code, comment and string segments, and the typed characters are counted over a 70-symbol
alphabet (unigrams, bigrams, trigrams; letters are case-folded). The `all` variant counts everything; `nocs` removes comments and string contents. The scorer uses `all`. English is half README/markdown prose
(`prose`, code fences and markup stripped) and half issue-comment text (`chat`).
`corpus/agg` sizes: 1.6 MB for the 12 npz files; the raw clones and the per-repo counts are not included.

## Notes

* `score.py` finds `james_c24777b.json` (base-layer letters, committed layer) and `james_bab2dba.json` next to `corpus/`; do not move them.
* All scripts take paths relative to their own file or the current directory; none uses absolute paths.
* `james.json` in the repo is the live layout; these JSON files are historical snapshots used as the baselines in `score.py`.
