# ProAgent Collaboration Study

**Personal undergraduate practice · May–June 2026**

Study of prompt-driven collaborative agents in the Overcooked-AI environment: LLM integration, persona prompts, action metrics, and dynamic frustration/trust adaptation. This is an experimental reproduction built on [PKU-Alignment/ProAgent](https://github.com/PKU-Alignment/ProAgent), pinned to [`8aa0e65`](https://github.com/PKU-Alignment/ProAgent/tree/8aa0e6563b368d2220e0ac3fff44d0d971b5715b).


## Project presentation | 项目汇报（重点推荐）

**Start here:** [View the 36-slide presentation (PDF)](docs/ProAgent-presentation.pdf) · [Download the editable PowerPoint](docs/ProAgent-presentation.pptx)

The original Chinese-language practice presentation documents three stages of the project:

- **Slides 3–13:** ProAgent architecture, environment reproduction, and baseline game results.
- **Slides 14–25:** Persona prompt changes, action log examples, behavioral metrics, experimental plots, and the Leader v2 trade-off.
- **Slides 26–35:** SAGE-inspired dynamic frustration/trust modeling, the EWMA update, and a 400-step game case.

The PPTX retains the original slides, with embedded fonts and non-presenter metadata removed for public distribution. The PDF redraws slide 11's SmartArt for compatibility. Slides summarizing the ProAgent and SAGE papers report the published papers' findings; the personal practice results appear in the reproduction, persona, and dynamic-state sections. The deck is a historical record; the later code reconstruction is described below.

## Results | 历史结果

| Prompt condition | Episodes | Mean wait rate | Mean redundancy | Mean action entropy |
| --- | ---: | ---: | ---: | ---: |
| Anxious | 3 | 97.98% | 1.01% | 0.1302 |
| Independent | 3 | 11.21% | 6.85% | 2.6044 |
| Leader | 3 | 15.82% | 3.33% | 2.6175 |
| Leader v2 (fixed role) | not recorded | 0% | 35.71% | 1.8762 |

Leader v2's action diversity declined while repeated pickup/put-down actions increased. This identified a trade-off in the fixed-role instruction when a designated task was blocked. A separate 400-step stress test recorded the frustration threshold being triggered. See the [historical result summary](results/README.md) and [CSV](results/personality_metrics.csv) for definitions, sample sizes, and limitations.

## Method and my practice | 方法与工作

1. Adapted the upstream agent to a Bailian OpenAI-compatible model endpoint (historically DeepSeek-V3.2). Investigated output truncation and extraction of high-level skills.
2. Designed Anxious, Independent, Leader and Leader v2 persona prompts, retaining upstream game rules and available skills.
3. Compared the proportion of waiting, immediate pickup/put-down actions and action information entropy from skill logs.
4. Introduced dynamic frustration/trust values updated by an exponential weighted moving average (EWMA), with prompt changes triggered at configured thresholds. Tested the dynamic state branch in the game.

## Reproduction archive

The original implementation was not fully preserved. The patch and `changed_files/` are a later reconstruction based on the historical notes, prompts, reported metrics and the pinned upstream source. Original upstream code remains attributable to its authors. The reconstructed integration, prompt switching, threshold triggers and metrics extraction were subsequently checked using a local mock chat-completions API in the real Overcooked-AI environment. A new live Bailian run is required to check whether historical numerical results reproduce.

### Setup and apply the patch

```bash
git clone https://github.com/PKU-Alignment/ProAgent.git ProAgent-practice
cd ProAgent-practice
git switch --detach 8aa0e6563b368d2220e0ac3fff44d0d971b5715b
# Set this path to the patch from this repository.
git apply --check /absolute/path/to/ProAgent_practice.patch
git apply /absolute/path/to/ProAgent_practice.patch
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-practice.txt
python src/main.py --p0 Greedy --p1 Greedy --horizon 10 --save false
```

For a live LLM run, configure your own `DASHSCOPE_API_KEY`, `DASHSCOPE_BASE_URL`, and available model ID in the shell. Credentials are local only. Follow the upstream documentation for the full set of baselines. For API setup see the [Bailian documentation](https://help.aliyun.com/zh/model-studio/deepseek-api).

```bash
# Export credentials from your local environment before running.
mkdir -p logs
python -u src/main.py --layout cramped_room --p0 ProAgent --p1 Greedy \
  --provider bailian --gpt_model deepseek-v3.2 --prompt_level l3-aip \
  --persona leader_v2 --horizon 100 --episode 3 --save false | tee logs/leader_v2.log
python src/practice_metrics.py logs/leader_v2.log
```

For dynamic state verification use `--p1 Random --emotion stress --horizon 400 --episode 1`. The reconstructed regular and stress modes update the state once per environment step to avoid counting a re-plan twice. The observed historical frustration threshold is 8.

## Files

- `ProAgent_practice.patch` — apply against the pinned upstream commit
- `changed_files/src/proagent/practice.py` — reconstructed parsing and state logic
- `changed_files/src/practice_metrics.py` — reconstructed high-level skill metrics
- `changed_files/src/prompts/gpt/planner/personas/` — four prompt conditions
- `results/` — historical report summary, with sample-size limitations

## Attribution and license

The base project is [PKU-Alignment/ProAgent](https://github.com/PKU-Alignment/ProAgent), originally copyright CeyaoZhang (2023). Its [MIT License](LICENSE) is preserved. The patch archive contains later reconstruction and experiment materials for this study.
