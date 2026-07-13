#set page(numbering: "1")

#align(center, text(24pt)[#smallcaps[Asset Pricing - JEM092/2026]])
#align(center, text(20pt)[#smallcaps[Homework 3]])

#grid(
  columns: (1fr, 1fr),
  fill: none,
  column-gutter: 2pt,

  align(center)[*Arsenii Rybchenko*], align(center)[*Qiao Jieyun*],
)

#align(center, block(width: 75%)[
  #align(center)[
    #text(size: 12pt)[#smallcaps[*Abstract*]]
  ]

  #v(0.5em)

  #set text(size: 9pt)
  #set par(justify: true)
  #set align(left)

  In this assignment we perform two types of analysis: bivariate portfolio analysis
  and Fama-MacBeth regression. We study whether size, skewness, and short-term
  reversal can explain monthly excess stock returns for our sample of 250 US
  stocks assigned in HW1. The period is from January 2010 to February 2026. Our sample suggests a strong "size effect", consistent with our lecture discussions. There is weaker evidence of a short-term reversal effect, and we find no robust or statistically significant evidence of a skewness effect.
  Despite working with a subsample of 250 stocks, our findings partly align with established empirical asset pricing findings and the lecture discussions.
])

#set heading(numbering: "1.")

= Introduction

The aim of this homework is to assess how well some specific characteristics explain excess stock returns. Our characteristics of interest are: size, skewness and short-term reversal. We are using a sample of 250 stocks from the S&P 500 from January 2010 to February 2026. The homework is split into two main sections. The first part is bivariate portfolio analysis, where we use an independent sorting procedure with both equal- and value-weighted portfolios. In this section we also report the FFCPS alpha. In the second empirical part we implement Fama-MacBeth regression with different model specifications using the three characteristics of interest.

In the next section we briefly mention the data sources used for most of the variables. Third section formalizes both the portfolio sort with alpha calculations as well as Fama-MacBeth regression. In fourth section we interpret the results of our empirical analysis and compare the conclusions to the ones discussed during lectures. Finally, we conclude all the findings in the fifth section.

= Data

Since we use only a sample of 250 S&P 500 stocks and limit ourselves to historical data from January 2010 to February 2026, the interpretation should be done cautiously. Daily adjusted price data is obtained from Yahoo Finance. Daily market capitalization data was scraped from Macrotrends website.

Monthly Fama-French three-factor data with the risk-free rate are downloaded from the Kenneth French website, as is the monthly momentum factor. The monthly liquidity factor is downloaded from Ľuboš Pástor's website.

Skewness, short-term reversal and size are calculated using the Yahoo Finance and Macrotrends data. Excess returns are based on Yahoo Finance prices and Fama-French risk-free rate data.

= Methodology

In this section we will briefly comment on how each variable was calculated and on the methodological approach to each of the empirical sections.

== Variables

The dependent variable for both the portfolio analysis and the Fama-MacBeth regression is the one-month ahead excess stock return. For all stages of analysis we decided to use monthly time period, thus we computed the monthly stock returns as close-to-close holding period returns using last available closing price in each closing month: $r_(i,t)= P_(i,t+1) / P_(i,t)-1$ .

For the empirical tests firm characteristics measured at time $t$ are matched with the returns of firm in month $t+1$. Excess returns are obtained by subtracting the monthly risk-free rate from the raw return: $r_(i,t+1)-r_(f,t+1)$.

Size is measured using market capitalization. Monthly capitalization is obtained by taking the last available day of calendar month. Since the unit in the data set is billions of dollars, we calculate size as following: $"Size"=log("MarketCap"_(i,t) times 10^9)$. For value-weighted portfolios we use lagged market capitalization.

Short-term reversal is current month return. $"Rev"_(i, t)=100 times r_(i,t)$. It is multiplied by 100 to be used as a percentage.

Skewness is estimated from daily stock returns.
Daily returns are computed as close-to-close
holding-period returns. For each stock, we compute rolling skewness over a 21-trading-day window,
requiring at least 15 non-missing daily returns. The
monthly skewness characteristic is then obtained by taking the last available rolling skewness estimate at the end of each calendar month.

For factor-adjusted performance tests, we use standard asset pricing factors from external data sets. The Fama-French market, size, value factors and the risk-free rate are obtained from Kenneth French's website. The market factor is the excess market return, $"Mkt-RF"$, $"SMB"$ captures the return spread between small and big firms and $"HML"$ captures the spread between high and low book-to-market firms. We also use the Carhart momentum factor downloaded from French's website. Momentum captures the tendency of stocks that performed well in the past to continue performing well. Finally, the liquidity factor is the aggregate liquidity downloaded from Pástor's website. It captures broad market-wide liquidity conditions, reflecting how easily assets can be traded.

== Portfolio Sorts

We apply bivariate independent sorting. Let
$X^(1)_(i,t)$ denote Size and let
$X^(2)_(i,t)$ denote the second sorting variable,
either Rev or Skew. In each
month $t$, the 30th and 70th percentiles of the
cross-sectional distribution of
each sorting variable are computed separately. These
breakpoints divide firms
into three groups for each variable, the terciles.

Let $B^(1)_(0,t) = - infinity$, $B^(1)_(3,t) =
infinity$ denote the lower and
upper boundaries for Size, and let $B^(1)_(1,t)$ and
$B^(1)_(2,t)$ denote the
30th and 70th percentiles of Size. Similarly, let
$B^(2)_(0,t) = - infinity$,
$B^(2)_(3,t) = infinity$, with $B^(2)_(1,t)$ and
$B^(2)_(2,t)$ denoting the
30th and 70th percentiles of Rev or Skew.

The portfolio in Size group $j$ and second-
characteristic group $k$ is defined
as the intersection

$
  P_(j,k,t)
  =
  { i : B^(1)_(j-1,t) < X^(1)_(i,t) <= B^(1)_(j,t) }
  inter
  { i : B^(2)_(k-1,t) < X^(2)_(i,t) <= B^(2)_(k,t) },
$

where $j,k in {1,2,3}$. Since the breakpoints for
the two sorting variables are
computed independently, the order of the two sorts
is irrelevant. The procedure
therefore yields $3 times 3$ portfolios for both the
Size-Rev and Size-Skew
sorts.

For each portfolio $P_(j,k,t)$, we compute one-
month-ahead portfolio returns.
The equal-weighted portfolio return is

$
  r^(E W)_(j,k,t+1)
  =
  1 / N_(j,k,t) sum_(i in P_(j,k,t)) r_(i,t+1),
$

where $N_(j,k,t)$ is the number of firms in
portfolio $P_(j,k,t)$. The
value-weighted portfolio return is

$
  r^(V W)_(j,k,t+1)
  =
  sum_(i in P_(j,k,t)) w_(i,t) r_(i,t+1),
$

where portfolio weights are based on lagged market
capitalization:

$
  w_(i,t)
  =
  (M C A P_(i,t-1)) / (sum_(l in P_(j,k,t)) M C A
  P_(l,t-1)).
$

In addition to the nine intersection portfolios, we
compute high-minus-low
spread portfolios along both sorting dimensions.
Within a fixed group $k$ of the
second sorting variable, the Size 3-1 spread is
defined as

$
  r_(3-1,k,t+1)
  =
  r_(3,k,t+1) - r_(1,k,t+1).
$

Similarly, within a fixed Size group $j$, the
second-characteristic 3-1 spread
is

$
  r_(j,3-1,t+1)
  =
  r_(j,3,t+1) - r_(j,1,t+1).
$

Portfolio performance is evaluated using time-series
averages of one-month-ahead
excess returns. Excess returns are obtained by
subtracting the corresponding
monthly risk-free rate. Statistical significance is
assessed using Newey-West
$t$-statistics with six lags. We also estimate
factor-adjusted abnormal returns
using the Fama-French-Carhart-Pastor-Stambaugh
(FFCPS) factor model.

== FFCPS Factor Model

To assess whether portfolio returns can be explained by common risk factors, we estimate the FFCPS factor model. The dependent variable is the portfolio excess return. The explanatory variables are the market excess return, SMB, HML, the Carhart momentum factor, and the Pastor liquidity factor.

$
  r_(p,t) - r f_t
  =
  alpha_p
  + beta_(M K T,p) M K T_t
  + beta_(S M B,p) S M B_t
  + beta_(H M L,p) H M L_t
  + beta_(M O M,p) M O M_t
  + beta_(L I Q,p) L I Q_t
  + epsilon_(p,t).
$

The intercept of the model is interpreted as abnormal returns or portfolio alpha. If alpha is statistically significant from zero, the portfolio earns an abnormal return after controlling for standard factors, while negative alpha can be interpreted as an underperformance relative to the factor model.

== Fama-MacBeth Regression

Finally, we estimate Fama-MacBeth cross-sectional regressions to examine whether firm characteristics explain future stock returns after controlling for the other characteristics included in the specification. For each month we run six cross-sectional specifications of the model across firms:

- $r_(i,t+1) - r f_(t+1) = gamma_(0,t) + gamma_("skew,t")"Skew"_(i,t) + epsilon_(i,t+1)$
- $r_(i,t+1) - r f_(t+1) = gamma_(0,t) + gamma_("rev,t")"Rev"_(i,t) + epsilon_(i,t+1)$
- $r_(i,t+1) - r f_(t+1) = gamma_(0,t) + gamma_("size,t")"Size"_(i,t) + epsilon_(i,t+1)$
- $r_(i,t+1) - r f_(t+1) = gamma_(0,t) + gamma_("rev,t")"Rev"_(i,t) + gamma_("size,t")"Size"_(i,t) + epsilon_(i,t+1)$
- $r_(i,t+1) - r f_(t+1) = gamma_(0,t) + gamma_("skew,t")"Skew"_(i,t) + gamma_("size,t")"Size"_(i,t) + epsilon_(i,t+1)$
- $r_(i,t+1) - r f_(t+1) = gamma_(0,t) + gamma_("size,t")"Size"_(i,t) + gamma_("rev,t")"Rev"_(i,t) + gamma_("skew,t")"Skew"_(i,t) + epsilon_(i,t+1)$

This gives us a time series of monthly slope coefficients. Then, the Fama-MacBeth estimate for each variable is the time-series average of the corresponding monthly coefficient: $overline(gamma)_(m) = 1/T sum_(t=1)^T gamma_(m,t)$, where $m$ is the gamma coefficient index in the regression.

Statistical significance is reported using Newey-West $t$-statistic with six lags. We also report economic magnitude as a one-standard deviation increase: $overline(gamma)_m times overline(sigma)_m$ where $overline(sigma)_m$ is the average of cross-sectional standard deviation of factor index $m$ across all time periods.

= Results

In this section we will present and interpret the results of our empirical analysis. Before interpreting the results, we will briefly define the lecture expectations:
- *E1* Size (Lecture 10): bigger firms are expected to earn less than smaller firms. We expect 3-1 to have a negative sign.
- *E2* Short-term reversal (Lecture 13): firms that had high returns in month $t$ are expected to underperform at $t+1$ compared to low-return firms. This means that the expected relation is also negative for Rev 3-1.
- *E3* Skewness (Lecture 14): skewness is considered to be very noisy and heavily depends on the measurement and horizons. We used monthly skewness derived from daily data. Because of that we expected the empirical relation between excess-returns and skewness to be weak or statistically insignificant. Regardless, the lectures were expecting negative sign.

== Portfolio analysis

Reported entries are monthly percentage-point excess returns. Newey-West $t$-statistics are shown in parentheses only for 3-1 spread returns and FFCPS-adjusted alphas.

We present four panels: Panels A and C are equal-weighted portfolio sorts of Size and Short-Term Reversal, and Size and Skewness. Panels B and D are the value-weighted portfolio sorts of the corresponding sorting variables. We include the factor-adjusted alpha results with Newey-West t-statistics, lag 6, in the same tables.

=== Size and Short-Term Reversal portfolios

#set text(size: 9pt)

#block(breakable: false)[
#table(
  columns: (62pt, 40pt, 40pt, 40pt, 48pt, 58pt, 82pt),
  inset: (x: 4pt, y: 1pt),
  align: (left, center, center, center, center, center, center),
  stroke: none,

  table.vline(x: 1, start: 1, stroke: 0.6pt),

  table.cell(colspan: 7, align: center)[
    #strong[Panel A: Equal-Weighted Portfolios Sorted by Size and Short-Term Reversal]
  ],
  table.hline(stroke: 0.6pt),

  [],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Rev 1]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Rev 2]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Rev 3]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Rev Avg]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Rev 3-1]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Rev 3-1 FFCPS $alpha$]]],

  table.hline(stroke: 0.6pt),

  [#emph[Size 1]],
  [$ 1.82 $],
  [$ 1.88 $],
  [$ 1.84 $],
  [$ 1.85 $],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.09 $], [#text(size: 7pt)[$ (-0.38) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.22 $], [#text(size: 7pt)[$ (-0.68) $]])],

  [#emph[Size 2]],
  [$ 1.53 $],
  [$ 1.23 $],
  [$ 0.91 $],
  [$ 1.22 $],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.74 $], [#text(size: 7pt)[$ (-3.47) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.75 $], [#text(size: 7pt)[$ (-2.71) $]])],

  [#emph[Size 3]],
  [$ 1.13 $],
  [$ 1.12 $],
  [$ 0.96 $],
  [$ 1.07 $],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.28 $], [#text(size: 7pt)[$ (-1.12) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.38 $], [#text(size: 7pt)[$ (-1.53) $]])],

  [#emph[Size Avg]],
  [$ 1.49 $],
  [$ 1.41 $],
  [$ 1.24 $],
  [],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.37 $], [#text(size: 7pt)[$ (-1.98) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.45 $], [#text(size: 7pt)[$ (-1.89) $]])],

  [#emph[Size 3-1]],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.81 $], [#text(size: 7pt)[$ (-3.88) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.88 $], [#text(size: 7pt)[$ (-5.39) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.99 $], [#text(size: 7pt)[$ (-4.55) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.89 $], [#text(size: 7pt)[$ (-6.59) $]])],
  [],
  [],

  [#emph[Size 3-1] \ FFCPS $alpha$],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.86 $], [#text(size: 7pt)[$ (-3.00) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.78 $], [#text(size: 7pt)[$ (-4.04) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -1.03 $], [#text(size: 7pt)[$ (-4.08) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.89 $], [#text(size: 7pt)[$ (-4.76) $]])],
  [],
  [],

  table.hline(stroke: 0.6pt),
)
]

#set text(size: 9pt)

#block(breakable: false)[
#table(
  columns: (62pt, 40pt, 40pt, 40pt, 48pt, 58pt, 82pt),
  inset: (x: 4pt, y: 1pt),
  align: (left, center, center, center, center, center, center),
  stroke: none,

  table.vline(x: 1, start: 1, stroke: 0.6pt),

  table.cell(colspan: 7, align: center)[
    #strong[Panel B: Value-Weighted Portfolios Sorted by Size and Short-Term Reversal]
  ],
  table.hline(stroke: 0.6pt),

  [],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Rev 1]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Rev 2]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Rev 3]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Rev Avg]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Rev 3-1]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Rev 3-1 FFCPS $alpha$]]],

  table.hline(stroke: 0.6pt),

  [#emph[Size 1]],
  [$ 1.67 $],
  [$ 1.69 $],
  [$ 1.64 $],
  [$ 1.67 $],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.14 $], [#text(size: 7pt)[$ (-0.57) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.27 $], [#text(size: 7pt)[$ (-0.89) $]])],

  [#emph[Size 2]],
  [$ 1.51 $],
  [$ 1.20 $],
  [$ 0.89 $],
  [$ 1.20 $],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.73 $], [#text(size: 7pt)[$ (-3.31) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.75 $], [#text(size: 7pt)[$ (-2.64) $]])],

  [#emph[Size 3]],
  [$ 1.20 $],
  [$ 1.14 $],
  [$ 1.24 $],
  [$ 1.19 $],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.07 $], [#text(size: 7pt)[$ (-0.22) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.23 $], [#text(size: 7pt)[$ (-0.72) $]])],

  [#emph[Size Avg]],
  [$ 1.46 $],
  [$ 1.34 $],
  [$ 1.26 $],
  [],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.31 $], [#text(size: 7pt)[$ (-1.52) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.42 $], [#text(size: 7pt)[$ (-1.66) $]])],

  [#emph[Size 3-1]],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.58 $], [#text(size: 7pt)[$ (-2.22) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.66 $], [#text(size: 7pt)[$ (-3.46) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.51 $], [#text(size: 7pt)[$ (-1.99) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.58 $], [#text(size: 7pt)[$ (-3.44) $]])],
  [],
  [],

  [#emph[Size 3-1] \ FFCPS $alpha$],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.59 $], [#text(size: 7pt)[$ (-1.90) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.57 $], [#text(size: 7pt)[$ (-2.42) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.55 $], [#text(size: 7pt)[$ (-1.83) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.57 $], [#text(size: 7pt)[$ (-2.66) $]])],
  [],
  [],

  table.hline(stroke: 0.6pt),
)
]

#v(0.8em)
#text(size: 11pt)[

  First, we consider the results of the bivariate independent sort of size and short-term reversal factors. Regarding the size variable, the results are consistent with *E1*. With the increase in size we have lower expected excess returns and the Size 3-1 portfolio has a negative sign with strongly statistically significant results. It is consistent with the FFCPS factor model results, since the Size 3-1 portfolios underperformed the prediction of the FFCPS factor model, meaning that small stocks performed better than large stocks even after factor controls.

  The results are also economically meaningful. The average Size 3-1 spread is -0.89 percentage points per month, with a Newey-West t-statistic of -6.59. This means that, on average, large-stock portfolios earn 0.89 percentage points less than small-stock portfolios in equal-weighted portfolios. The value-weighted portfolios demonstrate analogous results, but with economically smaller magnitudes.

  The value-weighted Size-Rev results are weaker for Size. The Size 3-1 spread in the highest reversal tercile is not statistically significant. This is also consistent with the lecture discussion, as equal-weights give more influence to very small firms that are driving the size premium.

  Short-term reversal results are much weaker. Despite following our negative sign expectation, the results provide limited statistical evidence, as most of the results are statistically insignificant for Rev 3-1 spreads at conventional 5% significance levels. The medium-size portfolios have statistically significant results for Rev 3-1 in both equal- and value-weighted portfolios. The corresponding FFCPS-adjusted alphas remain negative and statistically significant. Overall, the evidence supports our expectation *E2*, but conditionally for the medium-sized portfolios.

]

=== Size and Skewness portfolios


#set text(size: 9pt)

#block(breakable: false)[
#table(
  columns: (62pt, 40pt, 40pt, 40pt, 48pt, 58pt, 82pt),
  inset: (x: 4pt, y: 1pt),
  align: (left, center, center, center, center, center, center),
  stroke: none,

  table.vline(x: 1, start: 1, stroke: 0.6pt),

  table.cell(colspan: 7, align: center)[
    #strong[Panel C: Equal-Weighted Portfolios Sorted by Size and Skewness]
  ],
  table.hline(stroke: 0.6pt),

  [],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Skew 1]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Skew 2]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Skew 3]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Skew Avg]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Skew 3-1]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Skew 3-1 FFCPS $alpha$]]],

  table.hline(stroke: 0.6pt),

  [#emph[Size 1]],
  [$ 1.89 $],
  [$ 1.79 $],
  [$ 1.86 $],
  [$ 1.84 $],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.14 $], [#text(size: 7pt)[$ (-0.59) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.22 $], [#text(size: 7pt)[$ (-0.82) $]])],

  [#emph[Size 2]],
  [$ 1.29 $],
  [$ 1.12 $],
  [$ 1.34 $],
  [$ 1.25 $],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.07 $], [#text(size: 7pt)[$ (-0.52) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ 0.02 $], [#text(size: 7pt)[$ (0.14) $]])],

  [#emph[Size 3]],
  [$ 1.20 $],
  [$ 1.01 $],
  [$ 1.06 $],
  [$ 1.09 $],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.25 $], [#text(size: 7pt)[$ (-1.60) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.14 $], [#text(size: 7pt)[$ (-0.74) $]])],

  [#emph[Size Avg]],
  [$ 1.46 $],
  [$ 1.30 $],
  [$ 1.42 $],
  [],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.15 $], [#text(size: 7pt)[$ (-1.23) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.11 $], [#text(size: 7pt)[$ (-0.75) $]])],

  [#emph[Size 3-1]],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.80 $], [#text(size: 7pt)[$ (-4.82) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.89 $], [#text(size: 7pt)[$ (-5.21) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.91 $], [#text(size: 7pt)[$ (-4.54) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.86 $], [#text(size: 7pt)[$ (-6.94) $]])],
  [],
  [],

  [#emph[Size 3-1] \ FFCPS $alpha$],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.88 $], [#text(size: 7pt)[$ (-4.33) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.91 $], [#text(size: 7pt)[$ (-4.12) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.80 $], [#text(size: 7pt)[$ (-3.03) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.86 $], [#text(size: 7pt)[$ (-4.84) $]])],
  [],
  [],

  table.hline(stroke: 0.6pt),
)
]

#set text(size: 9pt)

#block(breakable: false)[
#table(
  columns: (62pt, 40pt, 40pt, 40pt, 48pt, 58pt, 82pt),
  inset: (x: 4pt, y: 1pt),
  align: (left, center, center, center, center, center, center),
  stroke: none,

  table.vline(x: 1, start: 1, stroke: 0.6pt),

  table.cell(colspan: 7, align: center)[
    #strong[Panel D: Value-Weighted Portfolios Sorted by Size and Skewness]
  ],
  table.hline(stroke: 0.6pt),

  [],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Skew 1]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Skew 2]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Skew 3]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Skew Avg]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Skew 3-1]]],
  [#box(height: 55pt)[#rotate(-90deg, reflow: true)[Skew 3-1 FFCPS $alpha$]]],

  table.hline(stroke: 0.6pt),

  [#emph[Size 1]],
  [$ 1.72 $],
  [$ 1.57 $],
  [$ 1.71 $],
  [$ 1.67 $],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.13 $], [#text(size: 7pt)[$ (-0.49) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.22 $], [#text(size: 7pt)[$ (-0.80) $]])],

  [#emph[Size 2]],
  [$ 1.30 $],
  [$ 1.10 $],
  [$ 1.32 $],
  [$ 1.24 $],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.09 $], [#text(size: 7pt)[$ (-0.66) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.03 $], [#text(size: 7pt)[$ (-0.20) $]])],

  [#emph[Size 3]],
  [$ 1.38 $],
  [$ 1.03 $],
  [$ 1.30 $],
  [$ 1.24 $],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.19 $], [#text(size: 7pt)[$ (-0.81) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.09 $], [#text(size: 7pt)[$ (-0.35) $]])],

  [#emph[Size Avg]],
  [$ 1.47 $],
  [$ 1.24 $],
  [$ 1.44 $],
  [],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.14 $], [#text(size: 7pt)[$ (-0.98) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.11 $], [#text(size: 7pt)[$ (-0.71) $]])],

  [#emph[Size 3-1]],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.45 $], [#text(size: 7pt)[$ (-2.28) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.65 $], [#text(size: 7pt)[$ (-3.36) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.52 $], [#text(size: 7pt)[$ (-1.85) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.54 $], [#text(size: 7pt)[$ (-3.38) $]])],
  [],
  [],

  [#emph[Size 3-1] \ FFCPS $alpha$],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.50 $], [#text(size: 7pt)[$ (-2.15) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.59 $], [#text(size: 7pt)[$ (-2.36) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.38 $], [#text(size: 7pt)[$ (-1.11) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.49 $], [#text(size: 7pt)[$ (-2.29) $]])],
  [],
  [],

  table.hline(stroke: 0.6pt),
)
]
#set text(size: 11pt)
The results of the size-skewness independent bivariate sorts show size results consistent with Panels A and B. We observe negative, economically meaningful and statistically significant results for the Size 3-1 spread and FFCPS-adjusted alpha, reinforcing *E1*.

Skewness generally shows a negative sign for the Skew 3-1 spreads; however, none of the results are statistically significant. That is consistent with *E3*. Thus, despite the results being directionally consistent, they do not provide strong statistical evidence. For both equal- and value-weighted portfolios, the statistical significance becomes even weaker after controlling for the FFCPS factors, with the Skew 3-1 adjusted alpha for medium-size stocks in equal-weighted portfolios changing to positive (0.02), but having very low statistical significance (0.14).


== Fama-MacBeth Regression

Finally, we interpret the results of the Fama-MacBeth regression. We run six total specifications. The first three specifications are bivariate regressions with monthly excess returns regressed on short-term reversal, skewness, and size independently. The next two specifications are multivariate regressions with excess returns regressed on a pair of either size and short-term reversal or size and skewness. The final multivariate specification contains all three independent variables: short-term reversal, skewness, and size.


#block(breakable: false)[
#table(
  columns: (78pt, 48pt, 48pt, 48pt, 48pt, 48pt, 48pt),
  inset: (x: 4pt, y: 2pt),
  align: (left, center, center, center, center, center, center),
  stroke: none,

  table.vline(x: 1, start: 1, stroke: 0.6pt),

  table.cell(colspan: 7, align: center)[#strong[Fama-MacBeth Regression Results]],
  table.hline(stroke: 0.6pt),

  [],
  [#strong[(1)]],
  [#strong[(2)]],
  [#strong[(3)]],
  [#strong[(4)]],
  [#strong[(5)]],
  [#strong[(6)]],

  table.hline(stroke: 0.6pt),

  [#emph[Rev]],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.003 $], [#text(size: 7pt)[$ (-0.23) $]])],
  [],
  [],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.003 $], [#text(size: 7pt)[$ (-0.25) $]])],
  [],
  [#stack(dir: ttb, spacing: -1pt, [$ 0.000 $], [#text(size: 7pt)[$ (0.024) $]])],

  [#emph[Skew]],
  [],
  [#stack(dir: ttb, spacing: -1pt, [$ 0.008 $], [#text(size: 7pt)[$ (0.14) $]])],
  [],
  [],
  [#stack(dir: ttb, spacing: -1pt, [$ 0.006 $], [#text(size: 7pt)[$ (0.12) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.005 $], [#text(size: 7pt)[$ (-0.084) $]])],

  [#emph[Size]],
  [],
  [],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.29 $], [#text(size: 7pt)[$ (-6.06) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.27 $], [#text(size: 7pt)[$ (-5.40) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.28 $], [#text(size: 7pt)[$ (-6.03) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ -0.27 $], [#text(size: 7pt)[$ (-5.38) $]])],

  [#emph[Intercept]],
  [#stack(dir: ttb, spacing: -1pt, [$ 1.28 $], [#text(size: 7pt)[$ (5.54) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ 1.39 $], [#text(size: 7pt)[$ (5.86) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ 8.23 $], [#text(size: 7pt)[$ (6.48) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ 7.83 $], [#text(size: 7pt)[$ (5.82) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ 8.17 $], [#text(size: 7pt)[$ (6.47) $]])],
  [#stack(dir: ttb, spacing: -1pt, [$ 7.76 $], [#text(size: 7pt)[$ (5.79) $]])],

  table.hline(stroke: 0.4pt),

  [#emph[Rev 1-SD effect]],
  [$ -0.018 $],
  [],
  [],
  [$ -0.021 $],
  [],
  [$ 0.002 $],

  [#emph[Skew 1-SD effect]],
  [],
  [$ 0.007 $],
  [],
  [],
  [$ 0.006 $],
  [$ -0.005 $],

  [#emph[Size 1-SD effect]],
  [],
  [],
  [$ -0.33 $],
  [$ -0.32 $],
  [$ -0.33 $],
  [$ -0.31 $],

  [#emph[Avg. n]],
  [$ 247 $],
  [$ 247 $],
  [$ 245 $],
  [$ 245 $],
  [$ 245 $],
  [$ 245 $],
  [#emph[Months]],
  [$ 192 $],
  [$ 193 $],
  [$ 193 $],
  [$ 192 $],
  [$ 193 $],
  [$ 192 $],

  table.hline(stroke: 0.6pt),
)
]

As can be seen from the Fama-MacBeth regression table, size is the only statistically significant predictor of excess stock returns. Both short-term reversal and skewness have economically small effects and change their signs depending on the specification.
For example, the bivariate regression with skewness has a positive coefficient, while the full specification's skewness coefficient has a negative sign. Both are statistically insignificant, with Newey-West t-statistics of 0.14 and -0.084, respectively.

Short-term reversal demonstrates very similar behavior, being statistically insignificant and having little economic significance.

= Conclusion

In conclusion, size is the only robust characteristic to predict future excess returns. Both empirical approaches: portfolio analysis and the Fama-MacBeth regression lead us to this conclusion.
Smaller firms earn higher future excess returns than larger firms, which is known as a "size effect"; this result remains after the factor adjustment and in the Fama-MacBeth regression.

The evidence for short-term reversal is weaker. The portfolio sorts have a negative sign, consistent with our expectation, but the results are only significant for the medium-size firms. The effect is not stable across different weighting mechanisms, nor does the Fama-MacBeth regression support it.

The skewness results are the weakest ones. Despite the sign being consistent with our expectations, there are almost no significant results.

As a separate robustness check, in the Appendix we have included some additional results with different time-horizons for both skewness and short-term reversal. We present the 3-1 portfolios and the full specification Fama-MacBeth regression coefficients.
The estimates remain statistically insignificant but we also find them very sensitive to the time horizon, which is also consistent with the lecture results.

Overall, all of our results, despite being only a subsample of the S&P 500, still match the lecture expectations: size effect is the largest and the most significant, while there is limited robust evidence for the reversal and skewness variables.

= Appendix with additional results

The following robustness checks use alternative horizons for short-term reversal and skewness. The portfolio-sort table reports average 3-1 spreads and FFCPS-adjusted alphas. The Fama-MacBeth table reports full specifications only, with Size, one reversal measure, and one skewness measure included simultaneously. Entries are monthly percentage points, with Newey-West $t$-statistics in parentheses.

#set text(size: 8pt)

#block(breakable: false)[
#table(
  columns: (42pt, 36pt, 54pt, 54pt, 54pt, 54pt),
  inset: (x: 3pt, y: 2pt),
  align: (left, center, center, center, center, center),
  stroke: none,

  table.cell(colspan: 6, align: center)[#strong[Robust Portfolio Sorts: Average 3-1 Spreads]],
  table.hline(stroke: 0.6pt),

  [#emph[Factor]],
  [#emph[Horizon]],
  [#emph[EW 3-1]],
  [#emph[EW alpha]],
  [#emph[VW 3-1]],
  [#emph[VW alpha]],
  table.hline(stroke: 0.4pt),

  [Rev],
  [1m],
  [$-0.37$ #linebreak() #text(size: 6.5pt)[$(-1.98)$]],
  [$-0.45$ #linebreak() #text(size: 6.5pt)[$(-1.89)$]],
  [$-0.31$ #linebreak() #text(size: 6.5pt)[$(-1.52)$]],
  [$-0.42$ #linebreak() #text(size: 6.5pt)[$(-1.66)$]],
  [Rev],
  [3m],
  [$-0.18$ #linebreak() #text(size: 6.5pt)[$(-0.95)$]],
  [$-0.26$ #linebreak() #text(size: 6.5pt)[$(-1.21)$]],
  [$-0.02$ #linebreak() #text(size: 6.5pt)[$(-0.11)$]],
  [$-0.19$ #linebreak() #text(size: 6.5pt)[$(-0.76)$]],
  [Rev],
  [6m],
  [$-0.19$ #linebreak() #text(size: 6.5pt)[$(-1.15)$]],
  [$-0.32$ #linebreak() #text(size: 6.5pt)[$(-1.70)$]],
  [$-0.09$ #linebreak() #text(size: 6.5pt)[$(-0.50)$]],
  [$-0.25$ #linebreak() #text(size: 6.5pt)[$(-1.22)$]],
  [Rev],
  [12m],
  [$-0.10$ #linebreak() #text(size: 6.5pt)[$(-0.48)$]],
  [$-0.24$ #linebreak() #text(size: 6.5pt)[$(-0.80)$]],
  [$-0.19$ #linebreak() #text(size: 6.5pt)[$(-0.86)$]],
  [$-0.33$ #linebreak() #text(size: 6.5pt)[$(-1.06)$]],

  [Skew],
  [1m],
  [$-0.15$ #linebreak() #text(size: 6.5pt)[$(-1.23)$]],
  [$-0.11$ #linebreak() #text(size: 6.5pt)[$(-0.75)$]],
  [$-0.14$ #linebreak() #text(size: 6.5pt)[$(-0.98)$]],
  [$-0.11$ #linebreak() #text(size: 6.5pt)[$(-0.71)$]],
  [Skew],
  [3m],
  [$-0.03$ #linebreak() #text(size: 6.5pt)[$(-0.22)$]],
  [$0.00$ #linebreak() #text(size: 6.5pt)[$(0.01)$]],
  [$0.03$ #linebreak() #text(size: 6.5pt)[$(0.18)$]],
  [$0.03$ #linebreak() #text(size: 6.5pt)[$(0.18)$]],
  [Skew],
  [6m],
  [$-0.10$ #linebreak() #text(size: 6.5pt)[$(-0.68)$]],
  [$-0.03$ #linebreak() #text(size: 6.5pt)[$(-0.16)$]],
  [$-0.09$ #linebreak() #text(size: 6.5pt)[$(-0.56)$]],
  [$-0.01$ #linebreak() #text(size: 6.5pt)[$(-0.07)$]],
  [Skew],
  [12m],
  [$-0.00$ #linebreak() #text(size: 6.5pt)[$(-0.02)$]],
  [$0.01$ #linebreak() #text(size: 6.5pt)[$(0.04)$]],
  [$-0.13$ #linebreak() #text(size: 6.5pt)[$(-1.22)$]],
  [$-0.12$ #linebreak() #text(size: 6.5pt)[$(-1.01)$]],

  table.hline(stroke: 0.6pt),
)
]

#v(0.8em)

#block(breakable: false)[
#table(
  columns: (38pt, 38pt, 54pt, 54pt, 54pt),
  inset: (x: 3pt, y: 2pt),
  align: (left, left, center, center, center),
  stroke: none,

  table.cell(colspan: 5, align: center)[#strong[Robust Fama-MacBeth Full Specifications]],
  table.hline(stroke: 0.6pt),

  [#emph[Rev]],
  [#emph[Skew]],
  [#emph[Rev]],
  [#emph[Skew]],
  [#emph[Size]],
  table.hline(stroke: 0.4pt),

  [12m],
  [12m],
  [$0.004$ #linebreak() #text(size: 6.5pt)[$(1.12)$]],
  [$-0.060$ #linebreak() #text(size: 6.5pt)[$(-1.00)$]],
  [$-0.278$ #linebreak() #text(size: 6.5pt)[$(-5.60)$]],
  [12m],
  [1m],
  [$0.004$ #linebreak() #text(size: 6.5pt)[$(1.27)$]],
  [$0.004$ #linebreak() #text(size: 6.5pt)[$(0.07)$]],
  [$-0.279$ #linebreak() #text(size: 6.5pt)[$(-5.69)$]],
  [12m],
  [3m],
  [$0.004$ #linebreak() #text(size: 6.5pt)[$(1.25)$]],
  [$0.013$ #linebreak() #text(size: 6.5pt)[$(0.21)$]],
  [$-0.270$ #linebreak() #text(size: 6.5pt)[$(-5.56)$]],
  [12m],
  [6m],
  [$0.004$ #linebreak() #text(size: 6.5pt)[$(1.28)$]],
  [$-0.006$ #linebreak() #text(size: 6.5pt)[$(-0.10)$]],
  [$-0.276$ #linebreak() #text(size: 6.5pt)[$(-5.59)$]],

  [1m],
  [12m],
  [$-0.003$ #linebreak() #text(size: 6.5pt)[$(-0.27)$]],
  [$-0.000$ #linebreak() #text(size: 6.5pt)[$(-0.01)$]],
  [$-0.271$ #linebreak() #text(size: 6.5pt)[$(-5.26)$]],
  [1m],
  [1m],
  [$0.000$ #linebreak() #text(size: 6.5pt)[$(0.02)$]],
  [$-0.005$ #linebreak() #text(size: 6.5pt)[$(-0.08)$]],
  [$-0.272$ #linebreak() #text(size: 6.5pt)[$(-5.38)$]],
  [1m],
  [3m],
  [$-0.003$ #linebreak() #text(size: 6.5pt)[$(-0.21)$]],
  [$0.027$ #linebreak() #text(size: 6.5pt)[$(0.45)$]],
  [$-0.268$ #linebreak() #text(size: 6.5pt)[$(-5.32)$]],
  [1m],
  [6m],
  [$-0.003$ #linebreak() #text(size: 6.5pt)[$(-0.26)$]],
  [$0.034$ #linebreak() #text(size: 6.5pt)[$(0.57)$]],
  [$-0.267$ #linebreak() #text(size: 6.5pt)[$(-5.23)$]],

  [3m],
  [12m],
  [$-0.001$ #linebreak() #text(size: 6.5pt)[$(-0.14)$]],
  [$-0.005$ #linebreak() #text(size: 6.5pt)[$(-0.09)$]],
  [$-0.255$ #linebreak() #text(size: 6.5pt)[$(-5.01)$]],
  [3m],
  [1m],
  [$0.000$ #linebreak() #text(size: 6.5pt)[$(0.01)$]],
  [$-0.063$ #linebreak() #text(size: 6.5pt)[$(-1.23)$]],
  [$-0.252$ #linebreak() #text(size: 6.5pt)[$(-5.08)$]],
  [3m],
  [3m],
  [$-0.001$ #linebreak() #text(size: 6.5pt)[$(-0.17)$]],
  [$0.019$ #linebreak() #text(size: 6.5pt)[$(0.34)$]],
  [$-0.246$ #linebreak() #text(size: 6.5pt)[$(-4.89)$]],
  [3m],
  [6m],
  [$-0.001$ #linebreak() #text(size: 6.5pt)[$(-0.12)$]],
  [$0.031$ #linebreak() #text(size: 6.5pt)[$(0.50)$]],
  [$-0.251$ #linebreak() #text(size: 6.5pt)[$(-5.01)$]],

  [6m],
  [12m],
  [$0.002$ #linebreak() #text(size: 6.5pt)[$(0.45)$]],
  [$-0.014$ #linebreak() #text(size: 6.5pt)[$(-0.21)$]],
  [$-0.266$ #linebreak() #text(size: 6.5pt)[$(-5.20)$]],
  [6m],
  [1m],
  [$0.003$ #linebreak() #text(size: 6.5pt)[$(0.70)$]],
  [$-0.030$ #linebreak() #text(size: 6.5pt)[$(-0.55)$]],
  [$-0.264$ #linebreak() #text(size: 6.5pt)[$(-5.24)$]],
  [6m],
  [3m],
  [$0.002$ #linebreak() #text(size: 6.5pt)[$(0.50)$]],
  [$0.011$ #linebreak() #text(size: 6.5pt)[$(0.18)$]],
  [$-0.257$ #linebreak() #text(size: 6.5pt)[$(-5.10)$]],
  [6m],
  [6m],
  [$0.003$ #linebreak() #text(size: 6.5pt)[$(0.69)$]],
  [$0.008$ #linebreak() #text(size: 6.5pt)[$(0.12)$]],
  [$-0.262$ #linebreak() #text(size: 6.5pt)[$(-5.16)$]],

  table.hline(stroke: 0.6pt),
)
]
