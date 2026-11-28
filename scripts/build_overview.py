"""Build the one-page overview (docs/overview.pdf, docs/overview.png) from outputs/.

Country H is hypothetical (synthetic history). The Costa Rica panel is read from the committed
reconciliation against IMF Country Report 24/359.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from _page import AQUA, AXIS, BLUE, M, ORANGE, W, YELLOW, Page

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
REPO_URL = "github.com/narasimhamungi/sovereign-debt-sustainability"


def md_table(text: str, first_header: str) -> pd.DataFrame:
    lines = text.splitlines()
    i = next(k for k, line in enumerate(lines) if line.startswith(f"| {first_header} |"))
    head = [c.strip() for c in lines[i].strip("|").split("|")]
    rows = []
    for line in lines[i + 2:]:
        if not line.startswith("|"):
            break
        rows.append([c.strip() for c in line.strip("|").split("|")])
    return pd.DataFrame(rows, columns=head)


def main() -> None:
    dec = pd.read_csv(OUT / "decomposition.csv")
    sc = pd.read_csv(OUT / "scenarios.csv")
    fj, fi = pd.read_csv(OUT / "fan_joint.csv"), pd.read_csv(OUT / "fan_independent.csv")
    rec = md_table((OUT / "reconciliation_costa_rica_pfa_2024.md").read_text(), "Year | Debt: report")
    rec = rec.rename(columns={"Debt: report": "imf", "model without residual": "model"}).astype(
        {"Year": int, "imf": float, "model": float})
    gap = (rec["model"] - rec["imf"]).abs().max()
    wj, wi = (fj["p90"] - fj["p10"]).iloc[-1] * 100, (fi["p90"] - fi["p10"]).iloc[-1] * 100
    peak = sc.drop(columns="year").max() * 100

    p = Page("Sovereign debt sustainability analysis",
             "Public debt dynamics for a sovereign: the debt-to-GDP projection with a foreign-currency share, the "
             "standard decomposition of each year's change, one-standard-deviation shocks, and a fan chart that keeps "
             "the historical co-movement of the shocks. Checked against a published IMF debt table for Costa Rica.")
    y = p.flow(["Debt, rates,\ngrowth, FX share,\nprimary balance", "Projection, built\ntwice: ratios\nand levels",
                "Decomposition\nof each year's\nchange", "Deterministic\nshocks", "Fan chart from\njoint historical\nshocks",
                "Reconciled to\nan IMF table\n(Costa Rica)"], p.y0)
    y = p.tiles([(f"{gap:.2f} pp", f"largest gap to the IMF's Costa\nRica debt path, {rec['Year'].min()}-{rec['Year'].max()}"),
                 (f"{wj:.1f} vs {wi:.1f}", "p10-p90 width (pp of GDP): joint\nvs independent shock draws"),
                 (f"+{peak['combined'] - peak['baseline']:.1f} pp", "peak debt under the combined\nshock vs baseline")],
                y + 5)

    # chart 1: Costa Rica validation
    a1 = p.chart(M + 8, y + 13, 78, 40, "Costa Rica: IMF debt path vs this model (% of GDP)")
    a1.plot(rec["Year"], rec["imf"], color=BLUE, lw=2, marker="o", ms=3, label="IMF CR 24/359")
    a1.plot(rec["Year"], rec["model"], color=ORANGE, lw=1.4, ls="--", label="model, nothing fitted")
    a1.legend(fontsize=6.2, frameon=False)

    # chart 2: fan chart, Country H
    a2 = p.chart(118, y + 13, W - M - 118, 40, "Country H (hypothetical): debt fan chart (% of GDP)")
    a2.fill_between(fj["year"], fj["p10"] * 100, fj["p90"] * 100, color="#b6d5f8", lw=0, label="p10-p90, joint draws")
    a2.fill_between(fj["year"], fj["p25"] * 100, fj["p75"] * 100, color="#84b9f3", lw=0, label="p25-p75")
    a2.plot(fj["year"], fj["p50"] * 100, color=BLUE, lw=1.8, label="median")
    a2.plot(fi["year"], fi["p10"] * 100, color=ORANGE, lw=1, ls="--", label="p10/p90, independent draws")
    a2.plot(fi["year"], fi["p90"] * 100, color=ORANGE, lw=1, ls="--")
    a2.legend(fontsize=5.8, frameon=False, loc="upper left")
    a2.set_ylim(fj["p10"].min() * 100 - 2, fj["p90"].max() * 100 + 12)

    # chart 3: decomposition
    y2 = y + 13 + 40 + 15
    a3 = p.chart(M + 8, y2, 78, 40, "What drives each year's change (pp of GDP)")
    parts = [("primary_deficit", "primary deficit", BLUE), ("real_interest", "real interest", ORANGE),
             ("real_growth", "real growth", AQUA), ("exchange_rate", "exchange rate", YELLOW)]
    pos = [0.0] * len(dec)
    neg = [0.0] * len(dec)
    for col, lab, colr in parts:
        vals = dec[col] * 100
        bottoms = [pos[i] if v >= 0 else neg[i] for i, v in enumerate(vals)]
        a3.bar(dec["year"], vals, bottom=bottoms, color=colr, width=0.6, label=lab, edgecolor="white", lw=0.8)
        for i, v in enumerate(vals):
            if v >= 0:
                pos[i] += v
            else:
                neg[i] += v
    a3.plot(dec["year"], dec["change"] * 100, color="#191919", marker="o", ms=3, lw=1, label="change in debt")
    a3.axhline(0, color=AXIS, lw=0.6)
    a3.legend(fontsize=5.8, frameon=False, ncol=3, loc="lower center", bbox_to_anchor=(0.5, -0.42))

    # chart 4: shocks
    a4 = p.chart(118, y2, W - M - 118, 40, f"Peak debt above the baseline's {peak['baseline']:.1f}% (pp)", grid="x")
    order = [o for o in ["interest_rate", "exchange_rate", "growth", "primary_balance", "combined"] if o in peak.index]
    for i, k in enumerate(order[::-1]):
        v = peak[k] - peak["baseline"]
        a4.barh(i, v, color=BLUE, height=0.55)
        a4.text(v + 0.15, i, f"+{v:.1f}  (peak {peak[k]:.1f}%)", va="center", fontsize=6.2)
    a4.set_yticks(range(len(order)), [o.replace("_", " ").capitalize() for o in order[::-1]], fontsize=6.4)
    a4.set_xlim(0, (peak.max() - peak["baseline"]) * 1.6)
    a4.tick_params(axis="y", length=0)
    a4.spines["left"].set_visible(False)
    y3 = y2 + 40 + 21

    p.heading("What it shows", M, y3, size=9.5)
    end = p.bullets([
        f"From the IMF report's own inputs, the model's Costa Rica debt path stays within {gap:.2f} pp of GDP of the "
        f"IMF's in every year from {rec['Year'].min()} to {rec['Year'].max()}, with nothing fitted. The reconciliation "
        f"also rebuilds the report's automatic debt dynamics from its memo items; see docs/validation.md.",
        f"Drawing shocks jointly matters. On Country H the final-year p10-p90 range is {wj:.1f} pp of GDP with shocks "
        f"drawn together and {wi:.1f} pp drawn one by one. Country H's history was built with strong co-movement, so "
        f"this shows the mechanism, not a fact about a real country.",
        f"The combined one-standard-deviation shock lifts peak debt to {peak['combined']:.1f}% of GDP against "
        f"{peak['baseline']:.1f}% in the baseline; the largest single shock is "
        f"{peak.drop(['baseline', 'combined']).idxmax().replace('_', ' ')} ({peak.drop(['baseline', 'combined']).max():.1f}%).",
    ], y3 + 6.5, width=130, size=7.3)
    p.footer("Country H is hypothetical: synthetic history and projections. Not the IMF's or any rating agency's model, "
             "and not a rating. Built by scripts/build_overview.py from outputs/. " + REPO_URL, end)
    p.save(ROOT / "docs")


if __name__ == "__main__":
    main()
