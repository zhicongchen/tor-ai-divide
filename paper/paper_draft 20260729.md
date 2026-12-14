# Bridge Usage, ChatGPT Blocking, and WildChat Activity Under Censorship

# Abstract

This article asks whether country-level Tor bridge usage predicts activity in WildChat, a corpus of ChatGPT-style conversational AI interactions, and whether that association reflects service-specific censorship or a broader circumvention-capacity confound. I rebuild the analysis around Tor Metrics bridge-user estimates, raw WildChat country labels, Freedom House repression scores, World Bank controls, and a hand-coded table of ChatGPT blocking/restriction events. The resulting country-month panel contains 3,081 observations across 237 countries from April 2023 through April 2024; the main regression sample contains 1,098 observations across 102 countries after covariate coverage restrictions. The broad bridge-usage association is positive but statistically imprecise, and the bridge-by-repression interaction is also imprecise. The clearest model-based signal is a positive bridge-usage interaction for China after the March 2023 Great Firewall block, but this estimate is identified by a single state-blocked country and by a WildChat window that begins after the event. The evidence therefore leans only cautiously toward a censorship-specific interpretation and is best treated as exploratory. The current WildChat coverage does not support a clean pre/post China interrupted time-series design or the July 2024 OpenAI vendor-restriction DID.

**Keywords**: Tor bridges, WildChat, ChatGPT, censorship, circumvention, political repression

# Introduction

Does a country's use of Tor bridges predict observed use of conversational AI systems such as ChatGPT? The question matters because bridge usage is not just another measure of internet adoption. Bridges are designed for contexts where ordinary access to the Tor network may be blocked or risky. If bridge usage predicts WildChat activity, that association could reflect populations working around service-specific censorship. But it could also reflect a less specific confound: countries with more technically capable circumvention users may show up in any blocked Western service, whether or not the target service is AI-specific.

This paper therefore reframes the earlier Tor-WildChat analysis around two competing mechanisms. The censorship-specific mechanism expects the bridge-WildChat relationship to be concentrated where ChatGPT/OpenAI access itself is blocked or restricted. The circumvention-capacity mechanism expects bridge usage to proxy for general technical capacity and to predict WildChat activity even where ChatGPT is not specifically blocked.

The updated design separates three theoretically distinct access restrictions. The China Great Firewall block is coded as state censorship and is the main theoretically relevant case. OpenAI's July 2024 restriction of unsupported regions is coded separately as a vendor restriction, not a government censorship event. Italy's March-April 2023 privacy suspension is coded as a regulatory block and used as a placebo contrast. These events should not be collapsed into one treatment variable because they involve different actors, mechanisms, and interpretive stakes.

# Data and Measurement

## WildChat

WildChat activity is rebuilt from `codes/rawdata/wildchat_all.jsonl`. The processing script streams the JSONL file line by line and retains only top-level metadata needed for aggregation: conversation hash, timestamp, country, language, and turn count. This avoids loading nested conversation and moderation fields into R. The raw file contains 837,989 rows. Country matching resolves 833,568 rows and leaves 4,421 rows unmatched. The matched WildChat data cover April 2023 through April 2024 and 112 countries with observed WildChat activity.

WildChat's country field is used as provided in the corpus and is likely IP-derived. This is conceptually important: after a state block, traffic attributed to China may already reflect some circumvention layer. The analysis therefore treats WildChat as a platform-specific country-month trace, not as a representative measure of national AI adoption or as proof of uncircumvented domestic access.

## Bridge Usage

The main circumvention measure is Tor Metrics bridge users from `codes/rawdata/userstats-bridge-country.csv`, aggregated to monthly country averages. Bridge usage replaces the earlier relay-user measure because bridges are more directly relevant to censorship circumvention.

## Political and Structural Covariates

Political repression is measured with Freedom House country-year scores already cached in the project. I construct `repression_score = 100 - freedom_total`, so higher values indicate less freedom, and standardize it for interaction models. World Bank controls are merged from local CSVs for internet penetration, population, and trade openness. Population is logged and also used to construct per-capita bridge and WildChat rates.

## Blocking Events

The blocking table is written to `codes/blocking_events.csv` and preserves the mechanism distinction:

| Country/region | Date | Actor | Mechanism |
|:---|:---:|:---|:---|
| Mainland China | 2023-03-02 | Chinese government / Great Firewall | state block |
| Mainland China, Hong Kong, Macau, Russia, Iran, North Korea | 2024-07-09 | OpenAI | vendor restriction |
| Italy | 2023-03-31 to 2023-04-28 | Italian Data Protection Authority | regulatory block/unblock |

The China state block is coded from March 2023 onward. The OpenAI vendor restriction is coded from July 2024 onward, but the current WildChat data end in April 2024, so the vendor DID is not estimable. Italy's regulatory block is coded in the April 2023 monthly cell because the block spans the end of March through most of April.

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

# Results

## Data Coverage

The rebuilt panel improves the data architecture but also clarifies hard limits. WildChat covers April 2023 through April 2024, not the full event-study window required by the design. North Korea has bridge observations but no matched WildChat rows. The vendor-restriction event on July 9, 2024 falls outside the available WildChat period. Consequently, the strongest causal designs in the proposed research design cannot yet be run from the current raw file.

## Baseline and Interaction Models

The baseline bridge coefficient is positive but imprecise: `log_bridge_users` predicts logged WildChat conversations with `b = 0.380`, 95% CI `[-0.295, 1.055]`. The repression coefficient is also imprecise (`b = -5.088`, 95% CI `[-17.064, 6.889]`).

Adding the bridge-by-repression interaction does not produce a clear general repression mechanism. The bridge coefficient remains positive but imprecise (`b = 0.372`, 95% CI `[-0.330, 1.074]`), and the interaction is positive but crosses zero (`b = 0.221`, 95% CI `[-0.332, 0.774]`). This does not support the strong version of the circumvention-capacity mechanism, which would predict a robust bridge-WildChat association across high-repression settings regardless of ChatGPT-specific blocking.

In the state-block interaction model, the general bridge-by-repression term remains imprecise (`b = 0.117`, 95% CI `[-0.433, 0.666]`). The China state-block bridge-slope shift is positive and statistically clear (`b = 1.719`, 95% CI `[0.869, 2.568]`). This pattern is consistent with the censorship-specific mechanism, but only in a descriptive and exploratory sense because the estimate is identified by China alone and the available WildChat data begin after the block.

Table 1 is generated in `codes/bridge_blocking_regression_tables.tex`.

## Subgroup Comparison

The subgroup coefficient plot is generated at:

![Figure 1. Bridge-WildChat coefficients by subgroup.](codes/bridge_subgroup_coefficients.png)

The state-blocked subgroup regression cannot be estimated with the specified country and month fixed effects because all state-blocked observations belong to China and become fixed-effect singletons. The two estimable comparison groups are both imprecise:

| Subgroup | Bridge coefficient | 95% CI |
|:---|---:|:---|
| High repression, not state-blocked | 0.234 | [-0.447, 0.915] |
| Low repression, not state-blocked | 0.386 | [-0.758, 1.531] |

This split does not show a robust bridge-WildChat relationship outside the China state-block context.

## China and Italy Event Plots

The China event plot is generated at:

![Figure 2. China bridge and WildChat series around the state-block date.](codes/china_bridge_wildchat_event.png)

The plot marks March 2023 but contains only post-event WildChat observations. It is therefore descriptive: it can show post-block co-movement but cannot estimate a pre/post interrupted time-series effect.

The Italy placebo plot is generated at:

![Figure 3. Italy bridge and WildChat series around the regulatory suspension.](codes/italy_bridge_wildchat_placebo.png)

Italy's April 2023 WildChat count is observed during the regulatory block month, but there is no March 2023 WildChat pre-period. Bridge usage in Italy is comparatively stable across the observed months, which is directionally consistent with the expectation that a short privacy-law suspension in a democracy would not induce bridge-based circumvention. This remains a descriptive placebo rather than a formal interrupted time-series test.

# Discussion

The updated evidence is more cautious than the earlier relay-user analysis. There is no clear general bridge-WildChat association and no robust bridge-by-repression pattern across all high-repression contexts. The strongest signal appears when China state-block status moderates the bridge slope. That pattern leans toward the censorship-specific mechanism: bridge usage appears more relevant in the one setting where ChatGPT was cleanly and directly blocked by a state actor.

The evidence does not decisively reject the circumvention-capacity mechanism. The current panel is short, the clean state-censorship treatment is essentially China-only, and the model cannot provide broad cross-country leverage on state blocking. What the analysis does show is that a generic repression interaction is not enough. The mechanism test needs explicit blocking status, mechanism-specific treatment coding, and stronger event coverage.

The main substantive revision is therefore conceptual as much as statistical. Bridge usage should not be treated as a generic Tor adoption indicator. It is closer to an indicator of circumvention infrastructure. But the meaning of that infrastructure depends on the access regime: state censorship, platform-side geofencing, and regulatory suspension are different mechanisms and should be analyzed separately.

# Limitations

Four limitations are central.

First, the current WildChat raw file covers April 2023 through April 2024. It starts after the China GFW block and after the Italy privacy suspension onset, and it ends before the July 2024 OpenAI vendor restriction. The full event-study and vendor-DID portions of the design require additional WildChat coverage.

Second, there is only one confirmed clean state-censorship case: China. The China interaction is theoretically important but should not be generalized as a cross-national causal estimate.

Third, WildChat country labels are likely IP-derived. Post-block observations attributed to China may already imply some circumvention. This is substantively relevant, not a nuisance detail.

Fourth, the World Bank and Freedom House merges reduce the regression sample to 1,098 observations across 102 countries. Coverage decisions and missing covariates should be documented in any final submission.

# Data and Code Outputs

The refactored workflow separates raw-data processing from statistical analysis.

Python ETL:

`python3 codes/bridge_blocking_processing.py`

R analysis:

`Rscript codes/bridge_blocking_analysis.R`

Generated outputs:

- `codes/panel_data_wildchat_country_month_raw.csv`
- `codes/panel_data_bridge_country_month.csv`
- `codes/country_month_bridge_wildchat_panel.csv`
- `codes/blocking_events.csv`
- `codes/panel_data_quality.json`
- `codes/bridge_blocking_results.json`
- `codes/bridge_blocking_regression_tables.tex`
- `codes/bridge_subgroup_coefficients.png`
- `codes/china_bridge_wildchat_event.png`
- `codes/italy_bridge_wildchat_placebo.png`

# References

Chen, Z., Jardine, E., Liu, X. F., & Zhu, J. J. H. (2024). Seeking anonymity on the Internet: The knowledge accumulation process and global usage of the Tor network. *New Media & Society, 26*(2), 1074-1095.

Dingledine, R., Mathewson, N., & Syverson, P. (2004). Tor: The second-generation onion router. In *Proceedings of the 13th USENIX Security Symposium* (pp. 303-320). USENIX Association.

Freedom House. (2024). *Freedom in the World country and territory ratings and statuses* [Dataset]. Freedom House. https://freedomhouse.org/report/freedom-world

Jardine, E. (2018a). Privacy, censorship, data breaches and internet freedom: Global concern with the Tor anonymity network. *New Media & Society, 20*(4), 1561-1571.

Jardine, E. (2018b). Tor, what is it good for? Political repression and the use of online anonymity-granting technologies. *New Media & Society, 20*(2), 435-452.

Jardine, E., Lindner, A. M., & Owenson, G. (2020). The potential harms of the Tor anonymity network cluster disproportionately in free countries. *Proceedings of the National Academy of Sciences, 117*(50), 31716-31721.

The Tor Project. (2024). *Tor Metrics: Bridge users by country* [Dataset]. Tor Metrics. https://metrics.torproject.org/userstats-bridge-country.html

World Bank. (2024). *World Development Indicators* [Dataset]. World Bank. https://databank.worldbank.org/source/world-development-indicators
