"""Coverage karşılaştırma grafiğini üretir (raporlar/ozet.json'dan).

Çalıştırma: python araclar/grafik_ciz.py   (olcum.py'den sonra)
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
R = json.loads((KOK / "raporlar" / "ozet.json").read_text(encoding="utf-8"))
CIKTI = KOK / "raporlar" / "grafikler"
CIKTI.mkdir(parents=True, exist_ok=True)

RENK = {"Statement": "#257de0", "Branch": "#f47230", "Path": "#00b894"}
ANAH = {"Statement": "ifade_%", "Branch": "dal_%", "Path": "yol_%"}
BASLIK = {"MO": "istegi_analiz_et", "RA": "risk_puani_hesapla",
          "NO": "istegi_normallestir", "SQ": "sql_enjeksiyonu_tespit"}
TAKIM = ["statement", "branch", "path"]

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#9ca3af", "axes.labelcolor": "#374151",
                     "xtick.color": "#374151", "ytick.color": "#6b7280"})
fig, eksenler = plt.subplots(2, 2, figsize=(10, 6.4), sharey=True)
gen = 0.26
for eks, kod in zip(eksenler.flat, BASLIK):
    for i, olcut in enumerate(RENK):
        xs, ys = [], []
        for j, takim in enumerate(TAKIM):
            f = R["takimlar"][takim]["fonksiyonlar"][kod]
            xs.append(j + (i - 1) * gen)
            ys.append(f[ANAH[olcut]])
        cubuk = eks.bar(xs, ys, width=gen - 0.03, color=RENK[olcut],
                        label=olcut, zorder=3)
        for x, y in zip(xs, ys):
            eks.text(x, y + 1.5, f"{y:g}", ha="center", va="bottom",
                     fontsize=7.5, color="#1f2937")
    etiket = []
    for takim in TAKIM:
        n = R["takimlar"][takim]["fonksiyonlar"][kod]["test_sayisi"]
        etiket.append(f"{takim.capitalize()} takımı\n({n} test)")
    eks.set_xticks(range(3), etiket)
    eks.set_title(f"{kod}: {BASLIK[kod]}()", fontsize=10, loc="left",
                  color="#111827")
    eks.set_ylim(0, 112)
    eks.set_yticks([0, 25, 50, 75, 100])
    eks.grid(axis="y", color="#e5e7eb", linewidth=0.8, zorder=0)
    eks.tick_params(axis="x", length=0)
for eks in eksenler[:, 0]:
    eks.set_ylabel("Kapsam (%)")
el, ad = eksenler[0, 0].get_legend_handles_labels()
fig.legend(el, [a + " Coverage" for a in ad], loc="upper center", ncol=3,
           frameon=False, bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(rect=(0, 0, 1, 0.95))
fig.savefig(CIKTI / "coverage_karsilastirma.png", dpi=220)
print("ok")