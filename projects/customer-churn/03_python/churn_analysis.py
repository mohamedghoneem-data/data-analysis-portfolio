#!/usr/bin/env python3
"""
churn_analysis.py  -  Step 3 of the Customer Churn project.

WHAT IT DOES
  1. reads the star schema from ../02_sql/churn.db (not the CSV: the model must
     use the same source of truth as the SQL and the dashboard)
  2. EDA: churn rate, tenure, charges, segments
  3. trains two models to predict churn: Logistic Regression (the one you
     explain in an interview) and Random Forest (the stronger one)
  4. evaluates them honestly: precision, recall, F1, ROC AUC, confusion matrix,
     and a dummy baseline so the accuracy number means something
  5. extracts the top churn drivers as odds ratios
  6. writes 5 charts, a customer-level risk score file, and prints this report

MODELLING DECISIONS YOU SHOULD BE ABLE TO DEFEND
  * total_charges is left OUT of the model. It is almost exactly
    tenure_months x monthly_charges, so keeping all three makes the
    coefficients fight each other and the "drivers" stop meaning anything.
    It stays in the dashboard, where it is just a sum.
  * addon_count is left OUT of the model for the same reason: it is the sum of
    the six add-on flags. It stays in the dashboard for slicing.
  * "No internet service" / "No phone service" are folded into "No" for the six
    add-on columns and for multiple_lines. internet_service already says whether
    the customer has internet, so six extra dummies saying it again only add
    noise. The cleaned CSV keeps the original wording untouched.
  * OneHotEncoder(drop="first") so every categorical coefficient is read
    against a stated baseline category, not against an average.

WHAT IT DELIBERATELY DOES NOT DO
  * no feature engineering beyond what is in the data: every input column is a
    real column from the source file, so every driver can be traced back
  * no leakage: churn is "left within the last month", and no column is
    derived from it
  * no tuning on the test set: the decision threshold is picked on the
    training data with cross-validation, then applied once to the test set

RUN
  pip install pandas numpy scikit-learn matplotlib seaborn
  python3 churn_analysis.py

EXPECTED
  A report printed to the screen. Compare it with PYTHON_EXPECTED_OUTPUT.md.
  The numbers are fixed by random_state=42, so they should match exactly.
"""
import os
import sqlite3
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_predict, cross_validate
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             roc_auc_score, confusion_matrix, roc_curve,
                             precision_recall_curve)

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "..", "02_sql", "churn.db")
OUT = os.path.join(HERE, "outputs")
os.makedirs(OUT, exist_ok=True)

RANDOM_STATE = 42
sns.set_theme(style="whitegrid")
pd.set_option("display.width", 120)


def h(title):
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


# ---------------------------------------------------------------------------
# 1. LOAD FROM THE DATABASE
# ---------------------------------------------------------------------------
SQL = """
SELECT d.customer_id,
       d.gender, d.senior_citizen, d.has_partner, d.has_dependents,
       ph.phone_service, ph.multiple_lines,
       i.internet_service, i.online_security, i.online_backup, i.device_protection,
       i.tech_support, i.streaming_tv, i.streaming_movies, i.addon_count,
       ct.contract_type, ct.paperless_billing,
       p.payment_method,
       f.tenure_months, f.monthly_charges, f.total_charges,
       f.churned
FROM fact_customer f
JOIN dim_customer d  USING (customer_key)
JOIN dim_contract ct USING (contract_key)
JOIN dim_payment  p  USING (payment_key)
JOIN dim_internet i  USING (internet_key)
JOIN dim_phone    ph USING (phone_key)
ORDER BY d.customer_id
"""
con = sqlite3.connect(DB)
df = pd.read_sql_query(SQL, con)
con.close()

h("1. DATA")
print(f"customers              : {len(df):,}")
print(f"columns loaded         : {df.shape[1]}")
print(f"churned customers      : {int(df['churned'].sum()):,}")
print(f"churn rate             : {100 * df['churned'].mean():.2f}%")
print(f"missing values         : {int(df.isna().sum().sum())}")

# Fold "No internet service" / "No phone service" into "No" (see the header).
ADDON_COLS = ["online_security", "online_backup", "device_protection",
              "tech_support", "streaming_tv", "streaming_movies"]
for c in ADDON_COLS + ["multiple_lines"]:
    df[c] = df[c].replace({"No internet service": "No", "No phone service": "No"})

NUMERIC = ["tenure_months", "monthly_charges"]
CATEGORICAL = ["gender", "senior_citizen", "has_partner", "has_dependents",
               "phone_service", "multiple_lines", "internet_service",
               "online_security", "online_backup", "device_protection",
               "tech_support", "streaming_tv", "streaming_movies",
               "contract_type", "paperless_billing", "payment_method"]
FEATURES = NUMERIC + CATEGORICAL
X = df[FEATURES]
y = df["churned"]

print(f"numeric features       : {len(NUMERIC)}  {NUMERIC}")
print(f"categorical features   : {len(CATEGORICAL)}")
print(f"total input features   : {len(FEATURES)}")

# ---------------------------------------------------------------------------
# 2. EDA
# ---------------------------------------------------------------------------
h("2. EDA - the numbers the whole project rests on")
eda = pd.DataFrame({
    "churned": df.groupby("churned")["tenure_months"].agg(["count", "mean"]).loc[1],
    "retained": df.groupby("churned")["tenure_months"].agg(["count", "mean"]).loc[0],
}).T
print("\nTenure and money by churn status:")
summary = df.groupby("churned")[["tenure_months", "monthly_charges", "total_charges"]].mean().round(2)
summary.index = ["retained (0)", "churned (1)"]
print(summary.to_string())

print("\nChurn rate by contract type:")
ct = df.groupby("contract_type")["churned"].agg(customers="count", churned="sum")
ct["churn_rate_pct"] = (100 * ct["churned"] / ct["customers"]).round(2)
print(ct.sort_values("churn_rate_pct", ascending=False).to_string())

print("\nChurn rate by payment method:")
pm = df.groupby("payment_method")["churned"].agg(customers="count", churned="sum")
pm["churn_rate_pct"] = (100 * pm["churned"] / pm["customers"]).round(2)
print(pm.sort_values("churn_rate_pct", ascending=False).to_string())

print("\nChurn rate by internet service:")
it = df.groupby("internet_service")["churned"].agg(customers="count", churned="sum")
it["churn_rate_pct"] = (100 * it["churned"] / it["customers"]).round(2)
print(it.sort_values("churn_rate_pct", ascending=False).to_string())

# Chart 1: overview
fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
counts = df["churned"].value_counts().sort_index()
ax[0].bar(["Stayed", "Churned"], counts.values, color=["#2e7d5b", "#c0392b"])
for i, v in enumerate(counts.values):
    ax[0].text(i, v + 40, f"{v:,}\n({100*v/len(df):.1f}%)", ha="center", fontsize=11)
ax[0].set_title("Customers who churned", fontsize=13, weight="bold")
ax[0].set_ylabel("Customers")
ax[0].set_ylim(0, counts.max() * 1.18)

for label, color in [(0, "#2e7d5b"), (1, "#c0392b")]:
    sns.histplot(df.loc[df["churned"] == label, "tenure_months"], bins=24,
                 ax=ax[1], color=color, alpha=0.55,
                 label=("Stayed" if label == 0 else "Churned"), stat="count")
ax[1].set_title("Tenure at the moment we look", fontsize=13, weight="bold")
ax[1].set_xlabel("Months as a customer")
ax[1].legend()
plt.tight_layout()
plt.savefig(os.path.join(OUT, "01_churn_overview.png"), dpi=150)
plt.close()

# Chart 2: segments
fig, axes = plt.subplots(2, 2, figsize=(13, 8))
for ax_, col, title in [
    (axes[0, 0], "contract_type", "Churn rate by contract"),
    (axes[0, 1], "payment_method", "Churn rate by payment method"),
    (axes[1, 0], "internet_service", "Churn rate by internet service"),
    (axes[1, 1], "addon_count", "Churn rate by number of add-ons"),
]:
    g = df.groupby(col)["churned"].mean().mul(100).sort_values(ascending=False)
    sns.barplot(x=g.values, y=[str(i) for i in g.index], ax=ax_, color="#c0392b")
    ax_.set_title(title, fontsize=12, weight="bold")
    ax_.set_xlabel("Churn rate (%)")
    ax_.set_ylabel("")
    for i, v in enumerate(g.values):
        ax_.text(v + 0.6, i, f"{v:.1f}%", va="center", fontsize=9)
    ax_.set_xlim(0, max(g.values) * 1.22)
plt.suptitle(f"Churn rate by segment (overall {100*df['churned'].mean():.1f}%)",
             fontsize=14, weight="bold")
plt.tight_layout()
plt.savefig(os.path.join(OUT, "02_segment_churn.png"), dpi=150)
plt.close()

# ---------------------------------------------------------------------------
# 3. MODELS
# ---------------------------------------------------------------------------
h("3. MODELS")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, stratify=y, random_state=RANDOM_STATE)
print(f"train rows             : {len(X_train):,}  (churn rate {100*y_train.mean():.2f}%)")
print(f"test rows              : {len(X_test):,}  (churn rate {100*y_test.mean():.2f}%)")

prep = ColumnTransformer([
    ("num", StandardScaler(), NUMERIC),
    ("cat", OneHotEncoder(handle_unknown="ignore", drop="first", sparse_output=False), CATEGORICAL),
])

logreg = Pipeline([
    ("prep", prep),
    ("model", LogisticRegression(max_iter=2000, class_weight="balanced",
                                 random_state=RANDOM_STATE)),
])
rf = Pipeline([
    ("prep", prep),
    ("model", RandomForestClassifier(n_estimators=400, min_samples_leaf=5,
                                     class_weight="balanced_subsample",
                                     random_state=RANDOM_STATE, n_jobs=-1)),
])
dummy = DummyClassifier(strategy="most_frequent")


def evaluate(name, model, threshold=0.5):
    proba = model.predict_proba(X_test)[:, 1]
    pred = (proba >= threshold).astype(int)
    return {
        "model": name,
        "threshold": threshold,
        "accuracy": accuracy_score(y_test, pred),
        "precision": precision_score(y_test, pred, zero_division=0),
        "recall": recall_score(y_test, pred, zero_division=0),
        "f1": f1_score(y_test, pred, zero_division=0),
        "roc_auc": roc_auc_score(y_test, proba),
    }


dummy.fit(X_train, y_train)
logreg.fit(X_train, y_train)
rf.fit(X_train, y_train)

rows = [evaluate("Dummy (always 'stays')", dummy),
        evaluate("Logistic Regression", logreg),
        evaluate("Random Forest", rf)]

print("\nHold-out test set, threshold 0.50:")
res = pd.DataFrame(rows).set_index("model").drop(columns="threshold")
print(res.round(3).to_string())

print("\n5-fold cross-validation on the training set (ROC AUC):")
cv_rows = []
for name, model in [("Logistic Regression", logreg), ("Random Forest", rf)]:
    cv = cross_validate(model, X_train, y_train, cv=StratifiedKFold(5, shuffle=True,
                        random_state=RANDOM_STATE), scoring=["roc_auc", "f1", "recall"])
    cv_rows.append({
        "model": name,
        "roc_auc_mean": cv["test_roc_auc"].mean(),
        "roc_auc_std": cv["test_roc_auc"].std(),
        "f1_mean": cv["test_f1"].mean(),
        "recall_mean": cv["test_recall"].mean(),
    })
cv_df = pd.DataFrame(cv_rows).set_index("model")
print(cv_df.round(3).to_string())

# ---------------------------------------------------------------------------
# 4. CHOOSING THE DECISION THRESHOLD (on training data only)
# ---------------------------------------------------------------------------
h("4. DECISION THRESHOLD")
# Out-of-fold probabilities on the TRAINING data: each customer is scored by a
# model that never saw them. Nothing from the test set is used to pick this.
oof = cross_val_predict(logreg, X_train, y_train,
                        cv=StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE),
                        method="predict_proba")[:, 1]
grid = np.round(np.arange(0.10, 0.91, 0.01), 2)
f1s = [f1_score(y_train, (oof >= t).astype(int)) for t in grid]
best_threshold = float(grid[int(np.argmax(f1s))])
print(f"best F1 on training folds at threshold : {best_threshold:.2f}")
print(f"F1 there                              : {max(f1s):.3f}")

logreg_tuned = evaluate("Logistic Regression (tuned threshold)", logreg, best_threshold)
print(f"\nSame model on the untouched test set at {best_threshold:.2f}:")
print(pd.DataFrame([logreg_tuned]).set_index("model").round(3).to_string())

# The threshold is a business decision, not a statistical one. Missing a
# churner usually costs more than a wasted retention offer, so show the trade-off.
print("\nThe trade-off on the test set (Logistic Regression):")
tradeoff = []
for t in [0.30, 0.40, 0.50, 0.60, 0.70]:
    r = evaluate("Logistic Regression", logreg, t)
    tradeoff.append({"threshold": t, "accuracy": r["accuracy"], "precision": r["precision"],
                     "recall": r["recall"], "f1": r["f1"]})
print(pd.DataFrame(tradeoff).set_index("threshold").round(3).to_string())

# Confusion matrix + classification report at the tuned threshold
proba_lr = logreg.predict_proba(X_test)[:, 1]
pred_lr = (proba_lr >= best_threshold).astype(int)
cm = confusion_matrix(y_test, pred_lr)
print("\nConfusion matrix (rows = truth, columns = prediction):")
print(pd.DataFrame(cm, index=["actually stayed", "actually churned"],
                   columns=["predicted stayed", "predicted churned"]).to_string())
tn, fp, fn, tp = cm.ravel()
print(f"\ncaught {tp} of {tp+fn} real churners, missed {fn}")
print(f"flagged {fp} loyal customers by mistake")
print(f"precision {tp/(tp+fp):.3f}  recall {tp/(tp+fn):.3f}")

fig, ax = plt.subplots(figsize=(5.5, 4.5))
sns.heatmap(cm, annot=True, fmt="d", cmap="Reds", cbar=False,
            xticklabels=["stayed", "churned"], yticklabels=["stayed", "churned"], ax=ax)
ax.set_xlabel("Predicted")
ax.set_ylabel("Actual")
ax.set_title(f"Logistic Regression, threshold {best_threshold:.2f}", fontsize=12, weight="bold")
plt.tight_layout()
plt.savefig(os.path.join(OUT, "03_confusion_matrix.png"), dpi=150)
plt.close()

# ROC curve
fig, ax = plt.subplots(figsize=(6, 5))
for name, model in [("Logistic Regression", logreg), ("Random Forest", rf)]:
    p = model.predict_proba(X_test)[:, 1]
    fpr, tpr, _ = roc_curve(y_test, p)
    ax.plot(fpr, tpr, label=f"{name} (AUC {roc_auc_score(y_test, p):.3f})")
ax.plot([0, 1], [0, 1], "--", color="grey", label="Random guess (AUC 0.500)")
ax.set_xlabel("False positive rate")
ax.set_ylabel("True positive rate")
ax.set_title("ROC curve on the test set", fontsize=12, weight="bold")
ax.legend(loc="lower right")
plt.tight_layout()
plt.savefig(os.path.join(OUT, "04_roc_curve.png"), dpi=150)
plt.close()

# ---------------------------------------------------------------------------
# 5. WHAT DRIVES CHURN (odds ratios from the logistic regression)
# ---------------------------------------------------------------------------
h("5. TOP CHURN DRIVERS")
feat_names = (NUMERIC
              + list(logreg.named_steps["prep"].named_transformers_["cat"].get_feature_names_out(CATEGORICAL)))
coefs = logreg.named_steps["model"].coef_[0]
drivers = pd.DataFrame({"feature": feat_names, "coef": coefs})
drivers["odds_ratio"] = np.exp(drivers["coef"])
drivers["effect"] = np.where(drivers["coef"] > 0, "raises churn risk", "lowers churn risk")
drivers["abs_coef"] = drivers["coef"].abs()
top = drivers.sort_values("abs_coef", ascending=False).head(15)
enc = logreg.named_steps["prep"].named_transformers_["cat"]
baselines = dict(zip(CATEGORICAL, [cats[0] for cats in enc.categories_]))
print("Each categorical coefficient is relative to its baseline category:")
for k, v in baselines.items():
    print(f"    {k:<20} baseline = {v}")
print("Odds ratio > 1 means the feature pushes churn up; < 1 means it protects.")
print("Numeric features are standardised, so their odds ratios are per one standard deviation:")
for c in NUMERIC:
    print(f"    {c:<20} 1 SD = {X[c].std():.2f}")
print(top[["feature", "odds_ratio", "effect"]].assign(
    odds_ratio=lambda d: d["odds_ratio"].round(2)).to_string(index=False))

top12 = top.head(12).sort_values("coef")
fig, ax = plt.subplots(figsize=(9, 6))
colors = ["#c0392b" if v > 0 else "#2e7d5b" for v in top12["coef"]]
ax.barh(top12["feature"], top12["coef"], color=colors)
ax.axvline(0, color="black", linewidth=0.8)
ax.set_xlabel("Logistic regression coefficient (positive = more likely to churn)")
ax.set_title("Top 12 churn drivers", fontsize=12, weight="bold")
span = top12["coef"].abs().max()
ax.set_xlim(-span * 1.45, span * 1.25)
for i, (v, o) in enumerate(zip(top12["coef"], top12["odds_ratio"])):
    ax.text(v + (span * 0.03 if v > 0 else -span * 0.03), i, f"x{o:.2f}",
            va="center", ha="left" if v > 0 else "right", fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(OUT, "05_churn_drivers.png"), dpi=150)
plt.close()

# ---------------------------------------------------------------------------
# 6. CUSTOMER-LEVEL RISK SCORES for Power BI
# ---------------------------------------------------------------------------
h("6. RISK SCORES FOR POWER BI")
# Out-of-fold scores for EVERY customer: each one is scored by a model that did
# not see that customer. That is the honest way to put a probability next to a
# name. In-sample scores would look better than the model really is.
oof_all = cross_val_predict(logreg, X, y, cv=StratifiedKFold(5, shuffle=True,
                            random_state=RANDOM_STATE), method="predict_proba")[:, 1]
scores = pd.DataFrame({
    "customer_id": df["customer_id"],
    "churn_probability": np.round(oof_all, 4),
    "actual_churn": df["churned"],
})
scores["risk_band"] = pd.cut(scores["churn_probability"],
                             bins=[0, 0.3, 0.5, 0.7, 1.0],
                             labels=["Low (0-30%)", "Medium (30-50%)",
                                     "High (50-70%)", "Very high (70-100%)"])
scores.to_csv(os.path.join(OUT, "churn_scores.csv"), index=False)

check = scores.groupby("risk_band", observed=False)["actual_churn"].agg(["count", "mean"])
check["actual_churn_rate_pct"] = (100 * check["mean"]).round(1)
check = check.drop(columns="mean").rename(columns={"count": "customers"})
print("Does the score separate real churners? (out-of-fold, all 7,043 customers)")
print(check.to_string())
print(f"\nscored customers       : {len(scores):,}")
print(f"customers above 50%    : {int((scores['churn_probability'] >= 0.5).sum()):,}")

print("\nFiles written to outputs/:")
for f in sorted(os.listdir(OUT)):
    print("  " + f)
print("\nDone.")
