"""Reconstructed persona experiment and emotion logic from the practice notes."""

import re

PERSONAS = ('base', 'anxious', 'independent', 'leader', 'leader_v2')
EMOTION_MODES = ('off', 'standard', 'stress')

_PLAN_LINE = re.compile(
    r"^\s*\**\s*(?:Plan\s+for\s+<?Player\s+(?P<plan>[01])>?|"
    r"<?Player\s+(?P<bare>[01])>?)\s*\**\s*:\s*\**\s*(?P<skill>.*)$",
    re.IGNORECASE,
)
_INTENTION_LINE = re.compile(
    r"^\s*\**\s*Intention\s+for\s+<?Player\s+([01])>?\s*\**\s*:"
    r"\s*\**\s*(.*)$", re.IGNORECASE,
)
_SKILL = re.compile(
    r"^(?P<name>pickup_onion|pickup_tomato|pickup_dish|pickup|put_onion_in_pot|"
    r"put_tomato_in_pot|place_obj_on_counter|fill_dish_with_soup|deliver_soup|wait)"
    r"(?:\s*\(\s*(?P<argument>[^)]*)\))?(?=$|[\s`'\"*,.;])",
    re.IGNORECASE,
)
_PLAIN_SKILL_LINE = re.compile(
    r"""^\s*[`'"]?(?:pickup(?:_(?:onion|tomato|dish))?|put_(?:onion|tomato)_in_pot|"""
    r"""place_obj_on_counter|fill_dish_with_soup|deliver_soup|wait)"""
    r"""(?:\s*\([^)]*\))?[\s`'".]*$""", re.IGNORECASE,
)


def normalize_skill(text):
    """Convert a skill in a labeled response to the controller's spelling."""
    match = _SKILL.match(text.strip().lstrip("`'\"* "))
    if not match:
        return None
    name = match['name'].lower()
    argument = (match['argument'] or '').strip().strip("`'\"").lower()
    if name == 'pickup':
        return 'pickup_' + argument if argument in ('onion', 'dish', 'tomato') else None
    if name == 'wait':
        if argument and (not argument.isascii() or not argument.isdigit() or len(argument) > 2):
            return None
        duration = int(argument or '1')
        return 'wait({})'.format(duration) if 1 <= duration <= 20 else None
    return name


def parse_response_skill(response, player_index, intention=False):
    """Read the correct player line. Analysis text is never a source of skills."""
    lines = [line for line in response.splitlines() if line.strip() and not line.strip().startswith('```')]
    for line in reversed(lines):
        if intention:
            match = _INTENTION_LINE.match(line)
            if match and match[1] == str(player_index):
                return normalize_skill(match[2])
        else:
            match = _PLAN_LINE.match(line)
            if match and (match['plan'] or match['bare']) == str(player_index):
                return normalize_skill(match['skill'])
    if not intention and len(lines) == 1 and _PLAIN_SKILL_LINE.fullmatch(lines[0]):
        return normalize_skill(lines[0])
    return None


class EmotionEngine:
    """Maintain frustration and trust and choose a prompt for the current values."""

    def __init__(self, mode):
        if mode not in ('standard', 'stress'):
            raise ValueError('Expected standard or stress emotion mode')
        self.mode = mode
        self.reset()

    def reset(self):
        self.frustration = 2.0
        self.trust = 8.0
        self.last_timestep = None

    def stimuli(self, teammate_skill, skill_steps):
        skill = teammate_skill or ''
        if self.mode == 'standard':
            if 'wait' in skill:
                return 10.0, 0.0
            if 'deliver' in skill or 'put' in skill:
                return 0.0, 10.0
            return (6.0, 4.0) if skill else (2.5, 9.0)

        # Stress-test overrides in the archived Notion snippet, in priority order.
        if skill_steps == 0:
            return 1.0, 5.0
        if skill_steps > 3 or 'wait' in skill:
            return 10.0, 0.0
        if 'deliver' in skill or 'put' in skill:
            return 0.0, 10.0
        if 'pickup' in skill:
            return 2.0, 8.0
        return 8.8, 1.0

    def update(self, timestep, teammate_skill, skill_steps):
        if timestep == self.last_timestep:
            return False
        stimulus_f, stimulus_t = self.stimuli(teammate_skill, skill_steps)
        self.frustration = 0.75 * self.frustration + 0.25 * stimulus_f
        self.trust = 0.85 * self.trust + 0.15 * stimulus_t
        self.last_timestep = timestep
        return True

    def prompt(self):
        if self.frustration >= 8.0:
            return ('[SYSTEM ALERT: Your current emotion is Extreme Frustration. '
                    'You think your teammate is useless. Focus on completing feasible tasks on your own.]')
        if self.trust <= 3.5:
            return ('[EMOTION: You have low trust in your teammate. '
                    'Prefer a feasible plan that relies less on them.]')
        if self.frustration <= 3.0 and self.trust >= 7.0:
            return '[EMOTION: You are happy and trustful. Consider how to help your teammate.]'
        return '[EMOTION: Your frustration is {:.2f}/10 and your trust is {:.2f}/10.]'.format(
            self.frustration, self.trust
        )
