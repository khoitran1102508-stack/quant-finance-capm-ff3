# A Reproducible Comparison of CAPM and the Fama-French Three-Factor Model

Author: Tran Hoang Khoi  
Independent Research Project  
Project initiated: 4 June 2026

## Abstract

This paper presents a reproducible empirical comparison between the Capital Asset Pricing Model (CAPM) and the Fama-French three-factor model. Using monthly factor returns and 25 size and book-to-market portfolio returns from the Kenneth French Data Library, the project estimates portfolio-level OLS regressions and compares model fit, alpha magnitudes, and factor significance. The central research question is whether the addition of size and value factors improves the explanation of portfolio excess returns relative to the market factor alone. Generated results show an average adjusted R-squared of 0.7678 for CAPM and 0.9073 for the three-factor model. The purpose of the project is not to prove that one model is universally correct, but to demonstrate transparent empirical asset-pricing research using public data, reproducible code, and cautious statistical interpretation.

## 1. Introduction

Asset-pricing models are used to explain why some assets or portfolios earn higher returns than others. In empirical finance, such models are often evaluated by asking whether observed excess returns can be explained by exposure to systematic risk factors. A model that explains returns well should leave smaller pricing errors, or alphas, and should provide economically interpretable factor exposures.

The Capital Asset Pricing Model (CAPM) is one of the foundational models in modern finance. It links expected excess returns to market risk, summarised by a portfolio's beta with respect to the market excess return. CAPM is attractive because it is parsimonious and theoretically clear: investors should be compensated for bearing systematic market risk rather than idiosyncratic risk. In empirical work, however, a single market factor often leaves systematic patterns in average returns unexplained.

The Fama-French three-factor model extends the CAPM by adding two empirically motivated factors: SMB, which captures the return difference between small and large firms, and HML, which captures the return difference between high and low book-to-market firms. The model is not a complete theory of expected returns, but it is a widely used benchmark in empirical asset pricing because it often captures patterns that CAPM leaves in residual returns.

This project asks a focused research question: does the Fama-French three-factor model explain portfolio excess returns better than CAPM for the 25 portfolios formed on size and book-to-market? The empirical design is deliberately transparent. The project downloads raw data from the Kenneth French Data Library, parses the monthly sections, converts returns from percentages to decimals, computes excess returns, estimates both models for each portfolio, and generates all results from code.

The contribution of the project is practical rather than theoretical. It demonstrates a complete research workflow: public data, documented processing, model estimation, robust standard error output, reproducible tables and figures, and an academic write-up that avoids manual insertion of unverified results.

## 2. Literature Background

Sharpe (1964) and Lintner (1965) developed core elements of the CAPM, which relates expected excess returns to systematic market risk. In its empirical regression form, CAPM estimates the sensitivity of a portfolio's excess return to the market excess return. The intercept, or alpha, is commonly interpreted as the average excess return not explained by market beta.

Fama and French (1993) proposed a three-factor model for stock and bond returns. For equities, their model includes the market excess return, a size factor, and a book-to-market factor. The size factor, SMB, is designed to capture the historical tendency for small-cap stocks to have different returns from large-cap stocks. The value factor, HML, is designed to capture the historical return difference between high book-to-market and low book-to-market stocks.

The three-factor model is often evaluated by comparing its explanatory power with CAPM. A higher adjusted R-squared suggests that the additional factors explain more time-series variation in portfolio excess returns after accounting for additional regressors. Smaller alpha magnitudes may indicate smaller pricing errors within the model. Significant SMB and HML coefficients suggest that the portfolios have exposure to size and value factors beyond market beta.

This project follows that empirical tradition but keeps the interpretation bounded. A better in-sample fit does not prove that the Fama-French model is universally superior. It also does not prove that size and value effects are causal mechanisms. Instead, the project evaluates whether the three-factor specification provides additional descriptive power for a standard set of U.S. test portfolios.

## 3. Data

The project uses monthly data from the Kenneth French Data Library. The factor dataset contains the market excess return (`Mkt-RF`), the size factor (`SMB`), the value factor (`HML`), and the risk-free rate (`RF`). The test asset dataset contains returns for 25 portfolios formed at the intersections of five size groups and five book-to-market groups.

The cleaned sample period runs from 1926-07-01 to 2026-02-01. The raw files are saved exactly as downloaded in `data/raw/`. The processed files are saved in `data/processed/` as:

- `factors_monthly.csv`
- `portfolio_returns_monthly.csv`
- `clean_monthly_data.csv`

Returns in the Kenneth French files are reported in percentages. The cleaning script converts all returns to decimal units before analysis. Portfolio excess returns are computed as portfolio returns minus the risk-free rate:

```text
Excess_Return_i,t = Portfolio_Return_i,t - RF_t
```

The 25 portfolios are renamed using a consistent convention. `S1_BM1` refers to the smallest size group and the lowest book-to-market group. `S5_BM5` refers to the largest size group and the highest book-to-market group.

## 4. Methodology

For each of the 25 portfolios, the project estimates two time-series regressions using ordinary least squares.

The CAPM specification is:

```text
Excess_Return_i,t = alpha_i + beta_MKT_i * Mkt_RF_t + error_i,t
```

The Fama-French three-factor specification is:

```text
Excess_Return_i,t = alpha_i + beta_MKT_i * Mkt_RF_t
                    + beta_SMB_i * SMB_t
                    + beta_HML_i * HML_t
                    + error_i,t
```

The main hypotheses are:

H1: The Fama-French three-factor model explains a larger proportion of variation in portfolio excess returns than CAPM.

H2: SMB and HML provide additional explanatory power beyond the market factor.

H3: Alpha estimates are smaller under the Fama-French three-factor model than under CAPM.

The primary model comparison statistic is adjusted R-squared. Adjusted R-squared is used rather than raw R-squared because the Fama-French model includes more regressors than CAPM. The project also compares absolute alpha estimates and summarises the statistical significance of factor coefficients. In addition to conventional OLS standard errors, the pipeline produces HC3 heteroskedasticity-robust standard errors as a robustness check.

## 5. Results

All numerical findings in this section are generated by the project pipeline and read from output files. The headline generated results are also saved in `paper/generated_results.md` and `paper/results_values.json`.

### 5.1 Model Fit

The average adjusted R-squared for CAPM is 0.7678. The average adjusted R-squared for the Fama-French three-factor model is 0.9073. The average portfolio-level improvement in adjusted R-squared from CAPM to FF3 is 0.1395.

The number and percentage of portfolios for which FF3 improves adjusted R-squared is 25 of 25 (100.0%). This comparison is reported in `results/tables/model_comparison_adjusted_r2.csv` and visualised in `results/figures/average_adjusted_r2_capm_vs_ff3.png`, `results/figures/adjusted_r2_improvement_by_portfolio.png`, and `results/figures/adjusted_r2_scatter_capm_vs_ff3.png`.

The best portfolio-level improvement is S1_BM5 (0.3063). The weakest portfolio-level improvement is S5_BM2 (0.0117). These portfolio-level differences show whether the benefit of adding SMB and HML is broad across all test assets or concentrated in specific size and value groups.

### 5.2 Alpha Comparison

The mean absolute alpha under CAPM is 0.0015. The mean absolute alpha under the Fama-French three-factor model is 0.0011. The alpha comparison table is saved in `results/tables/alpha_comparison.csv`, and the corresponding figure is saved in `results/figures/alpha_comparison_by_model.png`.

Alpha should be interpreted carefully. A smaller alpha magnitude under FF3 suggests that the model leaves smaller average unexplained returns in this sample. It does not imply that the model eliminates all pricing errors or that the model is structurally true.

### 5.3 Factor Significance

The number and percentage of portfolios with statistically significant SMB coefficients at the 5 percent level is 25 of 25 (100.0%). The corresponding result for HML is 25 of 25 (100.0%). The factor significance summary is saved in `results/tables/factor_significance_summary.csv`.

The factor loading heatmap in `results/figures/ff3_factor_loading_heatmap.png` shows how market, size, and value loadings vary across the 25 portfolios. Since the test assets are sorted on size and book-to-market, the pattern of SMB and HML loadings is economically meaningful: portfolios formed on small firms should generally have different size-factor exposures from portfolios formed on large firms, and high book-to-market portfolios should generally differ from low book-to-market portfolios in value-factor exposure.

## 6. Discussion

The empirical comparison is designed to evaluate whether additional factors improve the time-series explanation of portfolio excess returns. If FF3 produces higher adjusted R-squared and smaller absolute alphas across many portfolios, this would be consistent with the view that size and value factors capture return variation not explained by market beta alone.

The interpretation should remain modest. A higher adjusted R-squared is evidence of improved in-sample explanatory power, not proof of universal model superiority. Factor models can describe common variation in returns without fully explaining the underlying economic mechanisms. The results may also depend on sample period, portfolio construction, and estimation choices.

Portfolio-level heterogeneity is important. Because the test assets are sorted on size and book-to-market, the gains from FF3 may be larger in portfolios whose returns have stronger size or value exposures. A model can improve average fit while offering only limited improvement for some individual portfolios. This is why the project reports both average fit and portfolio-level improvement.

The project also connects to the distinction between statistical and economic significance. SMB and HML coefficients may be statistically significant for many portfolios, but their economic interpretation depends on the size and direction of loadings, the construction of the factors, and whether the exposures correspond to plausible sources of systematic risk or persistent empirical patterns.

## 7. Robustness and Sensitivity Checks

The pipeline generates HC3 heteroskedasticity-robust standard error results in `results/model_outputs/model_results_robust.csv`. A robust factor significance summary is saved in `results/tables/robustness/robust_factor_significance_summary.csv`. These outputs help assess whether inference about factor coefficients is sensitive to heteroskedasticity in regression residuals.

The current implementation does not fully estimate separate early-period and later-period subsample models. Subperiod analysis is a natural extension because factor exposures and model fit may vary across market regimes. Additional future extensions include rolling regressions, international test assets, five-factor model comparisons, and formal tests of whether alpha reductions are statistically meaningful across portfolios.

## 8. Limitations

This project has several important limitations.

First, the analysis uses historical U.S. portfolio returns. Results may not generalise to non-U.S. markets, individual securities, future periods, or investable strategies after costs.

Second, the models are estimated using OLS on monthly returns. Financial returns can exhibit heteroskedasticity, non-normal residuals, and time-varying exposures. Robust standard errors address one part of this issue but do not make the model structurally complete.

Third, factor models are descriptive empirical tools. They do not by themselves prove causal mechanisms. A significant HML loading, for example, indicates exposure to a value factor as constructed in the data, but it does not prove why the value premium exists.

Fourth, the analysis does not incorporate transaction costs, liquidity constraints, taxes, short-sale constraints, or portfolio turnover. These issues matter for investment implementation but are outside the scope of this research design.

Finally, the project compares CAPM and FF3 only. Other models, including momentum, profitability, investment, and conditional factor models, may explain additional variation in returns.

## 9. Conclusion

This project provides a transparent empirical comparison between CAPM and the Fama-French three-factor model using public data and reproducible Python code. The workflow emphasises careful data handling, explicit model specification, generated numerical results, and cautious interpretation.

The main research value is not a claim that one model is definitively true. Instead, the project shows how to evaluate asset-pricing models empirically: define test assets, compute excess returns, estimate factor regressions, compare model fit and pricing errors, assess factor significance, and document limitations. This makes the project suitable as a research portfolio piece for demonstrating quantitative finance ability and disciplined empirical reasoning.

## References

Fama, E. F., and French, K. R. (1992). The cross-section of expected stock returns. *The Journal of Finance*, 47(2), 427-465.

Fama, E. F., and French, K. R. (1993). Common risk factors in the returns on stocks and bonds. *Journal of Financial Economics*, 33(1), 3-56.

French, K. R. Kenneth French Data Library. https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html

Lintner, J. (1965). The valuation of risk assets and the selection of risky investments in stock portfolios and capital budgets. *The Review of Economics and Statistics*, 47(1), 13-37.

Sharpe, W. F. (1964). Capital asset prices: A theory of market equilibrium under conditions of risk. *The Journal of Finance*, 19(3), 425-442.

## Appendix

The full pipeline is run with:

```bash
python scripts/08_run_full_pipeline.py
```

Automated tests are run with:

```bash
pytest
```

The generated outputs are stored under `results/`, and the cleaned data are stored under `data/processed/`.

