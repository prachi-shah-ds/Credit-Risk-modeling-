# Concepts Behind the Project

This guide explains every concept used in the project, from first principles to the analysis. It assumes no prior knowledge of finance, econometrics or statistics. Each section states what the concept is, why it is needed, and how it is applied here. Terms are defined where they first appear, and a glossary at the end collects them.

---

## 1. The question the project answers

The project asks three linked questions:

1. How do corporate bond spreads respond to changes in unemployment?
2. How large a widening should a downturn scenario assume?
3. What does that widening mean for expected loss on a portfolio of bonds?

Each question depends on the one before it. Spreads must be measured first, then their sensitivity to the economy must be estimated, then scenarios must be built from that estimate, and finally the scenarios must be converted into money. The project follows this order.

---

## 2. Bonds, yields and spreads

**Bond.** A bond is a loan. An investor pays a price today, receives regular interest payments (coupons), and receives the principal back at maturity. A corporation or government issues bonds to borrow.

**Yield.** The yield is the annual return an investor earns if they buy the bond at its current price and hold it to maturity. When prices fall, yields rise, and the reverse holds. Yields are the quantity the project works with, because they are comparable across bonds.

**Maturity.** The date on which the principal is repaid. A 20-year bond matures in 20 years. Maturity matters because longer bonds are more sensitive to changes in interest rates and to changes in the economy.

**Treasury security.** A bond issued by the US government. Treasury yields are treated as the risk-free benchmark, because the US government has never defaulted on its borrowing in nominal terms.

**Credit spread.** The extra yield a corporate bond pays above a Treasury bond of the same maturity:

    spread = corporate yield − Treasury yield

The spread is the price the market charges for bearing risks that the Treasury does not carry. It is the central quantity of the project.

**Why the spread compensates for more than default.** A spread has three parts:

- **Expected default loss.** The average loss from bonds that fail to pay in full.
- **Risk premium.** Extra compensation for bearing the uncertainty of losses, which investors dislike.
- **Liquidity premium.** Extra compensation for the difficulty of selling a corporate bond quickly at a fair price.

This decomposition matters for the expected-loss analysis in Section 7, because it explains why the spread is much larger than the expected default loss.

**Benchmark maturity.** A spread compares bonds of similar maturity. The project uses the 20-year Treasury for Moody's yields, because Moody's long-term yields refer to bonds of about twenty years. Using a 10-year Treasury instead changes the level of the spread, which is why the project checks the 10-year version as a robustness test.

---

## 3. Credit ratings

**Credit rating.** An opinion, issued by an agency such as Moody's, on the probability that a borrower will default. Ratings run from Aaa (the highest) to C (the lowest).

**Investment grade and speculative grade.** Bonds rated Baa or higher are investment grade, and bonds rated Ba or lower are speculative grade (also called high yield). The boundary between Baa and Ba is important because many investors, such as pension funds, are restricted to investment-grade bonds.

**Why the project uses Aaa and Baa.** Moody's publishes yields for Aaa and Baa bonds back to 1919. These are the only rating bands with a long enough history to estimate sensitivities across several recessions. The ICE BofA index covers five rating bands but only about three years on FRED, so it serves as a recent check.

**Rating migration.** Ratings change over time. A bond rated Baa may be upgraded to A or downgraded to Ba. Migration is not used directly in this project, but it is the reason default rates depend on the rating and on the phase of the economic cycle.

---

## 4. Credit risk: the three quantities

Credit risk analysis describes a loss from default using three quantities.

**Probability of default (PD).** The chance that a borrower fails to pay over a given horizon, usually one year. A PD of 0.2% means that about two bonds in a thousand default in a year.

**Loss given default (LGD).** The fraction of the exposure lost if default occurs. An LGD of 0.624 means that, on average, the investor recovers 37.6 cents per dollar of exposure after default. Recovery is the complement, 1 − LGD.

**Exposure at default (EAD).** The amount owed at the time of default. In this project EAD is 100 per unit of notional, which is a convention that makes the results comparable across portfolios.

**Expected loss (EL).** The average loss over the horizon:

    EL = PD × LGD × EAD

Expected loss is the cost a lender should expect to bear through defaults, before any premium. The project computes expected loss in two ways, and their contrast is one of its main results (Section 7).

**Unexpected loss.** The variation of losses around the expected value. It is the reason lenders hold capital. This project measures it through percentiles and expected shortfall rather than through a capital formula.

---

## 5. Macroeconomics: why spreads should move with the economy

**Business cycle.** The economy alternates between expansion and contraction. The official dating of US recessions, by the National Bureau of Economic Research (NBER), defines the peak and trough months used to shade recessions in the figures and to define the episodes in Section 4.3 of the report.

**Unemployment.** The share of the labour force that is actively seeking work and not employed. It rises during recessions and falls during expansions. It is used as the main macroeconomic measure in this project because it is available monthly back to 1948, and because it responds quickly to changes in business conditions.

**Why spreads should respond to unemployment.** Three channels connect the labour market to corporate borrowing costs:

- **Default channel.** Rising unemployment reduces household and business incomes, so more firms fail to meet their debt payments. Higher expected defaults raise the expected-loss component of the spread.
- **Risk appetite channel.** When losses are visible, investors demand more compensation for holding risky assets. The risk premium rises even if the expected default loss has not yet changed.
- **Liquidity channel.** In downturns, dealers hold fewer bonds and selling becomes harder. The liquidity premium rises.

The project does not separate these channels. It measures their combined effect on the spread. This is a limitation, and Section 7 explains why it matters.

**The yield curve.** The yield curve plots Treasury yields against maturity. Its slope is often measured as the difference between the 10-year and 2-year yields.

**Inversion and recessions.** When short-term yields exceed long-term yields, the curve is inverted. Inversions have preceded many US recessions. The usual explanation is that markets expect short-term rates to fall during a downturn, which pulls long-term yields below short-term yields. The slope enters the models in Sections 4.1 and 4.6 as a second predictor.

**Expectations and term premia.** Long-term yields equal the average of expected future short-term yields, plus a term premium for holding long bonds. This decomposition explains why the slope carries information about expected future interest rates and economic conditions.

---

## 6. Time series concepts

A time series is a sequence of observations ordered in time. Most of the project's data are time series, and their properties determine which statistical methods are valid.

**Frequency.** The interval between observations. The daily Treasury and ICE series are converted to monthly averages. The Moody's and unemployment series are monthly. Monthly data reduce noise and align the series on a common calendar.

**Month-end alignment.** Each monthly observation is dated at the last day of the month. This convention makes the daily and monthly series comparable. A month is kept only if it is complete. The panel ends in November 2026, because unemployment for December is not yet available.

**Missing values.** FRED records missing observations as a full stop. The project removes these rather than filling them, so that estimates use observed data only. Dropping observations can change the sample, and the report states the sample size for each estimate.

**Levels and changes.** A level is the value of a series at a point in time, such as the spread of 1.14 pp. A change is the difference from an earlier value. Changes are used to remove slow-moving trends, but they can also remove information about the level of a relationship. The project uses both, and their results differ, which is discussed in Section 4.1 of the report.

**Persistence.** A persistent series changes slowly, so the current value depends strongly on recent values. Spreads are highly persistent. Persistence matters because a regression of levels on levels can produce misleading significance, a problem known as spurious regression. Changes are less persistent, so the project uses changes for the monthly models and levels with distributed lags for the cumulative response.

**Autocorrelation.** The correlation of a series with its own past. Monthly spread changes show autocorrelation, and so do 12-month changes, because consecutive 12-month windows share eleven months of data. Autocorrelation makes ordinary standard errors too small, which is why the project uses HAC standard errors (Section 7).

**Overlapping windows.** A 12-month change computed every month uses the same underlying data in consecutive observations. Consecutive windows overlap heavily. The sample therefore contains far fewer independent observations than its size suggests. This fact drives the choice of block bootstrap in the tail analysis and the caution applied to the simulation.

**Stationarity.** A series is stationary if its mean and variance do not drift over time. Many economic series are not stationary in levels. The project tests the robustness of its results to the sample period, because a relationship estimated over 1954 to 2026 may not hold equally across that span.

---

## 7. Statistical estimation

### 7.1 Ordinary least squares (OLS)

**Regression.** A regression describes how the average of one variable (the dependent variable, here the spread) changes with another (the independent variable, here unemployment). OLS chooses the line that minimises the sum of squared differences between the actual values and the line.

**Coefficient.** The slope of the line. A coefficient of 0.137 means that, on average, a one-point rise in unemployment is associated with a 0.137 pp rise in the spread in the same month.

**Intercept.** The predicted value when the independent variable equals zero. It is reported but not interpreted in the project, because a zero change in unemployment is not an event of interest.

**R-squared.** The share of the variation in the dependent variable explained by the model. An R² of 0.014 means that unemployment changes explain about 1.4% of monthly variation in spread changes. Low R² does not invalidate a coefficient, but it does limit prediction.

**Assumptions.** OLS gives unbiased estimates under several assumptions, including a linear relationship, no omitted variables correlated with the regressor, and errors that are independent and have constant variance. The project relaxes the independence assumption through HAC standard errors, and it tests linearity through quantile regression and the probit.

### 7.2 Standard errors and inference

**Standard error.** The estimated standard deviation of a coefficient across repeated samples. It measures how precisely the coefficient is estimated.

**t-statistic.** The coefficient divided by its standard error. A large absolute value indicates that the coefficient is unlikely to be zero.

**p-value.** The probability, under the assumption of no effect, of observing a t-statistic at least as large as the one found. A p-value of 0.019 means that a coefficient this large would arise by chance about 2% of the time if the true effect were zero.

**Confidence interval.** A range that, under repeated sampling, would contain the true coefficient in a stated share of cases. A 90% interval for the mild scenario, from 0.07 to 0.33 pp, expresses the uncertainty of that estimate.

**HAC (heteroskedasticity and autocorrelation consistent) standard errors.** Ordinary standard errors assume that residuals are independent. Monthly spread changes are not independent: a month of widening tends to be followed by another. HAC standard errors, also called Newey-West standard errors, correct for this serial correlation over a chosen number of lags. The project uses 12 lags for monthly data, matching the length of the cycle of interest, and 24 lags for the distributed-lag model, because levels are more persistent.

**Why this matters.** Without the correction, the Model A coefficient would appear more significant than it is. The correction is therefore a precondition for trusting the p-values in the report.

### 7.3 Distributed-lag models

**Lag.** A past value of a variable. The value of unemployment twelve months ago is its twelve-month lag.

**Distributed-lag model.** A regression of the current spread on current and past values of unemployment. Each lag coefficient records the effect of unemployment that many months earlier.

**Why use lags.** Spreads respond to unemployment with a delay. Defaults and risk premia adjust over several months, not instantly. A model with only same-month terms misses this adjustment.

**Cumulative response.** The sum of the lag coefficients. It gives the total effect of a sustained one-point rise in unemployment over the lag window, which is the quantity the stress test needs.

**Linear restriction test.** A test of whether a weighted sum of coefficients equals zero, here the sum of all lag coefficients. The project tests the cumulative effect directly, rather than inferring it from the individual lags, because individual lags are unstable (adjacent lags of unemployment move together, a problem called multicollinearity).

**Caution.** Because spreads are persistent, the distributed-lag estimates describe average dynamics in the sample. They are not forecasts, and the report treats them as central estimates for scenario design.

### 7.4 Quantile regression

**Quantile.** A value below which a given share of observations falls. The median is the 50th percentile. The 95th percentile is the value exceeded only in one case in twenty.

**Why OLS is not enough for tails.** OLS estimates the average effect. A stress scenario concerns the bad tail, where the effect may differ from the average. Spreads widen more in bad conditions than the mean suggests, so the tail needs its own estimate.

**Quantile regression.** Estimates the relationship at a chosen quantile by minimising an asymmetric loss function. At the 95th percentile, it describes how spreads behave in the worst 5% of cases for a given unemployment change.

**Non-monotonic quantiles.** A well-behaved conditional quantile function should increase with the quantile level. The project found that the 5th percentile estimate exceeded the 25th, which signals that the lower-tail estimates are too imprecise to use.

### 7.5 Bootstrap

**Bootstrap.** A method of estimating uncertainty by resampling the data many times, re-estimating the statistic each time, and examining the spread of the results. It avoids relying on a formula for the standard error.

**Block bootstrap.** Resamples blocks of consecutive observations rather than single observations. It preserves the dependence within each block. The quantile regression uses blocks of 12 months, because 12-month changes overlap and are serially correlated. Resampling single observations would treat them as independent and understate uncertainty.

**Historical simulation.** A simulation that draws outcomes directly from historical data rather than from an assumed distribution. The loss distribution in Section 6.1 of the report draws joint unemployment changes and residuals from history, so it reflects the actual shapes of past outcomes rather than an assumed normal distribution.

### 7.6 Probit model

**Binary outcome.** A variable that takes one of two values. Here, a recession starts within twelve months (1) or does not (0).

**Linear probability model and its problem.** A linear regression on a binary outcome can predict probabilities below zero or above one. The probit avoids this.

**Probit.** Models the probability of the outcome as the standard normal distribution function of a linear index. The index is a weighted sum of the predictors, so a higher spread increases the index and therefore the probability of recession. Coefficients are estimated by maximum likelihood, which chooses the values that make the observed outcomes most probable.

**Interpretation.** The sign of a coefficient gives the direction of the effect. The magnitude does not translate directly into a change in probability, because the effect depends on the starting level. The project reports signs and significance, not marginal probabilities.

**Pseudo R-squared.** A measure of fit for binary models. It is not comparable with OLS R-squared.

**Overlapping labels.** The recession label for a month covers the following twelve months. Adjacent months share most of their labels, so the observations are correlated. The project corrects the standard errors with HAC, as in Section 7.2, which is why the first p-values were too small and the corrected ones are larger.

### 7.7 Area under the ROC curve (AUC)

**Classification.** Using a model's predicted probabilities to sort observations into two groups.

**ROC curve.** Plots the share of true recessions correctly flagged against the share of false alarms, as the threshold changes.

**AUC.** The area under that curve. It has a direct interpretation: it is the probability that a randomly chosen recession-preceding month receives a higher predicted probability than a randomly chosen other month. An AUC of 0.5 means the model is no better than chance. An AUC of 0.71 means it ranks correctly about 71% of the time.

**Why AUC is useful here.** It does not depend on a particular threshold for calling a recession, and it summarises how well the spread separates the two states.

### 7.8 In-sample and out-of-sample testing

**In-sample fit.** How well a model describes the data it was estimated on. It always improves as more variables are added, so it overstates the model's usefulness.

**Out-of-sample test.** Estimating the model on one period and testing it on a later period it has not seen. This is the honest test of predictive power.

**Overfitting.** A model that fits noise in the training data and therefore performs worse on new data. The gap between in-sample AUC (0.86) and out-of-sample AUC (0.75) for the spread-and-slope model is evidence of this, and the short training period makes it worse.

**Train and test split.** The project trains on data before 1990 and tests from 1990. The split is chosen in advance, not tuned to produce a good result.

### 7.9 Structural breaks

**Structural break.** A change in the underlying relationship at a particular date, for example because policy or market structure changed.

**Why the project splits at 1980.** The Model A coefficient falls from 0.137 before 1980 to 0.036 after it. The split tests whether sensitivity changed. It was chosen on the basis of the historical change in monetary policy and market structure around 1980. A formal break test would confirm the date and is listed as a further step in the report.

**Sample sensitivity.** The post-1990 cumulative response is about half the full-sample value. This indicates that the sensitivity is not constant, and that the scenario assumption depends on the period chosen.

---

## 8. Scenario analysis and stress testing

**Stress test.** An exercise that asks how a portfolio or a relationship would behave under a severe but plausible shock. It is distinct from a forecast: it describes the consequences of an assumed event.

**Scenario construction in this project.** The three scenarios are built from three kinds of evidence:

- **Mild.** The average post-1980 response over a sustained two-point rise. It reflects typical conditions.
- **Moderate.** The median widening per point of unemployment across recessions. It reflects a typical recession.
- **Severe.** The largest widening per point in the sample. It reflects the worst episode.

**Why scale to two points.** The two-point rise is a stated assumption. It roughly matches the rise in unemployment in several past recessions, and it makes the scenarios comparable.

**Linear extrapolation.** Each scenario applies a linear relationship to a shock. A linear model may understate the widening in a crisis, because financial stress can amplify losses non-linearly. The robustness checks and the simulation test this.

**Lucas critique.** A relationship estimated from past policy regimes may change when policy changes. The Lucas critique warns that a model describing past behaviour may not describe behaviour under a new regime. The project's sensitivity to sample period illustrates the point.

---

## 9. Expected loss and the risk premium

**Implied probability of default.** The project converts a spread into a PD by dividing by LGD:

    implied PD = spread / LGD

This follows from the approximation that the spread equals the expected loss rate. It is simple and transparent, but it has a crucial weakness.

**Why the implied PD is an upper bound.** The spread equals expected loss plus the risk premium and the liquidity premium. The conversion attributes all of the spread to expected default. Therefore the implied PD overstates the true default probability by the size of the premium.

**Realised default rates.** Moody's publishes the historical fraction of issuers that defaulted within one year, by rating. For Baa issuers the mean over 1970 to 2006 is 0.18%. Using this rate, the realised expected loss is 0.18% × 0.624 × 100 = 0.112 per 100 of notional.

**The gap.** The spread-implied expected loss of 1.14 is about ten times the realised figure. The difference is the compensation that investors receive for bearing risk and illiquidity, not the expected number of defaults. This gap is one of the central lessons of credit risk: observed spreads are much larger than the losses that default history implies.

**Why the scenario increases do not depend on LGD.** Under the mapping, expected loss equals spread times exposure, so the LGD cancels in the expected-loss increase. It affects the level of implied PD only. This is why changing the LGD from 0.45 to 0.624 changed the implied PD but not the scenario increases.

**Loss given default assumptions.** Recovery rates vary across defaults and over time. Moody's long-run average recovery on senior unsecured bonds gives an LGD of about 0.624. Recovery is lower in severe downturns, which is one reason losses in crises exceed the average.

**Portfolio weights.** The 50/50 mix of Aaa and Baa is an assumption. A real portfolio would have its own weights, and the expected loss would scale accordingly.

---

## 10. Simulation and risk measures

**Percentile.** The value below which a stated share of outcomes falls. The 95th percentile of expected loss is the loss exceeded in one case in twenty.

**Expected shortfall.** The average of outcomes beyond a percentile threshold. The 95% expected shortfall is the average of the worst 5% of outcomes. It captures how bad the tail is, not just where it begins, which makes it more informative than a percentile alone.

**Probability of exceeding a threshold.** The share of simulated outcomes above a chosen level. The report uses it to ask how often the moderate and severe scenarios are exceeded.

**Conditioning on a state.** Restricting the simulation to windows with a large unemployment rise answers the question: given a recession-sized shock, what is the distribution of outcomes? This is different from the unconditional distribution, which mixes calm and stressed periods.

**Residual variation.** The part of the spread change that the regression does not explain. The scenarios ignore it, because they describe mean responses. The simulation includes it, so its outcomes spread around the scenario values. This explains why the 95th percentile of recession outcomes exceeds the severe scenario.

---

## 11. Data construction and robustness

**Bridging a series break.** FRED has no 20-year Treasury yield from 1987 to 1993. The project fills the gap with the 10-year yield, shifted by the average difference between the two over months where both exist. This assumes that the difference is stable, which is only approximately true, so the bridged months are flagged.

**Look-ahead bias.** Using information that would not have been available at the time. The project avoids it by using only contemporaneous and lagged values in the regressions, and by fixing the train and test split in advance.

**Robustness checks.** A finding is robust if it survives reasonable changes to the analysis. The project tests the following: excluding the 2020 episode, excluding the bridged window, changing the benchmark to the 10-year Treasury, excluding the 2007 episode, changing the lag length, and starting the sample in 1990. A finding that changes sign or magnitude under these tests is fragile, and the report says so.

**Single-episode dependence.** Some results rest on one or two events. The severe scenario depends on 2007, and the Model A coefficient depends on 2020. Recognising this dependence is part of the analysis, not a flaw in it.

---

## 12. Interpreting the results: what they can and cannot say

**Association, not causation.** The regressions show that spreads and unemployment move together. They do not establish that unemployment causes the spread to widen, because both may respond to a common shock. The project uses the language of sensitivity, and the report avoids causal claims.

**Descriptive versus predictive.** The distributed-lag model describes past dynamics. The probit tests predictive power out of sample. Only the second is a predictive claim, and it is tested on a limited number of recessions.

**Statistical versus economic significance.** A coefficient can be statistically significant but economically small. The Model A coefficient is significant but explains about 1% of monthly variation, so its economic importance for monthly forecasting is limited.

**Indicative versus precise.** Estimates based on seven recessions, overlapping windows and a single rating band are indicative. The report describes them as such, and it presents ranges rather than single values where the robustness checks show variation.

---

## 13. Glossary

**Aaa, Baa.** Moody's rating categories. Aaa is the highest and Baa is the lowest investment-grade category.

**Basis point (bp).** One hundredth of a percentage point. A spread change of 0.20 pp is 20 bp.

**Benchmark.** The risk-free reference yield against which a corporate yield is compared, here the Treasury.

**Bootstrap.** Estimating uncertainty by repeatedly resampling data.

**Business cycle.** Alternating periods of expansion and contraction in economic activity.

**Credit spread.** The yield of a corporate bond minus the yield of a Treasury of the same maturity.

**Distributed lag.** A regression that includes current and past values of a predictor.

**Exposure at default (EAD).** The amount owed when default occurs.

**Expected loss (EL).** PD multiplied by LGD and EAD.

**Expected shortfall.** The average of the outcomes beyond a percentile threshold.

**HAC standard errors.** Standard errors corrected for autocorrelation and heteroskedasticity, also called Newey-West.

**Implied PD.** The default probability inferred from a spread by dividing by LGD. It includes risk premia.

**Investment grade.** Ratings Baa or higher. Speculative grade is Ba or lower.

**Liquidity premium.** Extra yield compensating for the difficulty of trading a bond.

**Loss given default (LGD).** The share of exposure lost in a default.

**NBER.** The National Bureau of Economic Research, which dates US recessions.

**Newey-West.** See HAC standard errors.

**OLS.** Ordinary least squares, the standard method of fitting a linear regression.

**p-value.** The probability of a result at least as extreme as observed, if the true effect were zero.

**Probability of default (PD).** The chance that a borrower defaults over a stated horizon.

**Probit.** A regression model for binary outcomes using the normal distribution.

**Quantile.** A value below which a stated share of observations falls.

**Quantile regression.** A regression estimating a chosen quantile of the outcome.

**R-squared.** The share of variance in the dependent variable that a model explains.

**Risk premium.** Extra yield compensating investors for bearing uncertainty.

**Spread.** See credit spread.

**Stationarity.** The property of a series whose statistical properties do not change over time.

**Stress test.** An analysis of the effect of a severe, assumed shock.

**Term premium.** Extra long-term yield for holding longer bonds beyond the expected path of short rates.

**Treasury.** A bond issued by the US government, treated as risk-free.

**t-statistic.** A coefficient divided by its standard error.

**Yield.** The annual return on a bond held to maturity at its current price.

**Yield curve.** The relationship between yields and maturity for a set of bonds of the same issuer.

---

## 14. Further reading

These texts cover the concepts in this guide in more depth. They are listed by topic.

- **Credit risk:** Duffie, D. and Singleton, K. J., *Credit Risk: Pricing, Measurement, and Management* (Princeton University Press, 2003).
- **Time series:** Hamilton, J. D., *Time Series Analysis* (Princeton University Press, 1994).
- **Econometrics:** Wooldridge, J. M., *Introductory Econometrics: A Modern Approach*, which covers OLS, HAC standard errors, and probit models.
- **Quantile regression:** Koenker, R., *Quantile Regression* (Cambridge University Press, 2005).
- **Yield curve and recessions:** Estrella, A. and Mishkin, F. S., "The Predictive Power of the Term Structure of Interest Rates in Europe and the United States", and related work on the slope as a recession indicator.
- **Credit spreads and the economy:** Gilchrist, S. and Zakrajšek, E., "Credit Spreads and Business Cycle Fluctuations", American Economic Review (2012).
- **Default and recovery data:** Moody's annual default studies, and the recovery studies cited in `DATA.md`.
