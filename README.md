# Nassau Candy Distributor — Product Profitability & Margin Analysis

## What is included
- `Nassau Candy Distributor.csv` — your supplied dataset (10,194 rows; 18 columns).
- `analysis.py` — cleaning, KPI calculations, product/division summaries, Pareto output, monthly trends, data-quality checks and PNG charts.
- `app.py` — interactive Streamlit dashboard with date, division, product and minimum-margin filters.
- `requirements.txt` — Python dependencies.
- `outputs/` — generated after running `analysis.py`.

## 1. Install
1. Install Python 3.10 or newer from https://www.python.org/downloads/
2. During Windows installation, tick **Add Python to PATH**.
3. Extract this project ZIP to a folder, for example `Desktop/nassau_candy_project`.
4. Open that folder in VS Code. Install the VS Code Python extension.

## 2. Open terminal in the project folder
In VS Code choose Terminal → New Terminal. Confirm the terminal is in the folder containing `app.py`.

## 3. Create and activate virtual environment
Windows PowerShell:
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```
If activation is blocked, use Command Prompt:
```bat
py -m venv .venv
.venv\Scripts\activate.bat
```
macOS/Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 4. Install libraries
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 5. Run the analysis first
```bash
python analysis.py
```
It creates `outputs/` containing:
- `cleaned_nassau_data.csv`
- `product_profitability.csv`
- `division_performance.csv`
- `pareto_analysis.csv`
- `monthly_trends.csv`
- `kpis.json`
- `data_quality.json`
- charts in `outputs/charts/`

## 6. Launch the dashboard
```bash
streamlit run app.py
```
A browser tab opens automatically. If not, copy the Local URL shown in the terminal (usually http://localhost:8501).

## 7. Suggested project presentation
1. Business problem and objective
2. Dataset overview and field descriptions
3. Data cleaning and validation
4. KPI definitions (Sales, Gross Profit, Gross Margin, Profit per Unit)
5. Product-level findings
6. Division-level findings
7. Pareto analysis
8. Dashboard screenshots
9. Recommendations and limitations
10. Conclusion

## Metric definitions
- Gross Margin (%) = Gross Profit / Sales × 100
- Profit per Unit = Gross Profit / Units
- Revenue Contribution (%) = Product Sales / Total Sales × 100
- Profit Contribution (%) = Product Gross Profit / Total Gross Profit × 100
- Shipping Days = Ship Date − Order Date

## Important data-quality caution
The uploaded CSV has 10,194 records and 18 columns. Dates were parsed day-first because values appear as `03-01-2024`. In the supplied file, Order Dates range from 2024-01-02 to 2025-12-31, while Ship Dates range from 2026-06-30 to 2030-06-28. This yields unusually long apparent shipping intervals (median 1,274 days). Do not present shipping efficiency or delivery-delay conclusions as valid until the source dates are verified with the dataset provider.

The supplied data contains no missing values in the initial inspection, no exact duplicate rows, and Gross Profit reconciles to Sales minus Cost within floating-point rounding. Keep the source file unchanged; all derived files are written to `outputs/`.
