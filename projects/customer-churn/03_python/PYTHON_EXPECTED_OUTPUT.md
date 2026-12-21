# What your Python run should print

Run `python3 churn_analysis.py`. The numbers below are the exact output of my own
run on the same data. They are fixed by `random_state = 42`, so yours should
match line for line. If a number differs, check that you are reading
`../02_sql/churn.db` and that your `scikit-learn` is version 1.0 or newer.

Two things will differ harmlessly: the order of files listed at the end, and the
timing.

```

========================================================================
1. DATA
========================================================================
customers              : 7,043
columns loaded         : 22
churned customers      : 1,869
churn rate             : 26.54%
missing values         : 0
numeric features       : 2  ['tenure_months', 'monthly_charges']
categorical features   : 16
total input features   : 18

========================================================================
2. EDA - the numbers the whole project rests on
========================================================================

Tenure and money by churn status:
              tenure_months  monthly_charges  total_charges
retained (0)          37.57            61.27        2549.91
churned (1)           17.98            74.44        1531.80

Churn rate by contract type:
                customers  churned  churn_rate_pct
contract_type                                     
Month-to-month       3875     1655           42.71
One year             1473      166           11.27
Two year             1695       48            2.83

Churn rate by payment method:
                           customers  churned  churn_rate_pct
payment_method                                               
Electronic check                2365     1071           45.29
Mailed check                    1612      308           19.11
Bank transfer (automatic)       1544      258           16.71
Credit card (automatic)         1522      232           15.24

Churn rate by internet service:
                  customers  churned  churn_rate_pct
internet_service                                    
Fiber optic            3096     1297           41.89
DSL                    2421      459           18.96
No                     1526      113            7.40

========================================================================
3. MODELS
========================================================================
train rows             : 5,634  (churn rate 26.54%)
test rows              : 1,409  (churn rate 26.54%)

Hold-out test set, threshold 0.50:
                        accuracy  precision  recall     f1  roc_auc
model                                                              
Dummy (always 'stays')     0.735      0.000   0.000  0.000    0.500
Logistic Regression        0.740      0.507   0.783  0.616    0.842
Random Forest              0.779      0.564   0.727  0.636    0.843

5-fold cross-validation on the training set (ROC AUC):
                     roc_auc_mean  roc_auc_std  f1_mean  recall_mean
model                                                               
Logistic Regression         0.843        0.017    0.626        0.791
Random Forest               0.842        0.018    0.630        0.717

========================================================================
4. DECISION THRESHOLD
========================================================================
best F1 on training folds at threshold : 0.58
F1 there                              : 0.632

Same model on the untouched test set at 0.58:
                                       threshold  accuracy  precision  recall     f1  roc_auc
model                                                                                        
Logistic Regression (tuned threshold)       0.58     0.774      0.558   0.717  0.628    0.842

The trade-off on the test set (Logistic Regression):
           accuracy  precision  recall     f1
threshold                                    
0.3           0.646      0.423   0.922  0.580
0.4           0.700      0.464   0.856  0.602
0.5           0.740      0.507   0.783  0.616
0.6           0.778      0.566   0.695  0.624
0.7           0.790      0.614   0.561  0.587

Confusion matrix (rows = truth, columns = prediction):
                  predicted stayed  predicted churned
actually stayed                823                212
actually churned               106                268

caught 268 of 374 real churners, missed 106
flagged 212 loyal customers by mistake
precision 0.558  recall 0.717

========================================================================
5. TOP CHURN DRIVERS
========================================================================
Each categorical coefficient is relative to its baseline category:
    gender               baseline = Female
    senior_citizen       baseline = No
    has_partner          baseline = No
    has_dependents       baseline = No
    phone_service        baseline = No
    multiple_lines       baseline = No
    internet_service     baseline = DSL
    online_security      baseline = No
    online_backup        baseline = No
    device_protection    baseline = No
    tech_support         baseline = No
    streaming_tv         baseline = No
    streaming_movies     baseline = No
    contract_type        baseline = Month-to-month
    paperless_billing    baseline = No
    payment_method       baseline = Bank transfer (automatic)
Odds ratio > 1 means the feature pushes churn up; < 1 means it protects.
Numeric features are standardised, so their odds ratios are per one standard deviation:
    tenure_months        1 SD = 24.56
    monthly_charges      1 SD = 30.09
                        feature  odds_ratio            effect
         contract_type_Two year        0.25 lowers churn risk
   internet_service_Fiber optic        2.45 raises churn risk
            internet_service_No        0.42 lowers churn risk
                  tenure_months        0.46 lowers churn risk
         contract_type_One year        0.49 lowers churn risk
payment_method_Electronic check        1.54 raises churn risk
              phone_service_Yes        0.68 lowers churn risk
               tech_support_Yes        0.70 lowers churn risk
          paperless_billing_Yes        1.41 raises churn risk
               streaming_tv_Yes        1.39 raises churn risk
             multiple_lines_Yes        1.38 raises churn risk
            online_security_Yes        0.76 lowers churn risk
           streaming_movies_Yes        1.27 raises churn risk
             senior_citizen_Yes        1.24 raises churn risk
             has_dependents_Yes        0.84 lowers churn risk

========================================================================
6. RISK SCORES FOR POWER BI
========================================================================
Does the score separate real churners? (out-of-fold, all 7,043 customers)
                     customers  actual_churn_rate_pct
risk_band                                            
Low (0-30%)               2980                    4.7
Medium (30-50%)           1204                   20.6
High (50-70%)             1123                   34.2
Very high (70-100%)       1736                   63.2

scored customers       : 7,043
customers above 50%    : 2,860

Files written to outputs/:
  01_churn_overview.png
  02_segment_churn.png
  03_confusion_matrix.png
  04_roc_curve.png
  05_churn_drivers.png
  churn_scores.csv

Done.
```
