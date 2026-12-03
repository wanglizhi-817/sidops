from __future__ import annotations

import html
from pathlib import Path
from typing import Mapping


def _pct(value: object) -> str:
    return f"{100 * float(value):.2f}%"


def write_html(path: str | Path, comparison: Mapping[str, object], audit: Mapping[str, object]) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(f"""<!doctype html><meta charset='utf-8'><title>SIDOps lifecycle report</title>
<style>body{{font:16px system-ui;max-width:980px;margin:44px auto;color:#15223b}}h1{{font-size:36px}}.hero{{color:#5b21b6}}.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}.card{{padding:18px;border:1px solid #ddd6fe;border-radius:12px}}.big{{font-size:30px;font-weight:750;color:#6d28d9}}table{{border-collapse:collapse;width:100%;margin:24px 0}}th,td{{padding:12px;border-bottom:1px solid #e2e8f0;text-align:right}}th:first-child,td:first-child{{text-align:left}}.note{{background:#f5f3ff;padding:18px;border-left:4px solid #7c3aed}}</style>
<h1>SIDOps <span class='hero'>lifecycle report</span></h1><p>Semantic IDs are production state, not a preprocessing artifact.</p>
<div class='grid'><div class='card'><div class='big'>{_pct(comparison['naive_item_churn'])}</div>naive rebuild churn</div><div class='card'><div class='big'>{_pct(comparison['aligned_item_churn'])}</div>aligned churn</div><div class='card'><div class='big'>{_pct(comparison['cold_item_coverage'])}</div>new-item coverage</div></div>
<table><tr><th>Metric</th><th>Value</th></tr><tr><td>Catalog items</td><td>{audit['items']}</td></tr><tr><td>Unique semantic IDs</td><td>{audit['unique_full_sids']}</td></tr><tr><td>Category purity</td><td>{_pct(audit['category_purity'])}</td></tr><tr><td>Full collision rate</td><td>{_pct(audit['full_collision_rate'])}</td></tr><tr><td>Tail collision rate</td><td>{_pct(audit['tail_collision_rate'])}</td></tr></table>
<p class='note'><b>Scope:</b> label alignment reduces arbitrary identifier churn without changing the fresh semantic partition. It does not prove downstream recommendation lift. Validate with a frozen generator, constrained decoder and online rollout.</p>""", encoding="utf-8")
    return target
