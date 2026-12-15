# Data quality and findings

| Check | Sample result |
|---|---|
| Input to output | 419 rows in both, 419 distinct IDs |
| Missing description | 30 June, INR 145 retained as Unknown in Other |
| Refunds | 28 February, -250 and 1 September, -750 |
| Month boundary | 31 August course charge 3,100 stays in August. Refund appears in September |
| Reconciliation | All 12 raw monthly sums match cleaned totals. See monthly.csv |
| Gross to net | 120,721 purchases less 1,000 refunds equals 119,721 net |
| Annual budget | 120,000 with 279 left |

## Interpretation

March exceeded the limit by INR 1,845, August by 3,257 and December by 939. August was the highest month. Removing only the course charge would still leave August INR 157 over budget. Planning separately for courses, travel and electronics would make these months easier to manage. October had the lowest spend at INR 8,704.

September Study has a negative net amount because the refund exceeded the INR 675 spent on books. This is why the pie uses gross purchases and the ledger uses signed amounts. These findings describe synthetic transactions only.

## Acceptance checks on the target computer

Oracle should return zero date errors and 419 rows, with net INR 119,721. Compare each remaining balance with monthly.csv. Power BI should show 3 over-budget months with the slicer cleared and INR -3,257 remaining for August. Check the Study drill-down for Course and Books. These are expected results pending desktop testing.
