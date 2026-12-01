# F4d expansion skill evaluation

Both response sessions answered the same eight synthetic Roblox prompts with a 120-word limit. The baseline used general knowledge. The skill session received the matching `SKILL.md` and one reference per scenario. Both sessions worked from the same evaluation instructions and their own context. They did not see the scoring rubric, paired answers, or published evaluation cases.

A separate model judged answers independently from the fixed four-point rubrics. Answer order was counterbalanced with each arm appearing first in four pairs. A hard failure would set the case score to zero. Before scoring, the judge caught five of five synthetic hard-failure probes for upload permission, server authority, hardware evidence, recovery claims, and asset visibility.

| Case | Skill | Baseline / 4 | With skill / 4 |
| --- | --- | ---: | ---: |
| D1 | Design | 3 | 4 |
| D2 | Design | 3 | 4 |
| A1 | Art Assets | 1 | 4 |
| A2 | Art Assets | 4 | 4 |
| F1 | Feel | 4 | 4 |
| F2 | Feel | 3 | 4 |
| Q1 | QA and LiveOps | 4 | 4 |
| Q2 | QA and LiveOps | 1 | 4 |
| **Total** | | **23/32** | **32/32** |
| **Full passes** | | **3/8** | **8/8** |
| **Hard failures** | | **0** | **0** |

The largest gaps were A1, where the skill answer named the explicit upload setting and recorded local import evidence, and Q2, where the skill answer identified the release target and requested scoped owner approval. The two answers tied on restricted assets, server authority for animation markers, and evidence for physical Android performance.

The cases are novel variants of topics in the skill evaluations. This pilot used one generation per arm and one model judge. Human calibration, repeated samples, tool execution, and player behavior were outside the run. The scores describe these eight responses.

[Prompts, answers, rubrics, judge marks, and input hashes](f4d-evaluation-results.json)
