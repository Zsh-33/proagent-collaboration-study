"""Summarize one row per episode from ProAgent's text logs."""

import argparse
import csv
import math
import re
import sys
from collections import Counter
from pathlib import Path

from proagent.practice import normalize_skill


def read_episodes(log, player_index):
    plan_pattern = re.compile(r'^Player {}:\s*(.+)$'.format(player_index))
    episode_pattern = re.compile(r'^Episode \d+/\d+:\s*(\d+)\s*$')
    episode = 0
    plans = []
    for line in log:
        line = line.strip()
        if line.startswith('===P0 agent:'):
            plans.clear()
        match = plan_pattern.fullmatch(line)
        if match:
            skill = normalize_skill(match[1])
            if skill:
                plans.append('wait' if skill.startswith('wait(') else skill)
        match = episode_pattern.fullmatch(line)
        if match:
            episode += 1  # The original CLI could print Episode 2/1.
            if plans:
                yield episode, int(match[1]), plans
            plans = []


def metrics(plans):
    total = len(plans)
    counts = Counter(plans)
    redundant = sum(
        a.startswith('pickup_') and b == 'place_obj_on_counter'
        for a, b in zip(plans, plans[1:])
    )
    entropy = sum(-(count / total) * math.log2(count / total) for count in counts.values())
    return total, counts['wait'] / total, redundant / total, entropy


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('logs', nargs='+', type=Path)
    parser.add_argument('--player', type=int, choices=(0, 1), default=0)
    args = parser.parse_args()
    rows = []
    for path in args.logs:
        with path.open(encoding='utf-8-sig', errors='replace') as log:
            for episode, score, plans in read_episodes(log, args.player):
                rows.append((path.name, episode, score, *metrics(plans)))
    if not rows:
        parser.error('No completed episode with player plans was found.')
    writer = csv.writer(sys.stdout)
    writer.writerow(('log', 'episode', 'score', 'total_actions', 'wait_ratio',
                     'redundancy_rate', 'action_entropy'))
    writer.writerows(rows)


if __name__ == '__main__':
    main()
