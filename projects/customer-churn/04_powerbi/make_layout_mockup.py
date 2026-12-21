"""make_layout_mockup.py - draws the intended 3-page Power BI layout as a PNG.

This is not the dashboard. It is a picture of how the three pages are meant to
be arranged, with the real numbers in place, so you can see the target while you
build. Run it after the Python step (it reuses 05_churn_drivers.png).

  python3 make_layout_mockup.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DRIVERS = os.path.join(HERE, "..", "03_python", "outputs", "05_churn_drivers.png")
OUT = os.path.join(HERE, "dashboard_layout_3pages.png")

NAVY = "#12324f"; RED = "#c0392b"; GREEN = "#2e7d5b"; GREY = "#5b6b7a"; LIGHT = "#f2f5f8"
plt.rcParams["font.family"] = "DejaVu Sans"


def card(fig, x, y, w, h, label, value, sub=""):
    ax = fig.add_axes([x, y, w, h]); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 1, 1, facecolor=LIGHT, edgecolor="#d6dde4", lw=1, transform=ax.transAxes))
    ax.text(0.05, 0.80, label, fontsize=9, color=GREY, transform=ax.transAxes)
    ax.text(0.05, 0.36, value, fontsize=18, weight="bold", color=NAVY, transform=ax.transAxes)
    if sub:
        ax.text(0.05, 0.10, sub, fontsize=7.8, color=GREY, transform=ax.transAxes)


def header(fig, title, sub):
    ax = fig.add_axes([0, 0.905, 1, 0.095]); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 1, 1, facecolor=NAVY, transform=ax.transAxes))
    ax.text(0.02, 0.58, title, fontsize=19, weight="bold", color="white", transform=ax.transAxes, va="center")
    ax.text(0.02, 0.20, sub, fontsize=8.6, color="#c8d4e0", transform=ax.transAxes, va="center")


def footer(fig):
    fig.text(0.02, 0.012,
             "LAYOUT MOCK - real numbers drawn in the intended layout. Build it in Power BI with POWERBI_STEPS.md.",
             fontsize=7.5, color=GREY)


def panel_title(ax, t, size=10):
    ax.set_title(t, fontsize=size, weight="bold", color=NAVY, loc="left", pad=5)


def hbar(ax, labels, vals, xmax, color=RED, fs=8.6):
    ax.barh(labels, vals, color=color)
    for i, v in enumerate(vals):
        ax.text(v + xmax * 0.015, i, f"{v}%", va="center", fontsize=fs)
    ax.set_xlim(0, xmax)
    ax.tick_params(labelsize=fs)


def page1():
    fig = plt.figure(figsize=(16, 9), facecolor="white")
    header(fig, "Customer Churn  -  Telco",
           "7,043 customers  ·  1,869 left last month  ·  IBM Telco Customer Churn sample dataset")
    card(fig, 0.02, 0.755, 0.225, 0.115, "Total customers", "7,043", "all rows in the dataset")
    card(fig, 0.2625, 0.755, 0.225, 0.115, "Churn rate", "26.5%", "1,869 of 7,043")
    card(fig, 0.505, 0.755, 0.225, 0.115, "Churned customers", "1,869", "left in the last month")
    card(fig, 0.7475, 0.755, 0.225, 0.115, "Revenue lost / month", "$139,131", "30.5% of monthly revenue")

    ax = fig.add_axes([0.115, 0.425, 0.215, 0.255])
    hbar(ax, ["Two year", "One year", "Month-to-month"], [2.8, 11.3, 42.7], 52)
    ax.set_xlabel("Churn rate (%)", fontsize=8.6)
    panel_title(ax, "Churn by contract type")

    ax = fig.add_axes([0.395, 0.425, 0.235, 0.255])
    bands = ["0-6", "7-12", "13-24", "25-36", "37-48", "49-60", "61-72"]
    v = [52.9, 35.9, 28.7, 21.6, 19.0, 14.4, 6.6]
    ax.bar(bands, v, color=RED)
    for i, x in enumerate(v):
        ax.text(i, x + 1.3, f"{x}", ha="center", fontsize=8)
    ax.set_ylim(0, 62)
    ax.set_ylabel("Churn rate (%)", fontsize=8.6)
    ax.set_xlabel("Tenure band (months)", fontsize=8.6)
    panel_title(ax, "The first six months are the danger zone")
    ax.tick_params(labelsize=8.6)

    ax = fig.add_axes([0.70, 0.425, 0.26, 0.255])
    ax.pie([5174, 1869], labels=["Stayed\n5,174", "Churned\n1,869"], colors=[GREEN, RED],
           autopct="%1.1f%%", startangle=90, textprops={"fontsize": 8.6},
           wedgeprops={"width": 0.45, "edgecolor": "white"}, pctdistance=0.78)
    panel_title(ax, "1,869 of 7,043 left")

    ax = fig.add_axes([0.115, 0.09, 0.345, 0.235])
    hbar(ax, ["No internet", "DSL", "Fiber optic"], [7.4, 19.0, 41.9], 52)
    ax.set_xlabel("Churn rate (%)", fontsize=8.6)
    panel_title(ax, "Churn by internet service")

    ax = fig.add_axes([0.565, 0.09, 0.40, 0.235])
    hbar(ax, ["Credit card (auto)", "Bank transfer (auto)", "Mailed check", "Electronic check"],
         [15.2, 16.7, 19.1, 45.3], 52)
    ax.set_xlabel("Churn rate (%)", fontsize=8.6)
    panel_title(ax, "Churn by payment method")
    footer(fig)
    return fig


def page2():
    fig = plt.figure(figsize=(16, 9), facecolor="white")
    header(fig, "Who is churning", "Every visual on this page responds to the page-1 slicers")

    ax = fig.add_axes([0.075, 0.42, 0.40, 0.42])
    m = np.array([[55.2, 10.3, 0.0], [42.0, 10.6, 0.0], [37.7, 8.1, 0.0], [32.5, 8.0, 2.1],
                  [33.5, 13.1, 2.2], [27.8, 13.7, 4.0], [22.2, 12.1, 3.1]])
    ax.imshow(m, cmap="Reds", aspect="auto", vmin=0, vmax=60)
    ax.set_xticks([0, 1, 2], ["Month-to-month", "One year", "Two year"], fontsize=8.8)
    ax.set_yticks(range(7), ["0-6", "7-12", "13-24", "25-36", "37-48", "49-60", "61-72"], fontsize=8.8)
    for i in range(7):
        for j in range(3):
            ax.text(j, i, f"{m[i, j]:.1f}", ha="center", va="center", fontsize=8.8,
                    color="white" if m[i, j] > 30 else "#333")
    ax.set_ylabel("Tenure band (months)", fontsize=8.8)
    panel_title(ax, "Churn rate (%) by tenure band and contract")

    ax = fig.add_axes([0.545, 0.625, 0.42, 0.205])
    v = [21.4, 45.8, 35.8, 27.4, 22.3, 12.4, 5.3]
    ax.bar(range(7), v, color=RED)
    for i, x in enumerate(v):
        ax.text(i, x + 1.2, f"{x}", ha="center", fontsize=7.8)
    ax.set_xticks(range(7), [str(i) for i in range(7)], fontsize=8.6)
    ax.set_ylim(0, 60)
    ax.set_xlabel("Number of add-on services", fontsize=8.6)
    ax.set_ylabel("Churn rate (%)", fontsize=8.6)
    panel_title(ax, "More add-ons, less churn", size=9.5)
    ax.tick_params(labelsize=8.4)

    ax = fig.add_axes([0.545, 0.42, 0.42, 0.155])
    groups = ["Senior citizen", "Has partner", "Has dependents"]
    yes = [41.7, 19.7, 15.5]; no = [23.6, 33.0, 31.3]
    x = np.arange(3); w = 0.36
    ax.bar(x - w / 2, no, w, label="No", color="#8fa8bd")
    ax.bar(x + w / 2, yes, w, label="Yes", color=RED)
    for i in range(3):
        ax.text(i - w / 2, no[i] + 1, f"{no[i]}", ha="center", fontsize=7.6)
        ax.text(i + w / 2, yes[i] + 1, f"{yes[i]}", ha="center", fontsize=7.6)
    ax.set_xticks(x, groups, fontsize=8.6)
    ax.set_ylim(0, 50)
    ax.set_ylabel("Churn rate (%)", fontsize=8.6)
    ax.legend(fontsize=7.6, ncol=2, loc="upper right", frameon=False)
    panel_title(ax, "Demographics", size=9.5)
    ax.tick_params(labelsize=8.4)

    ax = fig.add_axes([0.075, 0.075, 0.89, 0.22])
    rng = np.random.default_rng(7)
    ax.scatter(rng.uniform(0, 72, 900), rng.uniform(18, 120, 900), s=9, color=GREEN, alpha=0.35, label="Stayed")
    ax.scatter(rng.uniform(0, 24, 600), rng.uniform(60, 120, 600), s=9, color=RED, alpha=0.35, label="Churned")
    ax.set_xlabel("Tenure (months)", fontsize=8.6)
    ax.set_ylabel("Monthly charge ($)", fontsize=8.6)
    ax.legend(frameon=False, fontsize=8.6, loc="upper right")
    ax.tick_params(labelsize=8.4)
    panel_title(ax, "Churners cluster in the first months, at higher prices")
    fig.text(0.075, 0.345,
             "Note: 0 add-ons looks safe only because it includes the 1,526 customers with no internet at all "
             "(7.4% churn). Among customers who do have internet, every extra add-on lowers churn.",
             fontsize=8.2, color=GREY, style="italic")
    footer(fig)
    return fig


def page3():
    fig = plt.figure(figsize=(16, 9), facecolor="white")
    header(fig, "Can we predict it, and what do we do?",
           "Logistic regression on 18 features  ·  ROC AUC 0.842  ·  out-of-fold scores for all 7,043 customers")
    card(fig, 0.02, 0.765, 0.21, 0.105, "Risk threshold (what-if)", "0.50", "drag 0.00 - 1.00")
    card(fig, 0.245, 0.765, 0.21, 0.105, "Customers at risk", "2,860", "score >= 0.50")
    card(fig, 0.47, 0.765, 0.21, 0.105, "Revenue at risk / month", "$218,261", "score >= 0.50")

    ax = fig.add_axes([0.695, 0.765, 0.285, 0.105]); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 1, 1, facecolor=LIGHT, edgecolor="#d6dde4", lw=1, transform=ax.transAxes))
    ax.text(0.04, 0.74, "Honest scores of that flagged group", fontsize=8.6, color=GREY, transform=ax.transAxes)
    ax.text(0.04, 0.34, "precision 51.8%    recall 79.2%", fontsize=12, weight="bold", color=NAVY, transform=ax.transAxes)
    ax.text(0.04, 0.12, "half the calls are wasted, but 4 of 5 leavers are caught", fontsize=7.6, color=GREY, transform=ax.transAxes)

    ax = fig.add_axes([0.20, 0.43, 0.20, 0.24])
    labels = ["Low (0-30%)", "Medium (30-50%)", "High (50-70%)", "Very high (70-100%)"]
    vals = [2980, 1204, 1123, 1736]; rates = [4.7, 20.6, 34.2, 63.2]
    ax.barh(labels, vals, color=RED)
    for i, (v, r) in enumerate(zip(vals, rates)):
        ax.text(v + 45, i, f"{v:,} ({r}%)", va="center", fontsize=8)
    ax.set_xlim(0, 5400)
    ax.set_xlabel("Customers", fontsize=8.6)
    panel_title(ax, "Where the model puts the 7,043", size=9.5)
    ax.tick_params(labelsize=8.4)

    ax = fig.add_axes([0.475, 0.43, 0.225, 0.235])
    drivers = [("Two year contract", 0.25), ("No internet", 0.42), ("Tenure +1 SD", 0.46),
               ("One year contract", 0.49), ("Phone service", 0.68), ("Tech support", 0.70),
               ("Online security", 0.76), ("Senior citizen", 1.24), ("Streaming movies", 1.27),
               ("Multiple lines", 1.38), ("Streaming TV", 1.39), ("Paperless billing", 1.41),
               ("Electronic check", 1.54), ("Fiber optic", 2.45)]
    names = [d[0] for d in drivers]
    odds = [d[1] for d in drivers]
    cols = [GREEN if o < 1 else RED for o in odds]
    ax.barh(names, odds, color=cols)
    ax.axvline(1, color="#333", lw=0.8)
    ax.set_xlim(0, 3.1)
    ax.set_xlabel("Odds ratio (1 = no effect)", fontsize=8.2)
    for i, o in enumerate(odds):
        ax.text(o + 0.05, i, f"x{o:.2f}", va="center", fontsize=6.8)
    panel_title(ax, "What drives churn", size=9.5)
    ax.tick_params(labelsize=6.8)

    ax = fig.add_axes([0.735, 0.43, 0.245, 0.235]); ax.axis("off")
    panel_title(ax, "The 50 customers to call first", size=9.5)
    rows = [("Customer", "Tenure", "Monthly", "Prob."), ("4882-ORPOH", "1", "74.4", "0.94"),
            ("4127-VXBAH", "2", "89.9", "0.93"), ("6631-LJYBC", "1", "96.3", "0.92"),
            ("1376-YKXPN", "3", "79.6", "0.91"), ("2044-RXPZW", "2", "68.2", "0.90")]
    for i, row in enumerate(rows):
        for j, cell in enumerate(row):
            ax.text(0.02 + j * 0.26, 0.90 - i * 0.145, cell, fontsize=8.4, transform=ax.transAxes,
                    weight="bold" if i == 0 else "normal", color=NAVY if i == 0 else "#333")
        ax.plot([0.02, 0.98], [0.85 - i * 0.145, 0.85 - i * 0.145], color="#d6dde4", lw=0.8, transform=ax.transAxes)

    ax = fig.add_axes([0.02, 0.06, 0.96, 0.29]); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 1, 1, facecolor=LIGHT, edgecolor="#d6dde4", lw=1, transform=ax.transAxes))
    ax.text(0.02, 0.86, "What to do about it", fontsize=11, weight="bold", color=NAVY, transform=ax.transAxes)
    bullets = [
        "1.  Move month-to-month customers to a 1-year contract at month 3, before the 6-month danger zone (42.7% vs 11.3% churn).",
        "2.  Push electronic-check payers onto automatic payment: 45.3% churn vs 15-17% for card and bank transfer.",
        "3.  Bundle tech support + online security: 9.0% churn with both, 49.0% with neither.",
        "4.  If month-to-month churn matched the two-year rate: 1,545 customers and $112,834 a month saved.",
    ]
    for i, b in enumerate(bullets):
        ax.text(0.02, 0.63 - i * 0.19, b, fontsize=9.2, color="#243444", transform=ax.transAxes)
    footer(fig)
    return fig


for name, fn in [("page1", page1), ("page2", page2), ("page3", page3)]:
    f = fn()
    f.savefig(f"/tmp/{name}.png", dpi=110, facecolor="white")
    plt.close(f)

ims = [Image.open(f"/tmp/page{i}.png") for i in (1, 2, 3)]
w = max(i.width for i in ims)
gap = 26
H = sum(i.height for i in ims) + gap * 2
out = Image.new("RGB", (w, H), "#dfe5ea")
y = 0
for im in ims:
    out.paste(im, (0, y))
    y += im.height + gap
out.save(OUT)
print(OUT, out.size)
