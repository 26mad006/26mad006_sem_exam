
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

path = Path(__file__).parent
gym = pd.read_csv(path / "gym.csv")


# C2 (a) - Clean plan names
gym["plan"] = gym["plan"].str.strip().str.title()


# C2 (b) - Fill missing visits using plan-wise median
missing = gym["visits"].isna()

fill_result = gym.loc[missing, ["member", "plan"]].copy()

median_visits = gym.groupby("plan")["visits"].transform("median")

fill_result["filled_visits"] = median_visits[missing].values

gym["visits"] = gym["visits"].fillna(median_visits)

print("C2(b) - Filled missing visits:")
print(fill_result.to_string(index=False))


# C2 (c) - Date operations
gym["join_date"] = pd.to_datetime(gym["join_date"])

gym["join_month"] = gym["join_date"].dt.month_name()

gym["days_member"] = (
    pd.Timestamp("2026-12-01") - gym["join_date"]
).dt.days

print("\nC2(c) - Joining month and membership days:")
print(gym[["member", "join_month", "days_member"]].to_string(index=False))


# C2 (d) - Fee per visit and plan summary
gym["fee_per_visit"] = (gym["fee"] / gym["visits"]).round(2)

summary = gym.groupby("plan").agg(
    members=("member", "count"),
    avg_visits=("visits", "mean"),
    total_fee=("fee", "sum")
)

summary["avg_visits"] = summary["avg_visits"].round(2)

summary = summary.sort_values("total_fee", ascending=False)

print("\nC2(d) - Plan wise summary:")
print(summary.to_string())


# C2 (e) - Pivot table
pivot = pd.pivot_table(
    gym,
    index="join_month",
    columns="plan",
    values="member",
    aggfunc="count",
    fill_value=0
)

months = ["July", "August", "September", "October",
          "November", "December"]

pivot = pivot.reindex(months, fill_value=0)

print("\nC2(e) - Monthly membership table:")
print(pivot.to_string())


# Save cleaned data
gym.to_csv(path / "gym_cleaned.csv", index=False)


# C3 - Create 4 plots in one figure
fig, ax = plt.subplots(2, 2, figsize=(12, 9))


# (a) Bar chart - Total fee per plan
fee_data = gym.groupby("plan")["fee"].sum()

ax[0, 0].bar(fee_data.index, fee_data.values)
ax[0, 0].set_title("Total Fee by Plan")
ax[0, 0].set_xlabel("Plan")
ax[0, 0].set_ylabel("Total Fee")


# (b) Histogram - Age
sns.histplot(x="age", data=gym, ax=ax[0, 1])
ax[0, 1].set_title("Age Distribution")


# (c) Scatter plot - Age vs Visits
sns.scatterplot(
    data=gym,
    x="age",
    y="visits",
    hue="plan",
    ax=ax[1, 0]
)
ax[1, 0].set_title("Age vs Visits")


# (d) Box plot - Visits by plan
sns.boxplot(
    data=gym,
    x="plan",
    y="visits",
    ax=ax[1, 1]
)
ax[1, 1].set_title("Visits by Plan")


# Adjust and save figure
plt.tight_layout()
plt.savefig(path / "gym_report.png", dpi=160)
plt.show()


# C3 (f) - Find highest total fee and average visits
total = gym.groupby("plan")["fee"].sum()
average = gym.groupby("plan")["visits"].mean()

print("\nC3(f) - Highest Total Fee:")
print(total.idxmax(), total.max())

print("\nC3(f) - Highest Average Visits:")
print(average.idxmax(), round(average.max(), 2))



#output

'''
C2(b) — Members filled and values:
member plan  filled_visits
 Kunal Gold           22.0
  Isha Gold           22.0
\nC2(d) — Plan summary:
          members  avg_visits  total_fee
plan                                    
Platinum        2        26.5      10000
Gold            3        22.0       9000
Silver          3        11.0       4500
\nC2(e) — Join month x plan member count:
plan        Gold  Platinum  Silver
join_month                        
July           1         0       1
August         1         0       1
September      1         1       0
October        0         1       1
November       0         0       0
December       0         0       0
\nC3(f) — Highest total fee: Platinum 10000
C3(f) — Highest average visits: Platinum 26.5

'''