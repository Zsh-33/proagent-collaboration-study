# Historical experiment summary (May–June 2026)

The table is transcribed from the original practice report; the original per-action logs are unavailable in this archive. The first three persona rows are means across three episodes with a Greedy teammate. The Leader v2 presentation recorded one summary without a recoverable repeat count. High-level skill records, including re-planning and fallback, are used for the metrics rather than every low-level environment step. Wait rate is the proportion of recorded `wait` skills. Redundancy approximates immediate pickup-and-put-down behavior. Entropy measures the high-level skill distribution.

| Persona | Episodes | Wait rate | Redundancy | Action entropy |
| --- | ---: | ---: | ---: | ---: |
| Anxious | 3 | 97.98% | 1.01% | 0.1302 |
| Independent | 3 | 11.21% | 6.85% | 2.6044 |
| Leader | 3 | 15.82% | 3.33% | 2.6175 |
| Leader v2 | not recorded | 0% | 35.71% | 1.8762 |

The fixed-role instruction reduced observed action diversity, but the repeated pickup/put-down behavior increased. In the report, this happened when the pot was full while the agent continued trying to perform its designated task. The experiments are exploratory. They do not establish an improvement in team performance.

During a separate 400-step stress experiment, the historical record logs frustration F=8.15 at step 24 and a frustration prompt trigger. The recorded game score was 160 for that single run. Establishing an effect on score would require matched repetitions with the dynamic module off. The repaired code was later tested with a local mock chat-completions server; the historical metrics have not been reproduced through a new live API run.
