# Go60 Symbols layer: preferences and research

Written 2026-11-29, when the Symbols layer in `james.json` was redesigned. It records what I told the agent about my hands, what the study found, and why the layer looks the way it does, so the next change can start from here.

The full study (corpus, effort model, every candidate layout) is an Amp artifact: <https://ampcode.com/artifacts/go60-symbols-layer-research-measured-model-three-rounds-of-r-5788f548-a063-4f57-b901-c4e9f89b2444>. Only the owner of the Amp thread can open it. The model, search scripts and aggregated corpus counts are in [`symbols-model/`](symbols-model/README.md); score a layout with `cd symbols-model/model && pip install numpy && python3 score_layout.py final`.

## The layer

Reached with the right thumb (`&sl 1` on position 59). `·` is empty or pass-through.

```
·  *  ]  [  ?  `     %  ^  -  $  \
!  }  {  =  "  &     #  ⌫  )  ␣  ⏎
~  @  |  <  >  +     ⌦  ⇥  ⇤  ,  .
      (  :  ;
```

Rows are top, home, bottom, then the left thumb keys (inner, middle, outer). The left hand is drawn outer pinky column first; the right hand inner index column first. `⌫` Backspace, `⌦` Delete, `⇥` Tab, `⇤` Shift-Tab. The number row and the row below the bottom row hold no symbols.

It scores 333.7 (Elixir 443.1, C# 300.8, TS 425.7, JS 469.6, English 74.2). In `symbols-model` it is the named layout `current`.

History:

- `5e8e5ef`: the study's "B-min" layout (334.2) with `[ ]` and `{ }` closing-first and `!` and `?` swapped. 18 of 27 symbols moved from the layout before it (MoErgo editor uuid `f784e0c0-3356-485b-bab0-1bbdcd932f0c`).
- `c3bf7ef`: what I flashed after tweaking it in the editor (export `a2a0c6a8`, named layout `a2a0c6a8`, 336.5).
- Hyphen change: `->` felt harder with `-` on the outer thumb. `-` moved to the right ring top key, `;` to the outer thumb (cheap at line ends in C# and TS, rare in Elixir), `%` to the right inner top key, `\` to the right outer pinky, `?` to the left inner top key and `@` to the left ring bottom key. Six symbols moved; the score went from 336.5 to 333.7 and Elixir stayed level. Swapping `@` and `+` for symmetry was rejected because it costs Elixir about 2 points.

## My preferences

About my hands, tested on the keyboard unless marked as a guess:

- Left thumb keys while the right thumb holds the layer: the middle one is best, the inner one next, the outer one is a stretch.
- The right inner column (the J and P keys) is fine while the layer thumb is held, only slightly worse for being on the same hand.
- The right bottom row is cramped while the layer thumb is held.
- The row below the bottom row (positions 48 to 50) is very hard to hit. Do not put symbols there.
- The outer pinky column is hard to roll from, so nothing that starts a common pair goes there. `;` on the left outer home key was bad.
- The left inner top key felt like a rough place for `?`. It is back there after the hyphen change; whether it feels better than the left ring bottom key is still to be confirmed.
- I was wary of common symbols on the right hand, the same hand as the layer thumb. `)` on the right middle home key is the one I accepted. How it feels with the thumb held is still to be confirmed (guess).

About how I type:

- Mostly Elixir, C# and JavaScript/TypeScript, other languages occasionally, almost no Python, and a lot of English.
- I do not use bracket auto-closing, so I type both halves. Curly braces may be the exception (guess).
- I rarely change the layout because relearning is painful, so every moved key has a cost.

About the layer:

- Space and Enter stay on the right ring and pinky home keys. Layer Space saves leaving the layer between symbols.
- Backspace stays on the right index home key.
- `:` stays on the middle thumb key and `"` on the left index home key.
- `?`, `!` and `"` stay on the left hand, because I use them in prose.
- `^`, `$` and Tab sit on the same keys as on the Navigation layer.
- Bracket pairs must make sense. Side by side in either order is fine, and so is a pair enclosing other symbols in one row (`< | * >`). All pairs should follow a similar pattern. Splitting the halves across unrelated keys for a small score gain is not acceptable. `(` on the inner thumb with `)` on the right home row is the one split I accepted.
- `}` on a thumb key is overkill.
- `-` was first kept on the left hand. After living with it on the outer thumb, I moved it to the right ring top key so `->` alternates hands.

## What the study found

Method: symbol and symbol-pair counts from 54 open-source repositories active in 2026 (26M characters of Elixir, 36M C#, 45M TypeScript, 33M JavaScript, 12M of Markdown prose), weighted 30% Elixir, 25% C#, 15% TS, 10% JS, 20% English. An effort model built from open-source layout analyzers scored each layout: key effort, same-finger pairs, rolls, stretches, the cost of entering the layer, and a penalty for right-hand keys under the held thumb. Scores are effort per 1,000 keystrokes, lower is better. About 150 points of every score is the fixed cost of pressing the layer key.

Scores:

| Layout | Score |
| --- | --- |
| Previous layout on the keyboard | 431 (439 with the hard row costed properly) |
| `bab2dba` in this repo | 385 |
| `c24777b` in this repo | 381 |
| B-min, the basis of the current layer | 334 |
| Best found with no constraints | 326 |

Symbols per 1,000 keystrokes on my mix: `(` and `)` 11.6 each, `"` 8.6, `:` 8.4, `=` 6.9, `{` and `}` 5.8 each, `;` 4.8, `>` 4.0, `-` 3.8, `[` and `]` 2.3, `<` 2.1, backtick 1.2, `|` 1.0, `%` 0.95, `?` 0.92, `@` 0.79, `#` 0.76, `*` 0.74, `!` 0.62, `&` 0.58, `+` 0.41, `\` 0.35, `$` 0.28, `~` 0.27, `^` 0.12. `;` is 10 to 11 in C# and JS and 0.1 in Elixir. `_` (base layer) is 8.4, and 22.7 in Elixir.

Findings that shaped the layer:

- **`%{` and `#{` were same-finger pairs.** MoErgo assigns both outer columns to the pinky. `%{` alone was the costliest sequence in the old layout, so `%` and `#` moved to the right hand, where both pairs alternate hands.
- **Layer Space and Enter earn their keys.** 12 to 15% of symbols in code are followed by Space or Enter and then another symbol. Removing them from the layer scored 407 against 326 for keeping them.
- **The right hand should carry symbols.** Using only the left hand cost about 7%. Limiting the right hand to rare symbols cost about 10 points.
- **`(` on the inner thumb with `)` on the right home row** came out of every search. Keeping both on left-hand fingers cost 10 to 13 points.
- **Tidy brackets are cheap.** Requiring every pair side by side cost about 2% against the unconstrained best.
- **The left index home key is a same-finger hub.** That finger covers six symbol keys and the letters C, V, S, G, W and Z, so the choice of symbol there matters less than it looks. `"` there costs about 3 points, mostly from `">`.
- **`\` sits on the right pinky top key** because that key shares a finger with layer Enter, and `\` never follows Enter. `#` or `@` there cost 1 to 3 points.
- **Rare symbols barely move the score.** `?`, `!`, `*`, `+`, `&`, backtick, `@`, `\`, `^`, `$` and `~` can be placed by feel. Moving `?` anywhere on the left hand changed the score by about 1 point.
- **Relearning has a knee.** From the previous layout, each moved symbol was worth about 5 points up to 10 moves, and almost nothing beyond 16.
- **`<=` hardly occurs** (0.018 per 1,000), so `<` directly below `=` is fine. `=>` is 58 times more common and is a roll.
- **Curly auto-closing and prose do not change the ranking.** English supplies about 4% of the layer's keystrokes.
- **The base layer is best left alone.** No common symbol gains from the key above Esc, and `_` is best where it is.

## How far to trust it

- The ranking of layouts was stable across 37 variations of the weights and language mix. Absolute scores were not, so differences under about 2 points are noise.
- The penalty for right-hand keys under the held thumb, the thumb key efforts and the cost of thumb-to-finger moves are assumptions. No analyzer or study measures them. The layout depends most on how `)` on the right middle home key and `-` on the outer thumb key feel.
- The corpus is popular libraries, not my own code, and it cannot count Backspace, Delete, Tab or editor shortcuts.
- Learnability is not modelled, only the number of moved keys.

To try on the keyboard: `()`, `->` and `<-` at speed; `}` then Enter then a symbol on the right top row; `(:`, which is a thumb-to-thumb move.

## Loose ends

- Only the Symbols layer was redesigned. The other layers in `james.json` come from commit `c24777b`, and its base, Numbers and Navigation layers differ from the layout that was on the keyboard.
- The Numbers layer still has `( )` on the right index and middle home keys and Backspace on the right middle top key, which no longer matches the Symbols layer.
- Options not tested: brackets as base-layer combos, a second symbols layer on the left thumb, per-language layers.
