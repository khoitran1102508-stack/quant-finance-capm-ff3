# Variable Definitions

| Variable | Definition |
|---|---|
| `date` | Monthly observation date parsed from Kenneth French `YYYYMM` format. |
| `Mkt-RF` | Market excess return, equal to market return minus risk-free rate. |
| `SMB` | Size factor, small-minus-big. |
| `HML` | Value factor, high-minus-low book-to-market. |
| `RF` | Monthly risk-free rate. |
| `S1_BM1` | Smallest size quintile and lowest book-to-market quintile portfolio return. |
| `S5_BM5` | Largest size quintile and highest book-to-market quintile portfolio return. |
| `EXCESS_S*_BM*` | Portfolio return minus `RF`. |
| `alpha` | Regression intercept, interpreted as average unexplained excess return. |
| `market_beta` | Loading on `Mkt-RF`. |
| `SMB_beta` | Loading on `SMB` in the FF3 model. |
| `HML_beta` | Loading on `HML` in the FF3 model. |
| `adjusted_r_squared` | R-squared adjusted for model degrees of freedom. |

Portfolio names use `S1` through `S5` for size groups and `BM1` through `BM5` for book-to-market groups. `S1` is the smallest size group and `BM1` is the lowest book-to-market group.

