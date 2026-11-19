# Day 1 Data Quality Summary

## 1. Files loaded

- 01_fund_master: 40 rows x 15 cols | nulls: 0 | duplicate rows: 0
- 02_nav_history: 46000 rows x 3 cols | nulls: 0 | duplicate rows: 0
- 03_aum_by_fund_house: 90 rows x 5 cols | nulls: 0 | duplicate rows: 0
- 04_monthly_sip_inflows: 48 rows x 6 cols | nulls: 12 | duplicate rows: 0
- 05_category_inflows: 144 rows x 3 cols | nulls: 0 | duplicate rows: 0
- 06_industry_folio_count: 21 rows x 6 cols | nulls: 0 | duplicate rows: 0
- 07_scheme_performance: 40 rows x 19 cols | nulls: 0 | duplicate rows: 0
- 08_investor_transactions: 32778 rows x 13 cols | nulls: 0 | duplicate rows: 0
- 09_portfolio_holdings: 322 rows x 8 cols | nulls: 0 | duplicate rows: 0
- 10_benchmark_indices: 8050 rows x 3 cols | nulls: 0 | duplicate rows: 0
- nav_118632: 3415 rows x 4 cols | nulls: 0 | duplicate rows: 0
- nav_119018: 3416 rows x 4 cols | nulls: 0 | duplicate rows: 0
- nav_119598: 3425 rows x 4 cols | nulls: 0 | duplicate rows: 0
- nav_120152: 3414 rows x 4 cols | nulls: 0 | duplicate rows: 0
- nav_120465: 3424 rows x 4 cols | nulls: 0 | duplicate rows: 0
- nav_120586: 3415 rows x 4 cols | nulls: 0 | duplicate rows: 0

## 2. Fund master exploration

Columns: ['amfi_code', 'fund_house', 'scheme_name', 'category', 'sub_category', 'plan', 'launch_date', 'benchmark', 'expense_ratio_pct', 'exit_load_pct', 'min_sip_amount', 'min_lumpsum_amount', 'fund_manager', 'risk_category', 'sebi_category_code']


### fund_house: 10 unique values
fund_house
SBI Mutual Fund             5
HDFC Mutual Fund            5
ICICI Prudential MF         5
Nippon India MF             5
Kotak Mahindra MF           4
Axis Mutual Fund            4
Aditya Birla Sun Life MF    3
UTI Mutual Fund             3
Mirae Asset MF              3
DSP Mutual Fund             3

### category: 2 unique values
category
Equity    34
Debt       6

### sub_category: 12 unique values
sub_category
Large Cap          14
Mid Cap             7
Small Cap           6
Liquid              3
Gilt                2
Flexi Cap           2
Short Duration      1
Value               1
Index/ETF           1
Index               1
Large & Mid Cap     1
ELSS                1

### plan: 2 unique values
plan
Regular    32
Direct      8

### benchmark: 10 unique values
benchmark
NIFTY 100 TRI                   14
BSE 250 SmallCap TRI             6
NIFTY Midcap 150 TRI             6
NIFTY 500 TRI                    4
CRISIL Liquid Fund AI Index      3
CRISIL Dynamic Gilt Index        2
NIFTY 50 TRI                     2
CRISIL Short Term Bond Index     1
NIFTY Midcap 50 TRI              1
NIFTY Large Midcap 250 TRI       1

### exit_load_pct: 3 unique values
exit_load_pct
1.0    32
0.0     7
0.5     1

### min_sip_amount: 1 unique values
min_sip_amount
500    40

### min_lumpsum_amount: 3 unique values
min_lumpsum_amount
1000    36
5000     3
100      1

### risk_category: 5 unique values
risk_category
Moderate           16
High                8
Very High           6
Low                 6
Moderately High     4

### sebi_category_code: 9 unique values
sebi_category_code
EC01    14
EC02     7
EC03     6
DC02     3
DC01     3
EC04     3
EI01     2
EC06     1
EC05     1

### Text consistency checks
- No whitespace or casing issues found in text columns.

### AMFI scheme code structure (master)
- Total rows: 40 | unique codes: 40 | duplicates: 0
- Nulls: 0 | original dtype: int64
- Code length distribution: {6: 40}
- Non-numeric codes: 0 []
- Numeric range: 100016 to 149324
- Names containing 'Direct': 7 | 'Regular': 32 | 'Growth': 39 | 'IDCW/Dividend': 0

## 3. AMFI code validation

- Unique codes in fund_master: 40
- Unique codes in nav_history: 40
- Master codes MISSING from nav_history: 0
- NAV codes NOT in fund_master (orphans): 0
- Result: PASS, every master code exists in nav_history

## 4. NAV history quality

Columns: ['amfi_code', 'date', 'nav']
- Date column 'date': unparseable dates = 0 | range 2022-01-03 to 2026-05-29
- Duplicate (code, date) pairs: 0
- NAV column 'nav': non-numeric/null = 0 | zero or negative = 0 | min 26.1366 | max 4268.5497
- Rows per scheme: min 1150 | median 1150 | max 1150
- Schemes with fewer than 250 rows (<~1 year): 0

## 5. Live API fetch results

- 118632 | API: Nippon India Large Cap Fund - Direct Plan - Growth Option | 3415 rows | 2013-01-02 to 2026-11-18 | CSV name for same code: Nippon India Large Cap Fund - Regular - Growth
- 119018 | API: HDFC Large Cap Fund - Direct Plan - Growth Option | 3416 rows | 2013-01-01 to 2026-11-18 | CSV name for same code: not in CSV
- 119598 | API: SBI Large Cap Fund - Direct Plan - Growth | 3425 rows | 2013-01-02 to 2026-11-18 | CSV name for same code: SBI Small Cap Fund - Regular Plan - Growth
- 120152 | API: Kotak Large Cap Fund - Direct Plan - Growth | 3414 rows | 2013-01-02 to 2026-11-18 | CSV name for same code: not in CSV
- 120465 | API: Axis Large Cap Fund - Direct Plan - Growth Option | 3424 rows | 2013-01-02 to 2026-11-18 | CSV name for same code: not in CSV
- 120586 | API: ICICI Prudential Large Cap Fund (erstwhile Bluechip Fund) - Direct Plan - Growth | 3415 rows | 2013-01-02 to 2026-11-18 | CSV name for same code: not in CSV

## 5b. Cross-file checks

- investor_transactions: 40 unique codes | not in fund_master: 0 []
- portfolio_holdings: 34 unique codes | not in fund_master: 0 []
- scheme_performance: 40 unique codes | not in fund_master: 0 []
- Holdings: 34 funds | weight sum per fund: min 99.98, max 100.02
- Plan vs scheme_name mismatches: 1
 amfi_code                    scheme_name   plan
    118635 Nippon India ETF Nifty 50 BeES Direct

## 6. Open issues for Day 2

- API scheme codes in the brief did not match real funds; corrected via mfapi search (Bluechip/Top 100 renamed to Large Cap).
- CSV amfi_code values collide with real AMFI codes for different funds (e.g. 119598, 119551), so CSV and API data must not be joined by code.
- sub_category has both 'Index' and 'Index/ETF'; standardise.
- Fund house names are inconsistent across files (e.g. 'ICICI Prudential MF' vs 'HDFC Mutual Fund'); standardise.
- All date columns are read as strings; convert to datetime in Day 2.
- Plan column vs scheme_name mismatch (see section 5b).
- Portfolio holdings prices and weights look synthetic or inconsistent; verify before analysis.
- yoy_growth_pct is null for the first 12 months by design.