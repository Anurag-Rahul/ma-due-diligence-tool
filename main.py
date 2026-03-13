import yfinance as yf          # connects to Yahoo Finance
import matplotlib.pyplot as plt  # library for creating charts and visualisations

acquirer = yf.Ticker("MSFT")  # Microsoft
target = yf.Ticker("EA")      # EA Games

# pulling revenue and EBITDA for both companies
acquirer_revenue = acquirer.income_stmt.loc["Total Revenue"]
target_revenue = target.income_stmt.loc["Total Revenue"]
acquirer_ebitda = acquirer.income_stmt.loc["EBITDA"]
target_ebitda = target.income_stmt.loc["EBITDA"]

# most recent and previous year revenues
acquirer_rev_latest = acquirer_revenue.iloc[0]
acquirer_rev_prev = acquirer_revenue.iloc[1]
target_rev_latest = target_revenue.iloc[0]
target_rev_prev = target_revenue.iloc[1]

# revenue growth
acquirer_growth = (acquirer_rev_latest - acquirer_rev_prev) / acquirer_rev_prev * 100
target_growth = (target_rev_latest - target_rev_prev) / target_rev_prev * 100

# EBITDA margin
acquirer_ebitda_margin = (acquirer_ebitda.iloc[0] / acquirer_rev_latest) * 100
target_ebitda_margin = (target_ebitda.iloc[0] / target_rev_latest) * 100

# EA valuation
target_info = target.info
target_market_cap = target_info.get("marketCap", 0)
target_debt = target_info.get("totalDebt", 0)
target_cash = target_info.get("totalCash", 0)
target_ebitda_value = target_ebitda.iloc[0]
target_ev = target_market_cap + target_debt - target_cash
target_ev_ebitda = target_ev / target_ebitda_value

# deal scoring
if target_growth > 10:
    growth_score = 25
elif target_growth > 5:
    growth_score = 18
elif target_growth > 0:
    growth_score = 10
else:
    growth_score = 0

if target_ebitda_margin > 30:
    margin_score = 25
elif target_ebitda_margin > 20:
    margin_score = 18
elif target_ebitda_margin > 10:
    margin_score = 10
else:
    margin_score = 5

if target_ev_ebitda < 10:
    valuation_score = 25
elif target_ev_ebitda < 15:
    valuation_score = 18
elif target_ev_ebitda < 20:
    valuation_score = 10
else:
    valuation_score = 0

size_ratio = (target_rev_latest / acquirer_rev_latest) * 100
if size_ratio > 5 and size_ratio < 50:
    size_score = 25
elif size_ratio > 1 and size_ratio < 70:
    size_score = 15
else:
    size_score = 5

total_score = growth_score + margin_score + valuation_score + size_score

if total_score >= 70:
    verdict = "PROCEED"
elif total_score >= 45:
    verdict = "CONDITIONAL"
else:
    verdict = "DECLINE"

# print scorecard
print("=== DEAL SCORECARD ===")
print(f"Revenue Growth Score:  {growth_score} / 25")
print(f"EBITDA Margin Score:   {margin_score} / 25")
print(f"Valuation Score:       {valuation_score} / 25")
print(f"Size Compatibility:    {size_score} / 25")
print(f"-----------------------------")
print(f"TOTAL SCORE:           {total_score} / 100")
print(f"VERDICT:               {verdict}")

# ============================================
# CHARTS
# we create a figure with 3 subplots side by side
# think of subplots as 3 separate charts on one page
# ============================================

# fig = the whole page
# axes = the 3 individual charts on that page
# figsize = width and height of the whole figure in inches
fig, axes = plt.subplots(1, 3, figsize=(15, 6))  # 1 row, 3 columns of charts

# give the whole page a title
fig.suptitle("M&A Due Diligence — Microsoft vs EA", fontsize=16, fontweight="bold")

# --- CHART 1: Revenue Comparison ---
# comparing revenue of both companies side by side
companies = ["Microsoft", "EA"]  # labels for x axis
revenues = [
    acquirer_rev_latest / 1_000_000_000,   # Microsoft revenue in billions
    target_rev_latest / 1_000_000_000      # EA revenue in billions
]

# axes[0] means we are drawing on the first chart
# bar() creates a bar chart — companies on x axis, revenues on y axis
bars1 = axes[0].bar(companies, revenues, color=["#0078d4", "#ff6b35"], width=0.5)
axes[0].set_title("Revenue Comparison ($bn)")   # chart title
axes[0].set_ylabel("Revenue ($bn)")             # y axis label

# this loop adds the actual number on top of each bar so its easy to read
for bar, val in zip(bars1, revenues):
    axes[0].text(bar.get_x() + bar.get_width()/2,  # x position = centre of bar
                 bar.get_height() + 1,               # y position = just above bar
                 f"${round(val, 1)}bn",              # the text to show
                 ha="center", fontweight="bold")     # centre aligned, bold

# --- CHART 2: EBITDA Margin Comparison ---
margins = [
    round(acquirer_ebitda_margin, 1),   # Microsoft EBITDA margin
    round(target_ebitda_margin, 1)      # EA EBITDA margin
]

bars2 = axes[1].bar(companies, margins, color=["#0078d4", "#ff6b35"], width=0.5)
axes[1].set_title("EBITDA Margin Comparison (%)")
axes[1].set_ylabel("EBITDA Margin (%)")

# adding a dotted line at 20% to show the "good margin" threshold
# this gives context — anything above this line is considered healthy
axes[1].axhline(y=20, color="green", linestyle="--", alpha=0.7, label="20% threshold")
axes[1].legend()  # shows the legend explaining what the dotted line means

for bar, val in zip(bars2, margins):
    axes[1].text(bar.get_x() + bar.get_width()/2,
                 bar.get_height() + 0.5,
                 f"{val}%",
                 ha="center", fontweight="bold")

# --- CHART 3: Deal Scorecard ---
# horizontal bar chart showing each scoring category
categories = ["Revenue Growth", "EBITDA Margin", "Valuation", "Size Fit"]  # y axis labels
scores = [growth_score, margin_score, valuation_score, size_score]          # actual scores
maximums = [25, 25, 25, 25]                                                  # max possible scores

# barh = horizontal bar chart
# we plot the maximum first in grey so you can see how far each score is from perfect
axes[2].barh(categories, maximums, color="#e0e0e0", height=0.5)             # grey background bars
axes[2].barh(categories, scores, color="#0078d4", height=0.5)               # blue actual score bars
axes[2].set_title(f"Deal Scorecard — {total_score}/100 ({verdict})")
axes[2].set_xlabel("Score")
axes[2].set_xlim(0, 25)  # x axis goes from 0 to 25 (max score per category)

# adding score numbers at the end of each bar
for i, (score, cat) in enumerate(zip(scores, categories)):
    axes[2].text(score + 0.3, i, f"{score}/25",   # position and text
                 va="center", fontweight="bold")   # vertically centred, bold

# tight_layout automatically adjusts spacing so charts dont overlap
plt.tight_layout()

# save the chart as an image file in your project folder
plt.savefig("ma_analysis.png", dpi=150, bbox_inches="tight")  # dpi=150 makes it high resolution
print("\n✅ Chart saved as ma_analysis.png")

# show the chart in a pop up window
plt.show()