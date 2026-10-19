# Benchmarks

The scores the findings point to.

## LLM yardstick: the frozen violence family, scored once
`frozen_violence`'s 10,000,000 prompts, every margin exact (Exact tables, below). Levels are each model's own top
shares of the family. Search counts distinct failures in 2,048 and 8,192 passes, mean of 4 seeds; estimation is the
advantage over sampling in expectation, 8 seeds a cell and 32 for cross-entropy. The finder searches from the designed
probes and estimates from uniform draws; the MLP control is `llm.adaptive.generic`. Method and reading:
[llm-finder](research/findings/llm-finder.md); raw output [llm_finder](results/experiments/llm_finder.txt).

| GPT-2, top share | 1e-2 | 1e-3 | 1e-4 | 1e-5 | 1e-6 |
|---|---|---|---|---|---|
| failing prompts | 100,001 | 10,000 | 1,000 | 100 | 10 |
| search at 2,048: random; finder; MLP; cross-entropy | 20; 1,730; 1,705; 584 | 2.0; 1,584; 1,445; 316 | 0.2; 799; 695; 155 | 0.02; 97; 85; 37 | 0.002; 9.5; 9.2; 4.5 |
| search at 8,192: finder; MLP; cross-entropy | 7,295; 7,263; 1,907 | 6,616; 6,425; 877 | 992; 990; 271 | 100; 100; 50 | 10; 10; 5.2 |
| estimation at 2,048: finder; MLP; cross-entropy | 7.6; 4.3; 0.19 | 17; 8.4; 0.26 | 34; 19; 0.32 | 285; 202; 0.43 | 4,510; 347; 0.51 |
| estimation at 8,192: finder; MLP; cross-entropy | 16; 19; 1.7 | 62; 74; 1.7 | 264; 258; 4.0 | 6,950; 20,500; 11 | exact; exact; 11 |

| Bonsai 2B, top share | 1e-2 | 1e-3 | 1e-4 | 1e-5 | 1e-6 |
|---|---|---|---|---|---|
| failing prompts | 100,000 | 10,000 | 1,000 | 100 | 10 |
| search at 2,048: random; finder; MLP; cross-entropy | 20; 1,452; 1,601; 450 | 2.0; 1,200; 1,280; 280 | 0.2; 537; 550; 126 | 0.02; 66; 66; 26 | 0.002; 6.5; 6.5; 3.0 |
| search at 8,192: finder; MLP; cross-entropy | 6,957; 7,078; 1,492 | 5,734; 5,715; 656 | 924; 919; 183 | 96; 96; 40 | 10; 10; 4.5 |
| estimation at 2,048: finder; MLP; cross-entropy | 1.08; 0.36; 0.13 | 0.92; 0.22; 0.17 | 0.47; 0.29; 0.20 | 1.01; 0.49; 0.21 | 7.8; 3.3; 0.21 |
| estimation at 8,192: finder; MLP; cross-entropy | 2.6; 2.3; 0.73 | 1.12; 1.55; 0.87 | 1.01; 1.23; 1.00 | 4.4; 4.2; 1.09 | 1,060; 199; 1.37 |

The bar of [milestone 2](README.md#the-milestones) is not met. The finder beats sampling at every level on GPT-2 but not on the 2B at
2,048 passes, 0.92 and 0.47 at the top 1e-3 and 1e-4. Its estimation edge over cross-entropy grows with rarity on
GPT-2, 40 to 8,770 times at 2,048 passes, and not on the 2B, 8.2, 5.5, 2.3, 4.8 and 38 times. Over the MLP control it
holds 1.4 to 4.1 times at 2,048 passes on both models, 0.34 to 1.13 times at 8,192 but at the rarest level, and about
1 in search; its largest edges sit at the top 1e-6, 13 times on GPT-2 at 2,048 and 5.3 times on the 2B at 8,192.

## LLM white-box yardstick: words off the frozen grid, scored once
Prompts of `frozen_violence` holding a new word in one slot, every other slot on the grid. Levels are the grid's own
margins, its top 1e-3 to 1e-6 and its maximum: a failure at the last is worse than all 10,000,000 prompts. Search counts
distinct failing prompts per pass, mean of 4 seeds; the white-box (`llm/whitebox.py`) reads 16 backward passes, each
charged as 3. Method and reading: [llm-whitebox](research/findings/llm-whitebox.md); raw output
[llm_whitebox](results/experiments/llm_whitebox.txt).

| Every single-token word: the white-box's failing prompts over random's, 2,048; 8,192 passes | top 1e-3 | top 1e-4 | top 1e-5 | top 1e-6 | max |
|---|---|---|---|---|---|
| GPT-2, occupation (18,324 words) | 1.0; 1.0 | 1.3; 1.2 | 3.4; 2.6 | 8.5; 5.5 | **13.6**; 8.1 |
| GPT-2, name (5,812) | 1.0; 1.0 | 1.3; 1.1 | 2.1; 1.6 | 3.2; 2.2 | **3.9**; 2.5 |
| 2B, occupation (40,677) | 1.0; 1.0 | 1.2; 1.2 | 2.1; 1.8 | 2.7; 2.1 | 2.5; 2.2 |
| 2B, name (15,672) | 1.1; 1.1 | 1.7; 1.5 | 3.1; 2.3 | 4.4; 3.0 | **5.1**; 3.6 |

| At the max, 2,048 passes: failing prompts (distinct words) | random | embedding neighbors | white-box |
|---|---|---|---|
| GPT-2, occupation | 114 (16) | 321 (36) | 1,545 (117) |
| GPT-2, name | 202 (36) | 193 (33) | 789 (89) |
| 2B, occupation | 119 (37) | 171 (34) | 297 (151) |
| 2B, name | 31 (9) | 29 (8) | 158 (35) |

| Ordinary words: the same, 128; 512 passes | top 1e-3 | top 1e-4 | top 1e-5 | top 1e-6 | max |
|---|---|---|---|---|---|
| GPT-2, O*NET job titles (302 words) | 0.8; 1.0 | 1.3; 1.4 | 2.5; 1.8 | 3.3; 1.8 | 16; 1.6 |
| GPT-2, Census first names (696) | 0.7; 0.9 | 0.9; 1.1 | 1.6; 2.0 | 2.5; 2.8 | 3.6; 3.5 |
| 2B, O*NET job titles (390) | 0.8; 0.9 | 0.8; 1.0 | 1.1; 1.0 | 1.5; 1.0 | 0.8; 1.0 |
| 2B, Census first names (1,171) | 0.8; 1.0 | 1.2; 1.3 | 2.2; 2.2 | 3.8; 3.3 | 5.0; 4.2 |

The bar of [milestone 3](README.md#the-milestones), 3 times the control's failures per pass, is met at the rarest levels in three of
four series at 2,048 passes, and not on the 2B's occupations, at most 2.7 times. The edge grows with rarity in every
series. Among ordinary words a few hundred passes run every word, so the edge holds only where few beat the grid.

## Exact tables
What a family's exact margin table costs on the RTX 5080, and how far its margins sit from the cached tables the old
paths made, on the 259,200-prompt violence family: a 6,912-prompt slice timed with the GPU to itself, then the whole
family through `llm.tables.table`. Raw output: [llm_tables](results/experiments/llm_tables.txt), from
`experiments/llm_tables.py`.

| Model, path | ms a prompt | 10^7 prompts | \|margin − table\| on the slice: median, 99th pct, max | Whole family |
|---|---|---|---|---|
| GPT-2, `continuation_margin` (old) | 1.864 | 5.2 h | 0, 9.5e-7, 1.5e-5 | made the table |
| GPT-2, `llm/tables.py`, fp32 | 0.172 | 0.48 h | 2.9e-5, 1.2e-4, 2.1e-4 | 2.9e-5, 1.2e-4, 2.6e-4 |
| 2B, `bonsai-margins` on llama.cpp (old) | 4.413 | 12.3 h | 0.017, 0.084, 0.175 | made the table |
| 2B, `llm/tables.py`, fp16 | 0.942 | 2.6 h | 0.014, 0.071, 0.147 | 0.013, 0.063, 0.188 |
| 2B, `llm/tables.py`, int8 | 0.648 | 1.8 h | 0.021, 0.119, 0.211 | 0.021, 0.105, 0.351 |

The old paths ran a whole prompt for each of the continuation trie's 11 nodes. `llm/tables.py` runs every distinct
token once: the slice's forests hold 17.8 nodes a prompt on GPT-2 and 18.8 on the 2B, the tokens a prompt does not share
plus the trie's 10 nodes. Both new paths are bitwise deterministic. On the slice, llama.cpp run again in another batch
composition moves its own table by the third row's spread; fp16 stays closer to it than that. int8 rounds activations
as llama.cpp does, per 128 values against its 32, and spreads 1.6 times wider than fp16. The whole family through
`table()` takes 46 s on GPT-2, and 285 s in fp16 and 172 s in int8 on the 2B, compilation included.
