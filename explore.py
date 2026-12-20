"""Build a self-contained HTML view from the published scores."""
import json
from pathlib import Path

from risk_lab import load

panels = []
for name, title, candidate, controls, unit in [
    ("volatility", "Variance · Pattern", "pattern", ["pool", "recent", "ewma"], "QLIKE"),
    ("joint", "Friday options · Joint", "joint_crps", ["fixed_crps", "conditional_crps", "smile_crps"], "CRPS"),
    ("ensemble", "Monday options · Adaptive", "adaptive_crps", ["joint_crps", "regime_crps", "equal_crps"], "CRPS"),
    ("followup", "Thursday options · EVT", "evt_crps", ["joint_crps", "fixed_crps"], "CRPS"),
    ("followup", "Thursday tail · EVT", "evt_pin", ["joint_pin", "fixed_pin"], "Pinball"),
]:
    df = load(name)
    panels.append(dict(title=title, unit=unit, dates=df.index.strftime("%Y-%m-%d").tolist(),
                       scores=df[[candidate, *controls]].astype(object).where(df[[candidate, *controls]].notna(), None).to_dict("list")))

root = Path(__file__).resolve().parent
template = (root / "view.html.in").read_text()
(root / "index.html").write_text(template.replace("__PANELS__", json.dumps(panels, allow_nan=False)))
