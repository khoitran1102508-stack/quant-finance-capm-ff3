# Methodology

The project estimates two linear factor models for each of the 25 size and book-to-market portfolios.

## Excess Returns

Portfolio excess returns are computed as:

```text
portfolio excess return = portfolio return - RF
```

All returns are converted from Kenneth French percentage units into decimal units before modelling.

## CAPM

The CAPM regression uses the market excess return as the only systematic risk factor:

```text
Excess_Return_i,t = alpha_i + beta_MKT_i * Mkt_RF_t + error_i,t
```

The intercept is interpreted as model alpha, or the average return unexplained by the model.

## Fama-French Three-Factor Model

The FF3 regression adds size and value factors:

```text
Excess_Return_i,t = alpha_i + beta_MKT_i * Mkt_RF_t
                    + beta_SMB_i * SMB_t + beta_HML_i * HML_t + error_i,t
```

`SMB` measures small-minus-big size exposure. `HML` measures high-minus-low book-to-market exposure.

## Model Comparison

The project compares models using:

- Adjusted R-squared.
- Absolute alpha magnitude.
- Statistical significance of factor coefficients.
- Portfolio-level improvement in adjusted R-squared.
- Conventional OLS and HC3 robust standard errors.

The interpretation is deliberately descriptive. A better fit in this sample does not prove a universal or causal asset-pricing relationship.

