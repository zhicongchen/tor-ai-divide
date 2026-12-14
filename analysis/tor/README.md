# Conditioned by Constraint: Tor Usage and Conversational AI Activity Under Political Repression

> Legacy write-up of the earlier relay-user design (`processing.py`, `analysis.py`, `analysis.R` in this folder). The current manuscript uses the bridge-blocking design; see the project-root `README.md` for the scripts and the project root for the dated drafts.

This project studies whether anonymity infrastructure and political governance condition observed conversational AI activity. It asks whether country-month Tor usage predicts activity recorded in WildChat, and whether that relationship changes under political repression.

The project treats Tor and conversational AI as communication infrastructures governed by different institutional logics. Tor is decentralized and oriented toward anonymity and circumvention. WildChat records participation within a hosted AI platform. WildChat volume is therefore interpreted as a platform-specific communication trace, not as a census or representative measure of national AI adoption.

## Research design

The analysis combines Tor Metrics relay-user estimates with country-month WildChat conversation counts. Political repression is measured using annual Freedom House scores, while World Bank indicators support secondary country-level specifications.

The main panel contains 1,097 country-month observations across 127 countries from April 2023 through April 2024. Country and month fixed-effects models estimate whether logged Tor usage predicts logged WildChat conversation volume. The central conditional specification interacts one-month lagged Tor usage with political repression. Standard errors are clustered by country.

## Main findings

- Contemporaneous Tor usage has no clear association with WildChat activity.
- The interaction between one-month lagged Tor usage and repression is positive and statistically clear: prior Tor activity is more positively associated with subsequent WildChat activity in more repressive environments.
- The reverse relationship is null in appendix models: WildChat volume does not predict subsequent Tor usage.
- Topic-composition, categorical repression, and mixed-effects specifications provide secondary or robustness evidence rather than the central test.

These results are consistent with a governance-conditioned infrastructure account. They do not support treating Tor usage and conversational AI activity as interchangeable indicators of a single national digital-modernity dimension.

## Interpretation and limitations

The evidence is aggregate and associational. A country-month panel cannot establish that the same individuals use both Tor and WildChat, and Tor relay-user counts do not identify user motivations. The lagged design improves temporal ordering but does not establish causality. Freedom House scores vary annually, the panel covers only 13 months, and unobserved country-month shocks may affect both forms of activity.

WildChat is a third-party, platform-specific corpus. Its country-month volume supports comparative analysis, but it should not be interpreted as a representative estimate of a country's AI-using population.

## Data sources

- Tor Metrics relay-user estimates
- WildChat AI-assistant conversations
- Freedom House country and territory ratings
- World Bank indicators used in secondary specifications

## Project files

- Manuscript drafts: `paper_draft YYYYMMDD.md` in the project root.
- Root `README.md`: project layout, scripts, run order, and outputs for all analyses.
