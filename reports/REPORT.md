# Corporate Credit Spreads and Macro Stress Testing

**Scope.** This report estimates how US corporate credit spreads respond to unemployment, derives stress scenarios for a two-point rise in unemployment, and translates those scenarios into expected loss on a sample portfolio. All data are public. The analysis runs from the monthly panel built in `src/build_monthly_panel.py` and the notebooks in `notebooks/`.

---

## 1. Summary of findings

1. Corporate spreads widen when unemployment rises. The cumulative response over twelve months is 0.099 pp per point of unemployment for Baa spreads after 1980, and 0.150 pp over the full sample.
2. The response is concentrated in lower-grade bonds. Aaa spreads show no statistically detectable response to unemployment, but they widen in every recession in the sample.
3. Recession widening per point of unemployment ranges from 0.121 to 0.710 pp for Baa spreads. The median is 0.386 pp and the largest episode is 2007.
4. Under a two-point unemployment rise, the Baa spread widens by 0.20 pp (mild), 0.77 pp (moderate) and 1.42 pp (severe). The Aaa spread widens by 0.08, 0.32 and 0.41 pp.
5. On a 50% Aaa and 50% Baa portfolio, expected loss per 100 of notional rises from 0.915 at baseline to 1.054, 1.459 and 1.832 across the three scenarios.
6. Spread-implied expected loss is about ten times the expected loss implied by realised Baa default rates. The difference is mainly the credit risk premium.
7. The upper tail of 12-month spread changes is about twice the median response. The two-point 95th percentile is 0.59 pp, which lies below the episode-based severe scenario of 1.42 pp, so the severe case describes a rare outcome.
8. The Baa spread predicts recessions starting within twelve months. Out of sample, the spread alone achieves an AUC of 0.71 on data from 1990 onward.
9. Robustness checks show that the moderate scenario is stable, at 0.74 to 0.91 pp. The mild scenario ranges from 0.12 to 0.24 pp, and the severe scenario depends on the 2007 episode, falling to 1.04 pp without it.
10. The simulated 12-month distribution of portfolio expected loss shows that the moderate increase of 0.544 is exceeded in about 41% of recession-conditioned draws, and the severe increase of 0.917 in about 24%. The 95th percentile of recession-conditioned outcomes is an increase of 1.34 pp, above the severe scenario.

---

## 2. Data

All series are retrieved from FRED through its public CSV endpoint. Series identifiers, frequencies and coverage are recorded in `DATA.md`.

**Table 1. Principal series used in the analysis**

| Series | Description | Frequency | Coverage used |
|---|---|---|---|
| AAA | Moody's seasoned Aaa corporate bond yield | Monthly | 1919 to 2026 |
| BAA | Moody's seasoned Baa corporate bond yield | Monthly | 1919 to 2026 |
| GS20 | 20-year Treasury constant maturity yield | Monthly | 1953 to 2025 (bridged from 1987 to 1993) |
| DGS10 | 10-year Treasury constant maturity yield | Daily, averaged to monthly | 1962 to 2026 |
| DGS2 | 2-year Treasury constant maturity yield | Daily, averaged to monthly | 1976 to 2026 |
| UNRATE | Unemployment rate | Monthly | 1948 to 2026 |
| DAAA, DBAA | Moody's Aaa and Baa yields, daily | Daily, averaged to monthly | 1983 and 1986 onward |
| BAMLC0A4CBBB and other ICE BofA series | Option-adjusted spreads by rating band | Daily | Rolling three years on FRED |

The ICE BofA series give five rating bands but only about three years of history. They are used for description and not in the estimation. Moody's series provide the long history needed for the stress test.

**Partial month.** The panel ends in November 2026, the last month with complete unemployment data. December 2026 is excluded.

**Bridge for the GS20 break.** FRED reports no 20-year Treasury yield between January 1987 and September 1993. Within that window the spread is measured against the 10-year Treasury, shifted by the average difference between the two benchmarks in months where both are observed. The offset is −0.291 pp, and 81 months are bridged. The offset is the same for Aaa and Baa because both spreads share the same benchmark gap and overlap months.

---

## 3. Method

**Spread definition.** The main spread is the Moody's yield minus the 20-year Treasury, which matches the maturity of Moody's long-dated benchmark. The 10-year spread is kept as a robustness check.

**Monthly change models (Models A and B).** Model A regresses the monthly change in the Baa spread on the monthly change in unemployment. Model B adds the lagged slope of the yield curve, measured as the 10-year minus 2-year Treasury yield. Standard errors use Newey-West with 12 lags, which corrects for autocorrelation in monthly spread changes.

**Distributed-lag level model.** The Baa spread level is regressed on unemployment at lags 0 to 12 months. The cumulative response is the sum of the lag coefficients, tested with a linear restriction. Standard errors use Newey-West with 24 lags. Because spread levels are highly persistent, the estimates describe average dynamics and are not forecasts.

**Recession episodes.** For each NBER recession, the widening is the difference between the in-recession peak spread and the spread in the month before the recession. Widening per point is that difference divided by the rise in unemployment over the same window. Episodes with an unemployment rise under 0.5 pp are excluded in the Aaa extension because the ratio becomes unstable.

**Tail and early-warning models.** Quantile regression estimates the response of 12-month spread changes to 12-month unemployment changes at several quantiles. A moving-block bootstrap with block length 12 gives the intervals, because 12-month changes overlap. A probit model estimates the probability that a recession starts within twelve months, using Newey-West standard errors with 12 lags for the same reason. Out-of-sample performance is measured by the area under the ROC curve (AUC), with training before 1990 and testing from 1990.

**Stress scenarios.** Three scenarios apply a two-point rise in unemployment:

- *Mild:* the post-1980 cumulative distributed-lag response, scaled to two points. The 95% interval uses the reported standard error.
- *Moderate:* the median widening per point across the recession episodes, scaled to two points.
- *Severe:* the largest widening per point (2007), scaled to two points.

**Expected loss.** Each band is a sample portfolio with exposure at default of 100 per unit of notional. The loss given default is 0.624, Moody's long-run senior unsecured figure. The implied probability of default is the spread divided by LGD. Expected loss is PD × LGD × EAD. Under this mapping expected loss equals the spread times exposure, so the scenario increases do not depend on the LGD chosen.

---

## 4. Results

### 4.1 Monthly changes

**Table 2. Model A: change in the Baa spread on change in unemployment**

| Sample | n | Coefficient | t (HAC) | p-value | R² |
|---|---|---|---|---|---|
| Full, 1953 onward | 881 | 0.047 | 2.35 | 0.019 | 0.014 |
| Pre-1980 | 320 | 0.137 | 3.14 | 0.002 | 0.050 |
| Post-1980 | 561 | 0.036 | 2.62 | 0.009 | 0.010 |

The coefficient is largest before 1980, at 0.137 pp per point of unemployment. It falls to 0.036 after 1980. The fit is weak in every sample, so unemployment changes explain little of the monthly variation in spreads. The full-sample coefficient is sensitive to the 2020 episode, which rises to 0.123 when that episode is excluded (Table 15), so its significance should be read with caution.

**Table 3. Model B: adds the lagged slope (1976 onward, n = 603, R² = 0.021)**

| Variable | Coefficient | t (HAC) | p-value |
|---|---|---|---|
| Change in unemployment | 0.035 | 2.63 | 0.009 |
| Lagged slope (10-year minus 2-year) | −0.020 | −1.87 | 0.061 |

The unemployment effect survives the control for the slope. The lagged slope has the expected sign, but it is not significant at the 5% level. A flatter or inverted curve is associated with wider spreads one month later, but the evidence is weak.

### 4.2 Distributed-lag levels

**Table 4. Cumulative response to a one-point rise in unemployment, twelve-month distributed lag**

| Sample | n | Cumulative response (pp) | Standard error | p-value | R² |
|---|---|---|---|---|---|
| Full, 1954 onward | 871 | 0.150 | 0.037 | < 0.001 | 0.258 |
| Pre-1980 | 321 | 0.142 | 0.073 | 0.051 | 0.278 |
| Post-1980 | 550 | 0.099 | 0.034 | 0.004 | 0.274 |

The same-month coefficient is the largest single term, at 0.297 over the full sample, 0.461 before 1980 and 0.273 after 1980. The lag coefficients beyond the first two months are small and individually insignificant, so the cumulative sum is the quantity to interpret. The R² of about 0.27 to 0.28 reflects the persistence of spread levels rather than a strong structural fit.

**Figure 1** (`reports/figures/spreads_over_time.png`) shows the Aaa and Baa spreads against the 20-year Treasury, with NBER recessions shaded. The 1987 to 1993 window is filled by the bridge described in Section 2.

![Figure 1. Moody's Aaa and Baa spreads over the 20-year Treasury, with NBER recessions shaded](reports/figures/spreads_over_time.png)

**Figure 2** (`reports/figures/unemployment_and_slope.png`) shows the unemployment rate and the 10-year minus 2-year slope over the same period.

![Figure 2. Unemployment rate and 10-year minus 2-year Treasury slope, with NBER recessions shaded](reports/figures/unemployment_and_slope.png)

### 4.3 Recession episodes

**Table 5. Baa spread widening in each recession**

| Recession start | Pre-recession spread (pp) | Peak spread (pp) | Widening (pp) | Unemployment rise (pp) | Widening per point |
|---|---|---|---|---|---|
| 1973-11 | 1.380 | 2.940 | 1.560 | 3.8 | 0.411 |
| 1980-01 | 1.880 | 2.820 | 0.940 | 1.8 | 0.522 |
| 1981-07 | 2.600 | 3.760 | 1.160 | 3.3 | 0.352 |
| 1990-07 | 1.449 | 2.067 | 0.618 | 1.6 | 0.386 |
| 2001-03 | 2.250 | 2.570 | 0.320 | 1.3 | 0.246 |
| 2007-12 | 1.840 | 5.250 | 3.410 | 4.8 | 0.710 |
| 2020-02 | 1.720 | 3.070 | 1.350 | 11.2 | 0.121 |

The 1990 episode uses the bridged spread. Its widening depends on the bridge offset, so the value should be read with that qualification.

The episodes show that widening is not proportional to unemployment. The 2020 recession produced the largest unemployment rise, 11.2 pp, but a relatively small widening per point. The 2007 episode, with a 4.8 pp rise in unemployment, produced the largest widening, 3.41 pp. Financial stress, rather than the unemployment rise itself, appears to drive the largest widening.

The median widening per point is 0.386 and the mean is about 0.39. The distribution is wide, so a single linear coefficient cannot capture crisis behaviour.

### 4.4 Aaa extension

**Table 6. Aaa distributed-lag response to unemployment**

| Sample | n | Cumulative response (pp) | Standard error | p-value |
|---|---|---|---|---|
| Full, 1954 onward | 871 | 0.022 | 0.028 | 0.43 |
| Pre-1980 | 321 | 0.003 | 0.039 | 0.94 |
| Post-1980 | 550 | −0.007 | 0.031 | 0.81 |

No sample shows a significant response. The post-1980 estimate is negative, which is not economically meaningful and reflects noise. The regression therefore cannot be used to size an Aaa scenario directly.

**Table 7. Aaa spread widening in each recession**

| Recession start | Widening (pp) | Unemployment rise (pp) | Widening per point |
|---|---|---|---|
| 1973-11 | 0.600 | 3.8 | 0.158 |
| 1980-01 | 0.190 | 1.8 | 0.106 |
| 1981-07 | 0.600 | 3.3 | 0.182 |
| 1990-07 | 0.195 | 1.6 | 0.122 |
| 2001-03 | 0.210 | 1.3 | 0.162 |
| 2007-12 | 0.990 | 4.8 | 0.206 |
| 2020-02 | 0.910 | 11.2 | 0.081 |

Aaa widening is positive in all seven recessions. The median widening per point is 0.158, roughly 0.41 times the Baa median of 0.386. The Aaa mild scenario is therefore derived by scaling the Baa mild change by this ratio. The episode ratios come from seven recessions and are noisy, so the Aaa scenarios should be read as indicative.

### 4.5 Tail response to unemployment

**Table 12. Quantile regression of 12-month spread change on 12-month unemployment change (sample 1954 to 2026, n = 870)**

| Quantile | Slope (pp per point) | 90% interval | Two-point shock (pp) |
|---|---|---|---|
| 5th | 0.147 | −0.154 to 0.236 | 0.29 |
| 25th | 0.127 | 0.094 to 0.211 | 0.26 |
| Median | 0.136 | 0.100 to 0.264 | 0.27 |
| 90th | 0.271 | 0.176 to 0.374 | 0.54 |
| 95th | 0.294 | 0.200 to 0.358 | 0.59 |

The OLS mean response over the same window is 0.167 pp per point, slightly above the median, which is consistent with a right-skewed distribution of spread changes. The median of 0.136 is close to the full-sample cumulative response of 0.150 pp in Table 4, which supports the central estimate.

The 90th and 95th percentiles are about twice the median. Their intervals overlap with the median interval, so the difference is suggestive rather than established. The two-point 95th percentile of 0.59 pp lies between the mild and moderate Baa scenarios. The episode-based severe scenario of 1.42 pp lies well beyond it, so the severe case describes a rare outcome, and the report presents it on that basis.

The 5th percentile exceeds the 25th, which cannot hold for a well-behaved conditional quantile function. The lower-tail estimates are therefore too imprecise to use.

### 4.6 Early warning

**Table 13. Probit model: recession starting within twelve months (Newey-West standard errors, 12 lags)**

| Model | Variable | Coefficient | z | p-value |
|---|---|---|---|---|
| Spread only, 1953 onward | Baa spread | 0.649 | 3.24 | 0.001 |
| Spread and slope, 1976 onward | Baa spread | 1.233 | 4.94 | < 0.001 |
| Spread and slope, 1976 onward | 10-year minus 2-year slope | −1.040 | −4.40 | < 0.001 |

Both variables carry the expected signs. A wider spread and a flatter slope raise the probability of a recession within the following year. The coefficients remain significant after the correction for overlapping labels.

**Table 14. Discrimination of the probit models (AUC, where 0.5 is no information and 1.0 is perfect)**

| Model | In-sample AUC | Training months | Test months | Out-of-sample AUC | Test base rate | Pseudo R² |
|---|---|---|---|---|---|---|
| Spread only, 1953 onward | 0.686 | 441 | 431 | 0.706 | 0.181 | 0.088 |
| Spread and slope, 1976 onward | 0.860 | 163 | 431 | 0.748 | 0.181 | 0.320 |

An out-of-sample AUC of 0.71 means that a month preceding a recession has a higher spread than a month that does not about 71% of the time. The spread-and-slope model reaches 0.75 out of sample, but it is trained on only 163 months, and its in-sample AUC of 0.86 suggests that the estimate is unstable. The spread-only result rests on more training data and is the more reliable of the two. The test period contains three recessions, so the out-of-sample figures rest on few events.

### 4.7 Robustness

**Table 15. Robustness of the headline inputs (Baa spread unless stated)**

| Variant | Cumulative, full (pp) | Cumulative, post-1980 (pp) | Model A (pp per point) | Median episode ratio | Largest episode ratio | Mild (pp) | Moderate (pp) | Severe (pp) |
|---|---|---|---|---|---|---|---|---|
| Baseline | 0.150 | 0.099 | 0.047 | 0.386 | 0.710 | 0.198 | 0.773 | 1.421 |
| Excluding 2020 episode | 0.165 | 0.118 | 0.123 | 0.398 | 0.710 | 0.236 | 0.797 | 1.421 |
| Excluding bridged window (1987 to 1993) | 0.151 | 0.099 | 0.047 | 0.381 | 0.710 | 0.198 | 0.762 | 1.421 |
| Ten-year benchmark | 0.172 | 0.117 | 0.051 | 0.453 | 0.784 | 0.233 | 0.907 | 1.568 |
| Excluding 2007 episode | 0.150 | 0.099 | 0.047 | 0.369 | 0.522 | 0.198 | 0.738 | 1.044 |
| Six-month lags | 0.164 | 0.121 | 0.047 | 0.386 | 0.710 | 0.242 | 0.773 | 1.421 |
| Eighteen-month lags | 0.149 | 0.098 | 0.047 | 0.386 | 0.710 | 0.196 | 0.773 | 1.421 |
| Sample from 1990 | 0.062 | n/a | 0.047 | 0.386 | 0.710 | 0.123 | 0.773 | 1.421 |

The moderate scenario is the most stable of the three. Across the eight variants, its two-point change ranges from 0.74 to 0.91 pp. The ten-year benchmark gives the highest value, because its median episode ratio is 0.453 rather than 0.386. Excluding the 2007 episode gives the lowest value.

The mild scenario ranges from 0.12 to 0.24 pp. Two choices move it most. Excluding 2020 raises it to 0.24 pp, because the 2020 episode combines a very large unemployment rise with a small spread widening. Starting the sample in 1990 lowers it to 0.12 pp, which suggests that the spread response weakened after the early 1990s. The mild scenario is therefore more uncertain than the central figure of 0.20 pp implies.

The severe scenario depends on a single episode. Without 2007, the largest widening per point falls from 0.710 to 0.522, and the severe change falls from 1.42 to 1.04 pp. The ten-year benchmark gives 1.57 pp. The range of 1.04 to 1.57 pp should be presented as a function of the 2007 episode.

The full-sample monthly coefficient in Model A is sensitive to 2020. Excluding that episode raises it from 0.047 to 0.123 pp per point, and the post-1980 cumulative response rises from 0.099 to 0.118 pp. The bridge has little influence: excluding 1987 to 1993 changes the moderate scenario by about 0.01 pp. Lag length changes the post-1980 response by no more than 0.02 pp.

---

## 5. Stress scenarios

**Table 8. Baa and Aaa scenarios for a two-point unemployment rise**

| Scenario | Baa change (pp) | Baa 95% interval | Baa spread (pp) | Aaa change (pp) | Aaa spread (pp) |
|---|---|---|---|---|---|
| Baseline (30 Nov 2026) | 0.000 | n/a | 1.14 | 0.000 | 0.69 |
| Mild | +0.198 | 0.065 to 0.331 | 1.34 | +0.081 | 0.77 |
| Moderate | +0.773 | n/a | 1.91 | +0.316 | 1.01 |
| Severe | +1.421 | n/a | 2.56 | +0.412 | 1.10 |

The Baa scenarios come from `notebooks/02_stress_test.py`, and the Aaa scenarios come from `notebooks/04_aaa_extension.py`. The moderate and severe rows have no interval because the episode ratios have no standard error in this analysis.

The three scenarios are built from different kinds of evidence. The mild case reflects average behaviour over the post-1980 period. The moderate case reflects a typical recession. The severe case reflects the most damaging episode in the sample, 2007, and Section 4.7 shows that it depends on that episode. Each is a linear extrapolation from history and assumes that spreads respond to unemployment in the same way at the current spread level.

---

## 6. Expected loss

**Table 9. Two-band portfolio expected loss per 100 of notional (50% Aaa, 50% Baa, LGD 0.624)**

| Scenario | Aaa spread (pp) | Baa spread (pp) | Expected loss | Increase over baseline |
|---|---|---|---|---|
| Baseline | 0.690 | 1.140 | 0.915 | n/a |
| Mild | 0.771 | 1.338 | 1.054 | +0.139 |
| Moderate | 1.006 | 1.913 | 1.459 | +0.544 |
| Severe | 1.102 | 2.561 | 1.832 | +0.917 |

**Table 10. Baa-only expected loss and implied default probabilities**

| Scenario | Baa spread (pp) | Implied PD | Expected loss |
|---|---|---|---|
| Baseline | 1.14 | 1.83% | 1.140 |
| Mild | 1.34 | 2.14% | 1.338 |
| Moderate | 1.91 | 3.07% | 1.913 |
| Severe | 2.56 | 4.10% | 2.561 |

The implied PD is the spread divided by LGD. It contains the risk premium, so it overstates the default probability that an investor should expect.

**Table 11. Comparison with realised Baa default rates (LGD 0.624)**

| Default rate source | Annual default rate | Expected loss per 100 | Ratio to spread-implied baseline |
|---|---|---|---|
| Moody's, Baa mean, 1970 to 2006 | 0.18% | 0.112 | 10.1 |
| Moody's, Baa average, 1920 to 2023 (secondary source) | 0.26% | 0.162 | 7.0 |

The spread-implied baseline is about ten times the realised expected loss. The gap reflects the premium investors demand for bearing default risk and for bearing the liquidity and price risk of corporate bonds, not the expected number of defaults. The stress increases measure the change in the spread, so they hold regardless of which default rate is used as the reference.

The LGD of 0.624 comes from Moody's issuer-weighted senior unsecured recovery rate, which the NBER internet appendix reports as one minus the average recovery between 1983 and 2015. Using a different LGD changes the implied PD and the ratio in Table 11, but not the expected-loss increases in Tables 8 and 9.

### 6.1 Simulated loss distribution

The simulation draws 12-month spread changes from history, and it preserves the joint behaviour of the two bands and their residuals. It is run twice: once over all historical windows, and once over windows with an unemployment rise of at least 2 pp.

**Table 16. Portfolio expected loss per 100 of notional, 12-month horizon (baseline 0.915)**

| Sample | Mean | Median | 95th percentile | 99th percentile | Expected shortfall (95%) |
|---|---|---|---|---|---|
| Unconditional | 0.936 | 0.905 | 1.695 | 2.125 | 1.968 |
| Recession-conditioned | 1.333 | 1.125 | 2.255 | 2.975 | 2.655 |

Expressed as increases over the baseline, the recession-conditioned median is 0.21 pp, the 95th percentile is 1.34 pp, and the expected shortfall is 1.74 pp. The unconditional 95th percentile is 0.78 pp.

**Table 17. Probability that the portfolio increase exceeds the scenario increases**

| Sample | Above moderate (+0.544) | Above severe (+0.917) |
|---|---|---|
| Unconditional | 9.8% | 2.9% |
| Recession-conditioned | 40.6% | 24.3% |

The point scenarios and the simulation answer different questions. The scenarios are mean responses with no noise around them. The simulation adds the residual variation in spreads that the regression does not explain, so its outcomes spread out around the scenario values. The moderate increase lies above the median of recession-conditioned outcomes, and the severe increase is exceeded in about a quarter of those outcomes. The severe scenario should therefore be read as a bad recession rather than an extreme case. The extreme tail of recession outcomes lies beyond it, at the 95th percentile.

The tail estimates rest on few independent episodes. The recession-conditioned windows overlap heavily, and they may include unemployment rises from recessions before 1973 that the episode table does not contain, because that table follows the NBER dates used in the scripts. The 95th and 99th percentiles are therefore uncertain, and the linear model is assumed to hold at the high spread levels seen in those windows.

---

## 7. Limitations

- **Index spreads.** The analysis uses index-level Moody's yields. It does not describe the risk of individual issuers, and it does not capture issuer-specific events.
- **Maturity mismatch and the GS20 bridge.** Moody's yields refer to long-dated bonds, and the 20-year Treasury is the closest benchmark. Between 1987 and 1993 the bridge uses a constant offset estimated from other months. If the curve shape changed materially in that window, the bridged values are less precise. The 1990 episode depends on the bridge.
- **Few recessions.** Seven episodes are too few for a precise estimate of crisis behaviour. The severe scenario rests on one episode: without 2007 it falls to 1.04 pp, and the mild scenario falls to 0.12 pp when the sample starts in 1990.
- **Linearity.** The response is estimated with linear models. The 2007 episode suggests that widening accelerates in severe stress, so the linear scenarios may understate a crisis.
- **Weak monthly fit.** The R² in the monthly change models is below 0.05. Unemployment explains little of the month-to-month variation in spreads.
- **Persistence.** Spread levels are highly persistent, so the distributed-lag estimates describe average dynamics and are not forecasts.
- **Portfolio assumptions.** The 50/50 weights between Aaa and Baa are an assumption. The expected-loss mapping treats the spread as a risk-neutral default measure, so it is an upper bound on the default probability.
- **Secondary default-rate source.** The 1920 to 2023 Baa default rate comes from a secondary summary of Moody's 2023 study and should be checked against the original before citation.
- **Early-warning sample.** The probit uses a 12-month horizon and a single recession indicator. Its out-of-sample test covers three recessions, so the AUC values are indicative rather than precise.
- **Tail estimates.** Quantile estimates describe 12-month windows and do not capture the timing of unemployment rises within those windows. The lower-tail estimates are unreliable.
- **Simulation.** The distribution resamples a small number of heavily overlapping historical windows. The linear residual structure and the assumption that the historical relationship holds at the current spread level are both strong, so the percentiles should be read as indicative.
- **Data terms.** Moody's and ICE BofA series are subject to FRED's redistribution terms. The repository stores code and documentation, not the raw series.

---

## 8. Reproducibility

The analysis runs in the following order from the project root:

```
python src/fetch_fred.py
python src/build_monthly_panel.py
python notebooks/01_exploration.py
python notebooks/02_stress_test.py
python notebooks/03_expected_loss.py
python notebooks/04_aaa_extension.py
python notebooks/05_tails_and_early_warning.py
python notebooks/06_robustness.py
python notebooks/07_loss_distribution.py
```

Dependencies are listed in `requirements.txt`. The scripts are written as jupytext-style cell files, so they can run from the command line or be opened in an editor that supports cell markers.

---

## 9. References

1. Moody's Investors Service. *Confidence Intervals for Corporate Default Rates* (special comment). Reports mean one-year default rates by rating, 1970 to 2006. https://www.moodys.com/sites/products/DefaultResearch/2006600000426807.pdf
2. Capital Advisors Group. *Do BBB Corporate Bonds Belong in Treasury Management Portfolios?* Summarises Moody's annual default study (1920 to 2023). https://www.capitaladvisors.com/research/do-bbb-corporate-bonds-belong-in-treasury-management-portfolios-2/
3. Berndt, A., et al. Internet appendix to *Corporate Credit Risk Premia*, NBER working paper 24213. Reports a constant Moody's LGD of 0.624 from issuer-weighted senior unsecured recovery, 1983 to 2015. https://data.nber.org/data-appendix/w24213/internet_appendix_resubmit.pdf
4. Pan, J. Lecture notes on credit risk, MIT Sloan School of Management. Reports average senior unsecured recovery of about 37.4% from 1982 to 2014. https://en.saif.sjtu.edu.cn/junpan/notes/Notes_Credit.pdf
5. Federal Reserve Bank of St. Louis. FRED economic data. Series as listed in `DATA.md`.
6. National Bureau of Economic Research. US business cycle expansion and contraction dates. Used for recession shading.
