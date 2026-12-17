# Project Report: Product Line Profitability & Margin Performance Analysis
## Nassau Candy Distributor

### 1. Objective
Analyze the supplied order-level dataset to identify revenue-generating products, profit-driving products, product margins, division performance and profit concentration. Provide an interactive dashboard to support product portfolio and pricing decisions.

### 2. Dataset overview
Initial inspection of the supplied CSV found 10,194 records and 18 columns. The fields include order and shipment dates, shipping mode, customer and geography fields, division, product identifiers and names, sales, units, gross profit and cost.

### 3. Data validation
- Initial rows: 10,194
- Exact duplicate rows: 0
- Missing values in the initial file: 0 across the inspected columns
- Gross Profit = Sales − Cost: reconciles within floating-point rounding
- Numeric sales, unit, profit and cost fields have no negative values in the initial inspection.

**Important limitation:** Order Date values span 2024-01-02 through 2025-12-31, while Ship Date values span 2026-06-30 through 2030-06-28. The resulting median apparent shipping interval is 1,274 days. Verify the source date fields before making logistics or delivery-efficiency claims.

### 4. KPI snapshot
Based on the uploaded file before interactive filtering:
- Total Sales: $141,783.63
- Total Gross Profit: $93,442.80
- Total Cost: $48,340.83
- Total Units: 38,654
- Overall Gross Margin: 65.91%
- Distinct products: 15
- Divisions: 3
- Distinct orders: 8,549

### 5. Analysis methods
- Product profitability: aggregate Sales, Cost, Units and Gross Profit by product.
- Gross Margin: Gross Profit / Sales × 100.
- Profit per Unit: Gross Profit / Units.
- Division performance: aggregate financial metrics by division.
- Pareto analysis: rank products by gross profit and calculate cumulative profit contribution.
- Monthly trend: aggregate Sales and Gross Profit by Order Date month.
- Cost/margin diagnostics: inspect the relationship between Sales and Gross Margin.

### 6. Initial division summary
| Division | Sales | Gross Profit | Cost | Units |
|---|---:|---:|---:|---:|
| Chocolate | $131,692.90 | $88,824.62 | $42,868.28 | 37,275 |
| Other | $9,663.25 | $4,333.45 | $5,329.80 | 1,242 |
| Sugar | $427.48 | $284.73 | $142.75 | 137 |

### 7. Recommendations to validate with management
1. Review products with strong sales but comparatively weak gross margin before increasing promotions.
2. Protect availability and pricing discipline for products contributing a large share of gross profit.
3. Investigate the Other division because its aggregate gross profit is below its cost in this dataset; confirm whether all cost and profit definitions are consistent.
4. Review low-volume products for assortment and sourcing decisions rather than discontinuing solely on one metric.
5. Verify date fields before any shipping or logistics recommendations.

### 8. Deliverables
The project includes a reproducible Python analysis script, CSV output tables, chart images, data-quality JSON, and a Streamlit dashboard.

### 9. Conclusion
The dataset supports product and division profitability analysis. The initial figures show that Chocolate dominates sales and gross profit contribution. The Other division has aggregate costs greater than gross profit, which warrants a closer product-level review. The date inconsistency is a significant limitation and must be resolved before logistics conclusions are made.
