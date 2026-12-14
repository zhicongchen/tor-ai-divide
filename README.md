# Who Is Counted in AI Adoption?

**Censorship, circumvention, and vendor geofencing in generative AI usage**

Project page: <https://zhicongchen.github.io/tor-ai-divide/>

Global access to generative AI is fragmenting along three lines: states block services, vendors geofence them, and regulators suspend them. This project asks how that fragmentation shapes the evidence used to study global AI adoption.

We link Tor Metrics estimates of bridge users, a censorship-circumvention technology, to two generative AI traces:

- **WildChat**, a third-party gateway to OpenAI models (837,989 conversations, April 2023 – April 2024), and
- the **Anthropic Economic Index (AEI)**, a first-party index of Claude usage across 121 countries (April – May 2026).

## Key findings

- **Bridges predict AI use even where AI is open.** Among Claude-supported countries, bridge usage strongly predicts Claude usage per capita (r = 0.86). Circumvention metrics mix censorship demand with general digital capacity.
- **Within countries, the link is weak.** Bridge usage does not robustly track WildChat activity, overall or in repressive countries. China Mainland, the only state block of ChatGPT, shows a steeper slope, but the evidence rests on one country.
- **Vendor indices cannot see excluded regions.** None of the 13 regions where Anthropic does not offer Claude can appear in its index. Twelve appear in WildChat, where they account for 34% of country-attributed conversations, mostly in languages other than English. They also host 58.5% of the world's Tor bridge users.

Private vendors now draw Web borders alongside states, and geofenced populations face a double erasure: denied service, then left out of first-party data. To separate lack of access from lack of adoption, vendors should disclose policy exclusions alongside usage metrics, and researchers should triangulate vendor data with third-party traces and public records of service blocks.

## Data

All inputs are public and aggregate:

- [Tor Metrics](https://metrics.torproject.org/) bridge-user estimates by country
- [WildChat-1M](https://huggingface.co/datasets/allenai/WildChat-1M) (country, timestamp, language and turn count only; no conversation content)
- [Anthropic Economic Index](https://www.anthropic.com/economic-index), release of 2026-06-26
- Freedom House *Freedom in the World* scores and World Bank World Development Indicators

## Repository

- `main`: the project page (`index.html`), served with GitHub Pages.
- `dev`: analysis code, derived data and working drafts.
