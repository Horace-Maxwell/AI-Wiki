"""Original synthetic computer-use simulation. No model, screen or operating system is used:
clicks are Gaussian draws around a target centre, and the 'app' is a small Python state machine."""
import json
import math
import random

TARGETS = {
    'spreadsheet_cell': (64, 20),
    'toolbar_icon': (24, 24),
    'dialog_button': (96, 32),
}


def hit_probability(width, height, sigma):
    """P(|ex| < w/2) * P(|ey| < h/2) for independent N(0, sigma^2) errors in x and y."""
    return math.erf(width / (2 * math.sqrt(2) * sigma)) * math.erf(height / (2 * math.sqrt(2) * sigma))


def simulate_clicks(width, height, sigma_model, scale, trials, seed):
    """The agent sees a screenshot downscaled by `scale`, predicts an integer pixel there with
    Gaussian error sigma_model, and the harness maps it back by dividing by `scale`."""
    rng = random.Random(seed)
    cx, cy = 1000.0, 500.0
    hits = 0
    for _ in range(trials):
        px = round(cx * scale + rng.gauss(0, sigma_model))
        py = round(cy * scale + rng.gauss(0, sigma_model))
        x, y = px / scale, py / scale
        hits += abs(x - cx) < width / 2 and abs(y - cy) < height / 2
    return hits / trials


class ToySheetApp:
    """A spreadsheet tab bar with just enough behaviour for two ways to rename a sheet."""

    def __init__(self):
        self.tabs = ['Sheet1', 'Sheet2']
        self.editing = None
        self.menu = None
        self.buffer = ''

    def step(self, action):
        kind, arg = action
        if kind == 'double_click' and arg in self.tabs:
            self.editing, self.buffer = arg, ''
        elif kind == 'right_click' and arg in self.tabs:
            self.menu = arg
        elif kind == 'click' and arg == 'Rename...' and self.menu:
            self.editing, self.menu, self.buffer = self.menu, None, ''
        elif kind == 'type' and self.editing:
            self.buffer += arg
        elif kind == 'key' and arg == 'enter' and self.editing:
            self.tabs[self.tabs.index(self.editing)] = self.buffer
            self.editing = None


def run(trajectory):
    app = ToySheetApp()
    for action in trajectory:
        app.step(action)
    return app


def state_check(app):
    return app.tabs == ['Budget', 'Sheet2'] and app.editing is None


def action_match(trajectory, reference):
    return trajectory == reference


def success_with_retries(p, steps, budget):
    """P(at least `steps` successes within `budget` independent attempts), i.e. a failed step can be retried."""
    return sum(math.comb(n - 1, steps - 1) * p ** steps * (1 - p) ** (n - steps) for n in range(steps, budget + 1))


if __name__ == '__main__':
    grounding = {}
    for name, (w, h) in TARGETS.items():
        grounding[name] = {}
        for scale in (1.0, 0.5, 0.25):
            sigma_full = 6 / scale
            grounding[name][f'scale={scale}'] = dict(
                analytic=round(hit_probability(w, h, sigma_full), 4),
                simulated=round(simulate_clicks(w, h, 6, scale, 4000, seed=11), 4))

    reference = [('double_click', 'Sheet1'), ('type', 'Budget'), ('key', 'enter')]
    trajectories = {
        'reference_path': reference,
        'menu_path': [('right_click', 'Sheet1'), ('click', 'Rename...'), ('type', 'Budget'), ('key', 'enter')],
        'forgot_enter': [('double_click', 'Sheet1'), ('type', 'Budget')],
        'wrong_tab': [('double_click', 'Sheet2'), ('type', 'Budget'), ('key', 'enter')],
    }
    checking = {name: dict(final_tabs=run(t).tabs, state_check=state_check(run(t)),
                           action_match=action_match(t, reference))
                for name, t in trajectories.items()}

    budget = {f'p={p}': {f'L={L}': dict(no_retry=round(p ** L, 4),
                                          retry_within_15=round(success_with_retries(p, L, 15), 4))
                         for L in (5, 10)} for p in (0.8, 0.6)}
    print(json.dumps(dict(click_sigma_in_model_pixels=6, grounding_hit_rate=grounding,
                          execution_vs_action_matching=checking, step_budget=budget), indent=1))
