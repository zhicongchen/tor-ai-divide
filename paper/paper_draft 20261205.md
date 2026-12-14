# Bridge Usage, ChatGPT Blocking, and WildChat Activity Under Censorship

# Abstract

This article asks whether country-level Tor bridge usage predicts activity in WildChat, a corpus of ChatGPT-style conversational AI interactions, and whether that association reflects service-specific censorship or a broader circumvention-capacity confound. I rebuild the analysis around Tor Metrics bridge-user estimates, raw WildChat country labels, Freedom House repression scores, World Bank controls, and a hand-coded table of ChatGPT blocking/restriction events. The resulting country-month panel contains 3,081 observations across 237 countries from April 2023 through April 2024; the main regression sample contains 1,098 observations across 102 countries after covariate coverage restrictions. The broad bridge-usage association is positive but statistically imprecise, and the bridge-by-repression interaction is also imprecise. The clearest model-based signal is a positive bridge-usage interaction for China after the March 2023 Great Firewall block, but this estimate is identified by a single state-blocked country and by a WildChat window that begins after the event. The evidence therefore leans only cautiously toward a censorship-specific interpretation and is best treated as exploratory. The current WildChat coverage does not support a clean pre/post China interrupted time-series design or the July 2024 OpenAI vendor-restriction DID. A complementary cross-section from the Anthropic Economic Index (AEI), which reports Claude usage per capita for 121 countries in April-May 2026, adds two findings. First, among 118 Claude-supported countries, where Claude is not blocked, bridge users per capita strongly predict Claude usage (`b = 0.342`, 95% CI `[0.245, 0.438]`) net of repression and internet penetration, with no bridge-by-repression interaction. Between countries, bridge usage therefore behaves partly as a marker of general digital capacity, which supports the paper's reliance on within-country designs. Second, none of the 13 Claude-unsupported regions appears in AEI, yet 12 of them appear in WildChat and account for 34% of its country-attributed conversations. Vendor-geofenced usage data are blind to the populations where circumvention matters most.

**Keywords**: Tor bridges, WildChat, ChatGPT, Claude, Anthropic Economic Index, censorship, circumvention, political repression

# Introduction

Does a country's use of Tor bridges predict observed use of conversational AI systems such as ChatGPT? The question matters because bridge usage is not just another measure of internet adoption. Bridges are designed for contexts where ordinary access to the Tor network may be blocked or risky. If bridge usage predicts WildChat activity, that association could reflect populations working around service-specific censorship. But it could also reflect a less specific confound: countries with more technically capable circumvention users may show up in any blocked Western service, whether or not the target service is AI-specific.

This paper therefore reframes the earlier Tor-WildChat analysis around two competing mechanisms. The censorship-specific mechanism expects the bridge-WildChat relationship to be concentrated where ChatGPT/OpenAI access itself is blocked or restricted. The circumvention-capacity mechanism expects bridge usage to proxy for general technical capacity and to predict WildChat activity even where ChatGPT is not specifically blocked.

The updated design separates three theoretically distinct access restrictions. The China Great Firewall block is coded as state censorship and is the main theoretically relevant case. OpenAI's July 2024 restriction of unsupported regions is coded separately as a vendor restriction, not a government censorship event. Italy's March-April 2023 privacy suspension is coded as a regulatory block and used as a placebo contrast. These events should not be collapsed into one treatment variable because they involve different actors, mechanisms, and interpretive stakes.

The WildChat panel cannot by itself tell how much of a bridge-AI association would exist without any service-specific blocking. To provide that unblocked baseline, I add a second AI-usage source: the Anthropic Economic Index (AEI), which publishes country-level Claude usage for April and May 2026. AEI complements WildChat in two ways. Within countries where Anthropic offers Claude, the service is not blocked, so any bridge-Claude association there must come from something other than circumventing a block on Claude, such as general technical capacity or digital sophistication. And because Anthropic geofences Claude in a set of unsupported regions, including mainland China, Hong Kong, Macau, Russia, Iran, and North Korea, AEI is a vendor-restricted AI trace. Its blind spots can be compared directly with WildChat's coverage of the same regions.

# Data and Measurement

## WildChat

WildChat activity is rebuilt from `rawdata/wildchat_all.jsonl`. The processing script streams the JSONL file line by line and retains only top-level metadata needed for aggregation: conversation hash, timestamp, country, language, and turn count. This avoids loading nested conversation and moderation fields into R. The raw file contains 837,989 rows. Country matching resolves 833,568 rows and leaves 4,421 rows unmatched. The matched WildChat data cover April 2023 through April 2024 and 112 countries with observed WildChat activity.

WildChat's country field is used as provided in the corpus and is likely IP-derived. This is conceptually important: after a state block, traffic attributed to China may already reflect some circumvention layer. The analysis therefore treats WildChat as a platform-specific country-month trace, not as a representative measure of national AI adoption or as proof of uncircumvented domestic access.

## Bridge Usage

The main circumvention measure is Tor Metrics bridge users from `rawdata/userstats-bridge-country.csv`, aggregated to monthly country averages. Bridge usage replaces the earlier relay-user measure because bridges are more directly relevant to censorship circumvention.

## Political and Structural Covariates

Political repression is measured with Freedom House country-year scores already cached in the project. I construct `repression_score = 100 - freedom_total`, so higher values indicate less freedom, and standardize it for interaction models. World Bank controls are merged from local CSVs for internet penetration, population, and trade openness. Population is logged and also used to construct per-capita bridge and WildChat rates.

## Blocking Events

The blocking table is written to `analysis/tor/blocking_events.csv` and preserves the mechanism distinction:

| Country/region | Date | Actor | Mechanism |
|:---|:---:|:---|:---|
| Mainland China | 2023-03-02 | Chinese government / Great Firewall | state block |
| Mainland China, Hong Kong, Macau, Russia, Iran, North Korea | 2024-07-09 | OpenAI | vendor restriction |
| Italy | 2023-03-31 to 2023-04-28 | Italian Data Protection Authority | regulatory block/unblock |

The China state block is coded from March 2023 onward. The OpenAI vendor restriction is coded from July 2024 onward, but the current WildChat data end in April 2024, so the vendor DID is not estimable. Italy's regulatory block is coded in the April 2023 monthly cell because the block spans the end of March through most of April.

## Anthropic Economic Index

The AEI release of 2026-06-26 (Massenkoff et al., 2026; stored at `rawdata/anthropic_economic_index/release-2026-06-26.zip`) reports Claude.ai usage (Free, Pro, and Max plans, including Cowork) aggregated by calendar month and geography. I use the country-level rows for April 2026 (114 countries) and May 2026 (121 countries), averaging the two months. The main outcome is the Anthropic Usage Index (`usage_per_capita_index`): a country's share of Claude usage divided by its share of the world's working-age population, where 1.0 means usage proportional to population. I also use the country-level use-case shares (work, personal, coursework) and the shares of two major request topics that bear on privacy and security: "Existential, Relational, and Emotional Support" and "Cybersecurity & Threat Detection". AEI publishes a country only if it meets Anthropic's aggregation thresholds and a minimum sample size. A missing country therefore means not published, not necessarily zero use. The 1P API file is global-only and is not used.

Claude access status is coded from Anthropic's Supported Regions Policy (https://www.anthropic.com/supported-countries, accessed 2026-12-05). Thirteen regions observed in the Tor or WildChat data are not on the supported list: mainland China, Hong Kong, Macau, Russia, Iran, North Korea, Belarus, Cuba, Syria, Venezuela, Afghanistan, Myanmar, and Yemen. The policy version consulted postdates the AEI window, so access status for marginal cases may have differed in April-May 2026. That no unsupported region appears in AEI is consistent with the coding.

The AEI cross-section is linked to three other sources. The first is Tor Metrics bridge users, as the mean daily users in April-May 2026, scaled per million population. The second is the Freedom in the World 2025 edition (`repression_score = 100 - freedom_total`, standardized). The third is World Bank internet penetration, population, and income group, using the most recent available year. For cross-platform comparisons, each country's WildChat conversations are summed over April 2023-April 2024 and scaled per million population. Because WildChat and AEI cover different periods, WildChat models are re-estimated with a period-matched bridge measure (mean daily bridge users, April 2023-April 2024). The two bridge measures correlate at `r = 0.97` across countries. The linked cross-section contains 199 countries and territories; 179 have complete covariates.

# Methods

The updated panel contains 3,081 country-month observations across 237 countries from April 2023 through April 2024. The main regression sample contains 1,098 observations across 102 countries after requiring bridge usage, Freedom House repression, internet penetration, and population coverage.

The baseline fixed-effects model is:

$$
\log(1 + WildChat_{ct}) =
\alpha_c + \gamma_t + \beta_1 \log(1 + BridgeUsers_{ct}) +
\beta_2 Repression_{cy} + X_{cy}\theta + \epsilon_{ct}
$$

where country fixed effects absorb stable cross-national differences and month fixed effects absorb global shocks. Standard errors are clustered by country.

The first mechanism test adds a bridge-by-repression interaction:

$$
\log(1 + WildChat_{ct}) =
\alpha_c + \gamma_t + \beta_1 Bridge_{ct} +
\beta_2 Repression_{cy} +
\beta_3 Bridge_{ct} \times Repression_{cy} +
X_{cy}\theta + \epsilon_{ct}
$$

The main blocking-status model adds state-block moderation:

$$
\log(1 + WildChat_{ct}) =
\alpha_c + \gamma_t +
Bridge_{ct} \times Repression_{cy} \times StateBlocked_{ct} +
X_{cy}\theta + \epsilon_{ct}
$$

Because only China is a confirmed clean state-block case, this model is inherently fragile. With country fixed effects, the level indicator for state-blocked status is collinear, and the three-way term is also collinear in the observed window. The estimable China-specific signal is the bridge-usage slope shift for state-blocked observations.

The planned event-study designs are implemented as plotting outputs where data exist, but causal pre/post tests are not estimated because WildChat starts in April 2023. That start date is after both the March 2 China block and the March 31 Italy suspension onset. The July 2024 vendor-restriction DID is not estimable because the WildChat data end in April 2024.

## Cross-Platform AEI Design

The AEI component is a cross-sectional design with heteroskedasticity-robust standard errors. For Claude-supported countries published in AEI, I estimate:

$$
\log(AUI_c) = \alpha + \beta_1 \log(1 + BridgePM_c) + \beta_2 Repression_c +
\beta_3 \log(1 + BridgePM_c) \times Repression_c + X_c\theta + \epsilon_c
$$

where $AUI_c$ is the Anthropic Usage Index, $BridgePM_c$ is bridge users per million, and $X_c$ contains internet penetration and log population. A robustness specification adds World Bank income-group fixed effects as a proxy for national income. If bridge usage were relevant to AI use only where the AI service itself is censored, $\beta_1$ should be near zero in this sample, because Claude is not blocked in any of these countries. A clearly positive $\beta_1$ instead indicates that, between countries, bridge usage also tracks general digital capacity.

The same specification is then estimated with log WildChat conversations per million as the outcome, on the identical country sample. It is estimated again with $\log(AUI_c)$ as an added control, which tests whether bridge usage predicts WildChat activity beyond general AI demand as proxied by Claude adoption. A final WildChat model pools Claude-supported and unsupported countries and interacts bridge usage with an unsupported-region indicator. Linear probability models compare which supported countries are published in AEI with which are observed in WildChat.

These cross-sectional estimates do not have the country fixed effects of the main panel. They are informative about between-country confounding, not about within-country change.

# Results

## Data Coverage

The rebuilt panel improves the data architecture but also clarifies hard limits. WildChat covers April 2023 through April 2024, not the full event-study window required by the design. North Korea has bridge observations but no matched WildChat rows. The vendor-restriction event on July 9, 2024 falls outside the available WildChat period. Consequently, the strongest causal designs in the proposed research design cannot yet be run from the current raw file.

## Baseline and Interaction Models

The baseline bridge coefficient is positive but imprecise: `log_bridge_users` predicts logged WildChat conversations with `b = 0.380`, 95% CI `[-0.295, 1.055]`. The repression coefficient is also imprecise (`b = -5.088`, 95% CI `[-17.064, 6.889]`).

Adding the bridge-by-repression interaction does not produce a clear general repression mechanism. The bridge coefficient remains positive but imprecise (`b = 0.372`, 95% CI `[-0.330, 1.074]`), and the interaction is positive but crosses zero (`b = 0.221`, 95% CI `[-0.332, 0.774]`). This does not support the strong version of the circumvention-capacity mechanism, which would predict a robust bridge-WildChat association across high-repression settings regardless of ChatGPT-specific blocking.

In the state-block interaction model, the general bridge-by-repression term remains imprecise (`b = 0.117`, 95% CI `[-0.433, 0.666]`). The China state-block bridge-slope shift is positive and statistically clear (`b = 1.719`, 95% CI `[0.869, 2.568]`). This pattern is consistent with the censorship-specific mechanism, but only in a descriptive and exploratory sense because the estimate is identified by China alone and the available WildChat data begin after the block.

Table 1 is generated in `analysis/tor/bridge_blocking_regression_tables.tex`.

## Subgroup Comparison

The subgroup coefficient plot is generated at:

![Figure 1. Bridge-WildChat coefficients by subgroup.](analysis/tor/bridge_subgroup_coefficients.png)

The state-blocked subgroup regression cannot be estimated with the specified country and month fixed effects because all state-blocked observations belong to China and become fixed-effect singletons. The two estimable comparison groups are both imprecise:

| Subgroup | Bridge coefficient | 95% CI |
|:---|---:|:---|
| High repression, not state-blocked | 0.234 | [-0.447, 0.915] |
| Low repression, not state-blocked | 0.386 | [-0.758, 1.531] |

This split does not show a robust bridge-WildChat relationship outside the China state-block context.

## China and Italy Event Plots

The China event plot is generated at:

![Figure 2. China bridge and WildChat series around the state-block date.](analysis/tor/china_bridge_wildchat_event.png)

The plot marks March 2023 but contains only post-event WildChat observations. It is therefore descriptive: it can show post-block co-movement but cannot estimate a pre/post interrupted time-series effect.

The Italy placebo plot is generated at:

![Figure 3. Italy bridge and WildChat series around the regulatory suspension.](analysis/tor/italy_bridge_wildchat_placebo.png)

Italy's April 2023 WildChat count is observed during the regulatory block month, but there is no March 2023 WildChat pre-period. Bridge usage in Italy is comparatively stable across the observed months, which is directionally consistent with the expectation that a short privacy-law suspension in a democracy would not induce bridge-based circumvention. This remains a descriptive placebo rather than a formal interrupted time-series test.

## Cross-Platform Evidence from the Anthropic Economic Index

### Coverage: vendor geofencing removes the circumvention-relevant countries

Table 2 compares coverage across the two AI traces. Of the 13 Claude-unsupported regions, 12 appear in WildChat and none appears in AEI. North Korea is absent from both. These 12 regions account for 279,526 of the 813,980 WildChat conversations attributed to countries with population data (34.3%). Russia (113,415), mainland China (100,606), and Hong Kong (46,802) are the largest. The same 13 regions account for 58.5% of mean daily Tor bridge users worldwide in April-May 2026, mostly because of Russia.

| Claude access status | Countries | Observed in WildChat | Published in AEI | Share of WildChat conversations | Share of bridge users |
|:---|---:|---:|---:|---:|---:|
| Claude supported | 184 | 98 | 120 | 65.7% | 41.5% |
| Claude unsupported | 13 | 12 | 0 | 34.3% | 58.5% |

*Table 2. AI-trace coverage by Claude access status. Counts exclude Taiwan and Vatican City, which lack World Bank population data. Taiwan is published in AEI (so AEI covers 121 countries in total) and has 11,893 WildChat conversations.*

Among the 169 supported countries with complete covariates, AEI publication depends mainly on population and internet penetration. Bridge usage per capita does not clearly predict it (`b = 0.042`, 95% CI `[-0.012, 0.096]`). Being observed in WildChat, by contrast, is predicted by bridge usage (`b = 0.106`, 95% CI `[0.049, 0.162]`) given the same controls. In other words, WildChat's footprint leans toward high-bridge countries even where no AI service is blocked, while AEI's footprint is set mainly by country size.

![Figure 4. WildChat activity and period-matched bridge usage, by Claude access status.](analysis/aei/aei_wildchat_coverage_scatter.png)

Figure 4 shows that the unsupported regions are spread across the bridge-WildChat distribution. Hong Kong, Russia, and Belarus have high WildChat activity per capita, while China's per-capita figure is moderate because of its population size. In a pooled WildChat model, the bridge slope does not differ clearly for unsupported regions (interaction `b = -0.259`, 95% CI `[-0.918, 0.400]`; with period-matched bridge usage `b = -0.577`, 95% CI `[-1.198, 0.044]`). With period-matched bridge usage, unsupported regions show higher WildChat activity than their covariates predict (`b = 1.877`, 95% CI `[0.264, 3.489]`). With the 2026 bridge measure this level difference is imprecise (`b = 1.471`, 95% CI `[-0.273, 3.215]`).

### Bridge usage predicts Claude usage where Claude is not blocked

![Figure 5. Claude usage per capita (AEI) and Tor bridge usage, Claude-supported countries.](analysis/aei/aei_bridge_claude_scatter.png)

Table 3 reports the Claude models for the 118 Claude-supported countries with AEI data and complete covariates. Bridge users per capita and the Anthropic Usage Index are highly correlated (`r = 0.86`; Figure 5). The association survives adjustment.

| Model | Bridge coefficient | 95% CI | Repression | Bridge x repression | R² |
|:---|---:|:---|:---|:---|---:|
| (1) Bridge + internet + population | 0.473 | [0.379, 0.567] | — | — | 0.82 |
| (2) + repression | 0.342 | [0.245, 0.438] | -0.345 [-0.465, -0.225] | — | 0.87 |
| (3) + bridge x repression | 0.388 | [0.243, 0.534] | -0.491 [-0.758, -0.224] | 0.058 [-0.049, 0.164] | 0.87 |
| (4) (3) + income-group FE | 0.337 | [0.218, 0.457] | -0.509 [-0.772, -0.246] | 0.091 [-0.006, 0.188] | 0.89 |

*Table 3. Outcome: log Anthropic Usage Index. N = 118. Heteroskedasticity-robust 95% CIs. Full output in `analysis/aei/aei_regression_tables.tex`.*

With repression and internet penetration held constant, a one-unit increase in log bridge users per million goes with about 41% higher Claude usage per capita (exp(0.342) = 1.41). Claude is not blocked in any of these countries, so this association cannot reflect circumvention of a block on Claude. Bridge usage instead proxies for general digital capacity, the confound that the circumvention-capacity mechanism names. Repression is independently and negatively associated with Claude usage. The bridge-by-repression interaction is small and imprecise, as it is in the main WildChat panel. Bridge usage is not more predictive of AI use in repressive settings when the AI service is open.

### Bridge usage predicts WildChat beyond general AI demand

On the same 118 countries, bridge usage predicts WildChat activity more steeply than it predicts Claude usage (`b = 1.056`, 95% CI `[0.710, 1.403]`). It remains predictive after controlling for the Anthropic Usage Index as a proxy for general AI demand (`b = 0.718`, 95% CI `[0.367, 1.069]`; Claude usage `b = 0.873`, 95% CI `[0.370, 1.376]`). Results with the period-matched bridge measure are nearly identical (`b = 1.083` without and `b = 0.684` with the Claude control). The bridge-by-repression interaction is again null for WildChat (`b = 0.065`, 95% CI `[-0.233, 0.364]`).

Thus about a third of the cross-sectional bridge-WildChat gradient can be attributed to the general AI-adoption gradient that Claude also follows. The remaining two thirds are specific to WildChat. One plausible reason is that WildChat was a free, account-free gateway to OpenAI models. It therefore attracted users facing access frictions, such as payment, account, or regional barriers, that are more common among circumvention-capable populations. This remainder is a between-country association, not evidence of censorship circumvention, but it is consistent with WildChat recording access-constrained demand that Claude telemetry does not.

### Composition of Claude use

Exploratory composition models (the composition table in `analysis/aei/aei_regression_tables.tex`) show that higher-bridge countries use Claude more for personal purposes (`b = 3.72` percentage points, 95% CI `[2.79, 4.64]`) and less for coursework (`b = -3.71`, 95% CI `[-5.10, -2.32]`), with no difference in work use. Their share of emotional-support requests is also higher (`b = 0.30`, 95% CI `[0.15, 0.45]`). Repression, not bridge usage, is associated with a higher share of cybersecurity requests (`b = 0.13` per SD, 95% CI `[0.05, 0.21]`, N = 83). These patterns are descriptive. They suggest that the bridge-capacity gradient is also a gradient from instrumental, study-oriented AI use toward personal use, which is consistent with bridge usage tracking digital maturity rather than a censorship-specific need.

# Discussion

The updated evidence is more cautious than the earlier relay-user analysis. There is no clear general bridge-WildChat association and no robust bridge-by-repression pattern across all high-repression contexts. The strongest signal appears when China state-block status moderates the bridge slope. That pattern leans toward the censorship-specific mechanism: bridge usage appears more relevant in the one setting where ChatGPT was cleanly and directly blocked by a state actor.

The evidence does not decisively reject the circumvention-capacity mechanism. The current panel is short, the clean state-censorship treatment is essentially China-only, and the model cannot provide broad cross-country leverage on state blocking. What the analysis does show is that a generic repression interaction is not enough. The mechanism test needs explicit blocking status, mechanism-specific treatment coding, and stronger event coverage.

The main substantive revision is therefore conceptual as much as statistical. Bridge usage should not be treated as a generic Tor adoption indicator. It is closer to an indicator of circumvention infrastructure. But the meaning of that infrastructure depends on the access regime: state censorship, platform-side geofencing, and regulatory suspension are different mechanisms and should be analyzed separately.

The AEI evidence sharpens this interpretation in three ways. First, it shows that the circumvention-capacity confound is real between countries. Bridge usage strongly predicts the use of an AI service that is not blocked anywhere in the sample. Any pooled cross-national correlation between bridge usage and AI activity would therefore overstate the censorship-specific channel, which is why the main analysis relies on country fixed effects and within-country variation. Second, the absence of a bridge-by-repression interaction for Claude matches the WildChat panel. Repression does not make bridge usage more predictive of AI use in general, so the China-specific signal in the WildChat panel does not appear to be a generic repression effect. Third, vendor geofencing produces a systematic blind spot. The regions where ChatGPT and Claude are restricted, and where most bridge users are, are absent from first-party usage statistics such as AEI. Third-party gateways like WildChat do record them. Research on AI adoption under censorship cannot rely on vendor-published usage indices alone, because those indices exclude the populations whose circumvention behavior is at issue.

# Limitations

Five limitations are central.

First, the current WildChat raw file covers April 2023 through April 2024. It starts after the China GFW block and after the Italy privacy suspension onset, and it ends before the July 2024 OpenAI vendor restriction. The full event-study and vendor-DID portions of the design require additional WildChat coverage.

Second, there is only one confirmed clean state-censorship case: China. The China interaction is theoretically important but should not be generalized as a cross-national causal estimate.

Third, WildChat country labels are likely IP-derived. Post-block observations attributed to China may already imply some circumvention. This is substantively relevant, not a nuisance detail.

Fourth, the World Bank and Freedom House merges reduce the regression sample to 1,098 observations across 102 countries. Coverage decisions and missing covariates should be documented in any final submission.

Fifth, the AEI component is a two-month cross-section from 2026, two years after the WildChat window. It supports between-country comparisons but not within-country or event-based inference. AEI geography, like WildChat's, is assigned by the platform and is likely network-location based. Users in unsupported regions who reach Claude through VPNs or Tor would be attributed to their exit countries, which slightly inflates supported-country usage and hides circumvention. The Claude access coding relies on a policy page that postdates the AEI window, and the models control for income only through World Bank income groups, not GDP per capita.

# Data and Code Outputs

The refactored workflow separates raw-data processing from statistical analysis.

Python ETL:

`python analysis/tor/bridge_blocking_processing.py`

R analysis:

`Rscript analysis/tor/bridge_blocking_analysis.R`

Generated outputs:

- `analysis/tor/panel_data_wildchat_country_month_raw.csv`
- `analysis/tor/panel_data_bridge_country_month.csv`
- `analysis/tor/country_month_bridge_wildchat_panel.csv`
- `analysis/tor/blocking_events.csv`
- `analysis/tor/panel_data_quality.json`
- `analysis/tor/bridge_blocking_results.json`
- `analysis/tor/bridge_blocking_regression_tables.tex`
- `analysis/tor/bridge_subgroup_coefficients.png`
- `analysis/tor/china_bridge_wildchat_event.png`
- `analysis/tor/italy_bridge_wildchat_placebo.png`

AEI cross-platform extension (run from the project root after the bridge-blocking ETL, which produces `analysis/tor/panel_data_wildchat_country_month_raw.csv`):

`python analysis/aei/aei_processing.py`

`Rscript analysis/aei/aei_analysis.R`

- `analysis/aei/aei_country_month_overall.csv`
- `analysis/aei/aei_country_cross_section.csv`
- `analysis/aei/aei_quality.json`
- `analysis/aei/aei_results.json`
- `analysis/aei/aei_regression_tables.tex`
- `analysis/aei/aei_bridge_claude_scatter.png`
- `analysis/aei/aei_wildchat_coverage_scatter.png`

# References

Chen, Z., Jardine, E., Liu, X. F., & Zhu, J. J. H. (2024). Seeking anonymity on the Internet: The knowledge accumulation process and global usage of the Tor network. *New Media & Society, 26*(2), 1074-1095.

Dingledine, R., Mathewson, N., & Syverson, P. (2004). Tor: The second-generation onion router. In *Proceedings of the 13th USENIX Security Symposium* (pp. 303-320). USENIX Association.

Anthropic. (2026). *Supported regions policy*. Anthropic. https://www.anthropic.com/supported-countries

Freedom House. (2024). *Freedom in the World country and territory ratings and statuses* [Dataset]. Freedom House. https://freedomhouse.org/report/freedom-world

Jardine, E. (2018a). Privacy, censorship, data breaches and internet freedom: Global concern with the Tor anonymity network. *New Media & Society, 20*(4), 1561-1571.

Jardine, E. (2018b). Tor, what is it good for? Political repression and the use of online anonymity-granting technologies. *New Media & Society, 20*(2), 435-452.

Jardine, E., Lindner, A. M., & Owenson, G. (2020). The potential harms of the Tor anonymity network cluster disproportionately in free countries. *Proceedings of the National Academy of Sciences, 117*(50), 31716-31721.

Massenkoff, M., Lyubich, E., Sacher, S., Hitzig, Z., Zhang, S., Heller, R., & McCrory, P. (2026). *Anthropic Economic Index report: Cadences* [Report and dataset, release 2026-06-26]. Anthropic. https://www.anthropic.com/research/economic-index-june-2026-report

The Tor Project. (2024). *Tor Metrics: Bridge users by country* [Dataset]. Tor Metrics. https://metrics.torproject.org/userstats-bridge-country.html

World Bank. (2024). *World Development Indicators* [Dataset]. World Bank. https://databank.worldbank.org/source/world-development-indicators
