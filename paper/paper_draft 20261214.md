# Who Is Counted in AI Adoption? Censorship, Circumvention, and Vendor Geofencing in Conversational AI Usage Data

*WebSci'27 submission draft (double-blind; ACM acmart sigconf, 10 pages). LaTeX source and compiled PDF: `paper/websci2027/main.tex`, `paper/websci2027/main.pdf`. Based on `paper_draft 20261205.md`. This markdown is a pandoc export; the PDF is authoritative.*

# Abstract

Access to generative AI on the Web is fragmenting along three lines: states block services, vendors geofence them, and regulators suspend them. We ask what this fragmentation does to the evidence we use to study AI adoption. We link Tor Metrics estimates of bridge users, a censorship-circumvention technology, to two conversational AI traces: WildChat, a third-party gateway to OpenAI models (837,989 conversations, April 2023–April 2024), and the Anthropic Economic Index (AEI), a first-party index of Claude usage in 121 countries (April–May 2026). Within countries, bridge usage does not robustly predict WildChat activity in general or in repressive settings. The one clear signal is a steeper bridge–WildChat slope in China after the state block of ChatGPT, an exploratory estimate identified by a single country. OpenAI also excludes China, but the signal does not track that vendor exclusion: in Hong Kong, Russia, and Iran, which OpenAI excludes without a state block, the slope is flatter, not steeper. Between countries, bridge usage strongly predicts Claude usage where Claude is *not* blocked (b = 0.34, 95% CI [0.25, 0.44]), so bridge usage partly marks general digital capacity rather than censorship-driven demand. Above all, AEI's coverage is blind to the 13 regions where Anthropic does not offer Claude. Twelve of these regions appear in WildChat, where they account for 34% of country-attributed conversations, and they host 59% of the world's Tor bridge users. Vendor-published AI usage statistics thus leave out the populations for whom access is most contested. We discuss what this means for measuring an equitable AI-mediated Web.

**Keywords**: generative AI, censorship, circumvention, Tor bridges, geofencing, Web fragmentation, WildChat, Anthropic Economic Index, digital divide

# Introduction

Conversational AI has become one of the fastest-adopted services on the Web (Bick et al. 2024; Liu and Wang 2024). Access to it, however, is not uniform. Three different kinds of actors restrict it. The vendor comes first: OpenAI has never offered its services in mainland China, Hong Kong, Macau, Russia, or Iran, which are absent from its list of supported countries and territories (OpenAI 2024). In July 2024 it went further and began actively blocking API traffic from unsupported regions (Connatser 2024). States add their own barriers: on March 2, 2023, the Great Firewall began blocking ChatGPT’s domain in mainland China (Hoang et al. 2024). Regulators can also intervene: Italy’s data protection authority suspended ChatGPT from March 31 to late April 2023 on privacy grounds (Garante per la protezione dei dati personali 2023). A user in mainland China thus faces two borders at once, one drawn by the state and one by the vendor. Other AI vendors, such as Anthropic, publish similar lists of unsupported regions (Anthropic 2026). These restrictions add a new layer to the long-running fragmentation of the Web (Mueller 2017). They differ from earlier layers in one respect: the vendor, not only the state, decides where the border runs.

This paper asks what this fragmentation means for how we *observe* AI adoption. Much of what is known about who uses AI, and for what, comes from platform traces. These include first-party indices published by vendors (<span class="nocase">Tamkin et al.</span> 2024; <span class="nocase">Handa et al.</span> 2025; Massenkoff et al. 2026) and third-party conversation logs collected through free gateways (Zhao et al. 2024; Zheng et al. 2024). Each trace records only users who can reach the service that produces it. Where access is blocked, the users who still appear have usually worked around the block. Censorship and geofencing therefore shape both who uses AI and who is counted as using it. Web science has long warned that platform data speak for the platform’s users rather than for the population (Tufekci 2014; Olteanu et al. 2019; Hargittai 2020). Generative AI adds a twist: the boundary of the platform’s user base is now drawn partly by export controls, corporate compliance, and national firewalls.

We study this through Tor bridges. Bridges are unlisted entry points to the Tor network, built for places where ordinary Tor access is blocked (Dingledine and Mathewson 2006). Country-level bridge usage is a public, longitudinal measure of circumvention activity (Loesing 2012; The Tor Project 2026). If bridge usage predicts AI activity, two mechanisms could explain the link. Under a *censorship-specific* mechanism, people use circumvention tools to reach blocked AI services. The bridge–AI link should then concentrate where the AI service itself is blocked. Under a *circumvention-capacity* mechanism, bridge usage marks a technically skilled, digitally connected population that adopts new Web services early, blocked or not. The link should then appear even where no AI service is restricted.

Figure <a href="#fig:regimes" data-reference-type="ref" data-reference="fig:regimes">1</a> summarizes the resulting problem of visibility.

<figure id="fig:regimes" data-latex-placement="t">

*[TikZ diagram; see websci2027/main.pdf.]*

<figcaption>How access regimes shape what each AI trace can observe. Solid arrows: direct access; dashed: alternative routes; <span class="math inline">×</span>: blocked. Vendor indices see only users who reach the official service from a supported location. Users in excluded regions who route through a VPN or Tor exit abroad are counted under the exit country.</figcaption>
</figure>

We combine three data sources to separate these mechanisms and to examine coverage. Tor Metrics bridge-user estimates are linked to (1) a country-month panel of WildChat, a corpus of conversations collected through a free, account-free gateway to OpenAI models, and (2) a country cross-section of the Anthropic Economic Index (AEI), a vendor-published index of Claude usage. The two AI traces have complementary properties. WildChat records users in places where OpenAI services were blocked or unsupported. AEI covers only places where Claude is offered, which provides an *unblocked baseline*: any bridge–Claude association in AEI cannot come from circumventing a block on Claude.

We ask three questions. **RQ1**: Within countries, does bridge usage track activity on an AI gateway, and is that link concentrated where the AI service itself is censored? **RQ2**: Between countries, does bridge usage predict AI use even where AI is freely available? **RQ3**: How do access restrictions shape which populations first-party and third-party AI traces can observe?

The paper makes three contributions.

- **A mechanism-specific coding of AI access restrictions.** We separate state censorship, vendor geofencing, and regulatory suspension. These involve different actors and carry different meanings for circumvention, and pooling them into one “blocked” indicator hides these differences.

- **Evidence on the circumvention–AI link.** Within countries, the evidence for a general censorship-specific mechanism is weak. China after the Great Firewall block is the one clear but fragile exception. Between countries, bridge usage strongly predicts AI use even where no block exists. This shows that circumvention indicators confound censorship-driven demand with general digital capacity.

- **A measurement finding about vendor-published AI statistics.** First-party AI usage indices are structurally blind to geofenced regions. Those regions hold a third of WildChat’s country-attributed activity and most of the world’s bridge users. Research on global AI adoption that relies on vendor indices will therefore systematically miss the populations for whom access is most contested.

These findings bear on the WebSci’27 theme of a healthy, safe, and equitable Web. An equitable AI-mediated Web requires, at minimum, that we can see who is excluded from it. Our results show that the most widely cited sources of evidence on AI adoption cannot.

# Background and Related Work

## Censorship, friction, and circumvention

Research on information control describes censorship less as a wall than as a source of *friction*: a cost that most users will not pay but motivated or skilled users will (Roberts 2018). States also censor selectively, targeting content and services by the threat they pose rather than blocking uniformly (King et al. 2013). Friction implies that circumvention is selective. When China blocked Instagram in 2014, demand for circumvention tools rose sharply. Users who had crossed the firewall for one service then began to reach other blocked content (Hobbs and Roberts 2018). Conversely, when Chinese students were given free access to circumvention tools, few used them to read uncensored news (Chen and Yang 2019). This suggests that the demand for a specific blocked service drives circumvention more than abstract demand for information does. Popular AI services are the kind of specific, valued service that can create such demand.

Tor is the most studied anonymity and circumvention system (Dingledine et al. 2004). Its public relays are easy to enumerate and block. Bridges were introduced so that users in censored networks could still connect (Dingledine and Mathewson 2006), and censors have in turn developed ways to detect and block bridges (Winter and Lindskog 2012; Ensafi et al. 2015). Russian Internet providers began blocking Tor in December 2021 (OONI 2021), using in-path filtering equipment deployed across the country’s networks (Xue et al. 2022). Russia has since accounted for a large share of global bridge users. Network-measurement projects document *what* is blocked and when, from OONI’s probes (Filastò and Appelbaum 2012) to GFWeb’s longitudinal tests of China’s domain blocklists (Hoang et al. 2024). They say less about what blocking does to who uses which services.

Social-science work on Tor links country-level usage to political repression. Jardine finds a U-shaped relationship: Tor use is highest in both highly repressive and highly liberal countries (Jardine 2018b). Others link Tor usage to public concern over privacy and censorship (Jardine 2018a) and to the gradual accumulation of knowledge about the network (Chen et al. 2024). Tor’s potential harms cluster in free countries (Jardine et al. 2020). These findings warn against reading Tor usage only as a response to censorship. In much of the world, Tor use also reflects technical capacity, privacy preferences, and Internet maturity. We therefore treat bridge usage as an ambiguous indicator whose meaning must be established empirically, not assumed.

## Measuring AI adoption from platform traces

Evidence on generative AI adoption comes from surveys (Bick et al. 2024), Web traffic data (Liu and Wang 2024), and platform traces. Platform traces include conversation corpora released by third-party gateways, such as WildChat (Zhao et al. 2024) and LMSYS-Chat-1M (Zheng et al. 2024). They also include privacy-preserving usage statistics published by vendors (<span class="nocase">Tamkin et al.</span> 2024; <span class="nocase">Handa et al.</span> 2025), of which the Anthropic Economic Index (AEI) reports country-level usage per capita (Massenkoff et al. 2026). Cross-national comparisons find that AI use rises with income, digital infrastructure, and human capital (Liu and Wang 2024). This echoes long-standing work on first- and second-level digital divides (Hargittai 2002; Dijk 2020).

Each of these sources is shaped by its own access conditions. A gateway that offers free, account-free access attracts users who face payment, account, or regional barriers to the official service. A vendor index counts only users in regions where the vendor operates. Prior work treats these as sampling caveats. We treat them as an object of study. The geography of AI access restrictions determines which populations each trace can see, and that geography is set jointly by states and vendors.

## Visibility and bias in Web trace data

Web science has a mature literature on the limits of platform data. Social-media traces are not representative samples of populations. Who posts, who is sampled, and which data a platform exposes all shape the inferences such data support (Tufekci 2014; Olteanu et al. 2019). Omitted groups are not random: those missing from platform data tend to differ systematically from those present (Hargittai 2020). Feminist and critical data studies add that what is counted, and what is left out, reflects power (D’Ignazio and Klein 2020). Documentation practices such as datasheets aim to make these conditions of production explicit (Gebru et al. 2021).

AI usage data inherit these problems and add a new one. For social media, the main source of missing data is self-selection into a platform. For AI services, an important source is *exclusion by policy*. A vendor’s regional availability decides, before any user acts, which countries can enter the data. Because vendor indices report usage per capita, an excluded country can look like a non-adopter. We show that this exclusion is large and patterned. It falls on the regions where circumvention is most common.

# Mechanisms and Observable Implications

The two mechanisms make different predictions across our designs (Table <a href="#tab:predictions" data-reference-type="ref" data-reference="tab:predictions">[tab:predictions]</a>). The *censorship-specific* mechanism holds that circumvention tools matter for AI use because the AI service itself is blocked. Within countries, bridge usage should then co-move with gateway AI activity mainly where a state block applies. It should not predict use of an AI service that is open. The *circumvention-capacity* mechanism holds that bridge usage marks a population with the skills, connectivity, and early-adopter dispositions that drive use of any new Web service. Bridge usage should then predict AI use broadly, including in repressive countries without an AI-specific block and in countries where AI is freely available.

A third, *access-constraint* account bears on the gateway trace. Users who face payment, account, or regional barriers to official services will turn to free gateways. If such barriers are more common where circumvention skills are common, bridge usage will predict gateway activity beyond what general AI demand explains.

<div class="tabularx">

@Xccl@ Test & Censorship & Capacity & Finding\
\
Bridge & $`\approx 0`$ & $`+`$ & imprecise\
Bridge $`\times`$ repression & $`\approx 0`$ & $`+`$ & null\
Bridge $`\times`$ state block & $`+`$ & $`\approx 0`$ & $`+`$ (China)\
\
Bridge $`\to`$ Claude & $`\approx 0`$ & $`+`$ & strong $`+`$\
Bridge $`\times`$ repression & $`\approx 0`$ & $`+`$ & null\
Bridge $`\to`$ WildChat$`\mid`$AUI & $`+`$<sup>a</sup> & $`\approx 0`$ & $`+`$\

</div>

<sup>a</sup>Predicted by the access-constraint account of gateway use rather than by state censorship as such.

# Data

## Coding AI access restrictions

Table <a href="#tab:events" data-reference-type="ref" data-reference="tab:events">1</a> lists the access restrictions we code. We keep them separate because they differ in actor, legal basis, and what they imply for circumvention. A state block makes using the service a circumvention act. A vendor restriction makes the user ineligible, whether or not the state allows access. A short regulatory suspension in a democracy is a placebo case where little circumvention is expected.

The restrictions also overlap in time and place. OpenAI’s exclusion of mainland China, Hong Kong, Macau, Russia, Iran, and North Korea predates WildChat and holds throughout its window. The July 2024 change was an escalation in enforcement, from not offering the service to actively blocking API traffic, rather than the start of the restriction. In mainland China, the state block and the vendor exclusion therefore apply together for the whole period we observe. In Hong Kong, Macau, and Russia, only the vendor exclusion applies, because the state does not block ChatGPT. These regions are the cleanest cases of vendor exclusion alone.

| Region                 | Period                   | Actor       | Mechanism   |
|:-----------------------|:-------------------------|:------------|:------------|
| Mainland China         | from 2023-03-02          | State (GFW) | State block |
| Italy                  | 2023-03-31–04-28         | Regulator   | Suspension  |
| CN, HK, MO, RU, IR, KP | since launch<sup>a</sup> | OpenAI      | Exclusion   |
| same regions           | from 2024-07-09          | OpenAI      | Enforcement |
| regions<sup>b</sup>    | current                  | Anthropic   | Exclusion   |

AI access restrictions, coded by actor and mechanism. GFW: Great Firewall. {#tab:events}

<sup>a</sup>ChatGPT launched 2022-11-30; these regions have never been on OpenAI’s supported list (OpenAI 2024). In July 2024 OpenAI began actively blocking their API traffic (Connatser 2024). <sup>b</sup>Mainland China, Hong Kong, Macau, Russia, Iran, North Korea, Belarus, Cuba, Syria, Venezuela, Afghanistan, Myanmar, Yemen: the regions observed in our data that are absent from Anthropic’s Supported Regions Policy (accessed 2026-12-05) (Anthropic 2026).

## Tor bridge usage

Tor Metrics estimates daily bridge users by country from directory requests to bridges (Loesing 2012; The Tor Project 2026). We average the daily estimates to country-months for the panel. For the cross-section we use mean daily users in April–May 2026, the AEI window, and in April 2023–April 2024, the WildChat window, each scaled per million population. The two cross-sectional measures correlate at $`r=0.97`$. Bridge usage replaces relay usage, which earlier work used (Jardine 2018b; Chen et al. 2024), because bridges are designed specifically for censored networks.

Bridge usage is concentrated. In April–May 2026, Russia accounted for about 97,000 of roughly 179,000 mean daily bridge users worldwide, followed by the United States, Germany, the Netherlands, and the United Kingdom. Per capita, the gap is wider: Russia had 676 bridge users per million, against a median of 9 per million among AEI countries. Some heavily censored countries have very few bridge users. Mainland China had about 2 per million in both windows. There, the Great Firewall actively detects Tor bridges (Ensafi et al. 2015), and other circumvention tools are more common. Iran’s bridge usage fell from 370 to 40 per million between the two windows. Bridge usage is thus a partial and uneven window on circumvention, a point we return to in the discussion.

## WildChat

WildChat-1M collects conversations from a free chatbot service that offered access to OpenAI’s GPT-3.5 and GPT-4 models in exchange for users’ consent to data release (Zhao et al. 2024). The service required no OpenAI account or payment. It therefore served as a gateway for users facing account, payment, or regional barriers. We stream the corpus and keep only conversation-level metadata: timestamp, country, language, and turn count. Of 837,989 conversations, 833,568 match a country. They span April 2023–April 2024 and 112 countries. The released data include a state, a country, and a hashed IP address for each conversation. The country label is therefore derived from the requester’s network location. A conversation attributed to China after the state block already reflects some way of reaching an overseas service. We treat WildChat as a platform-specific trace of reach, not as a representative measure of national AI use.

Table <a href="#tab:top" data-reference-type="ref" data-reference="tab:top">2</a> lists the largest country sources. Three of the four largest are regions where Claude is unavailable: Russia, mainland China, and Hong Kong. Hong Kong has the highest WildChat activity per capita of any large source (6,220 conversations per million), well above the United States (490). Singapore, which also had the highest Claude usage per capita in AEI, follows at 2,211 per million.

| Country        | WildChat | per M | Bridge pm |  AUI |
|:---------------|---------:|------:|----------:|-----:|
| United States  |  166,800 |   490 |        60 | 4.06 |
| Russia         |  113,415 |   790 |       331 |    – |
| China          |  100,606 |    71 |         2 |    – |
| Hong Kong      |   46,802 | 6,220 |        50 |    – |
| United Kingdom |   30,626 |   442 |        38 | 3.38 |
| Germany        |   28,746 |   344 |        51 | 2.38 |
| France         |   25,799 |   376 |        44 | 3.92 |
| Japan          |   17,513 |   141 |         6 | 1.94 |
| India          |   16,412 |    11 |         1 | 0.30 |
| Canada         |   16,157 |   391 |        30 | 4.39 |
| Egypt          |   14,208 |   122 |         8 | 0.33 |
| Singapore      |   13,345 | 2,211 |        81 | 6.12 |

Largest WildChat sources, with bridge and Claude usage. {#tab:top}

Claude unsupported. WildChat: conversations, April 2023–April 2024; per M: per million population. Bridge pm: mean daily bridge users per million over the same window. AUI: Anthropic Usage Index, April–May 2026 (1.0 = usage proportional to working-age population).

## Anthropic Economic Index

The AEI release of 2026-06-26 reports Claude.ai usage (Free, Pro, and Max plans) by country and month (Massenkoff et al. 2026). We average April 2026 (114 countries) and May 2026 (121 countries). The outcome is the Anthropic Usage Index (AUI): a country’s share of Claude usage divided by its share of the world’s working-age population. Among published countries the AUI ranges from 0.06 to 6.12, with a median of 0.92. AEI also reports use-case shares (work, personal, coursework) and request-topic shares, which we use descriptively. AEI publishes a country only above privacy and sample-size thresholds, so an absent country means *not published*, not necessarily zero use. AEI’s geography, like WildChat’s, is assigned by the platform.

## Covariates and samples

Political repression is $`100`$ minus the Freedom House *Freedom in the World* total score, standardized (Freedom House 2025). We use the edition matching each panel year and the 2025 edition for the cross-section. World Development Indicators supply Internet penetration, population, and income group (World Bank 2024).

The country-month panel has 3,081 observations for 237 countries. Requiring bridge, repression, Internet, and population data leaves 1,098 observations for 102 countries. The linked cross-section has 199 countries and territories, of which 179 have complete covariates. Of these, 169 are Claude-supported, and 118 of those are published in AEI.

# Methods

## Within-country panel

The baseline model relates monthly WildChat activity to bridge usage within countries:
``` math
\begin{equation}
\log(1+W_{ct}) = \alpha_c + \gamma_t + \beta_1 B_{ct} + \beta_2 R_{cy} + X_{cy}\theta + \varepsilon_{ct},
\end{equation}
```
where $`W_{ct}`$ is WildChat conversations in country $`c`$ and month $`t`$, $`B_{ct}=\log(1+\text{bridge users})`$, $`R_{cy}`$ is standardized repression in year $`y`$, and $`X_{cy}`$ contains Internet penetration and log population. Country fixed effects $`\alpha_c`$ absorb stable national differences, including stable differences in digital capacity. Month fixed effects $`\gamma_t`$ absorb global shocks such as model releases and the growth of the WildChat service itself. Standard errors are clustered by country.

We then add $`B_{ct}\times R_{cy}`$ to test whether bridge usage matters more in repressive settings. Finally, we add $`B_{ct}\times \text{StateBlocked}_{ct}`$, which lets the bridge slope differ in country-months under a state block of ChatGPT. With country fixed effects, the state-block level term is absorbed. Because China is the only state-blocked case, the slope shift is identified by China alone. As a complement, we estimate the baseline model separately for high- and low-repression countries without a state block, split at the mean of standardized repression.

We check the panel estimates against five alternatives: per-capita measures of both WildChat activity and bridge usage; dropping April 2023, a partial first month because WildChat collection began on April 9; lagging bridge usage by one month; excluding Russia and Hong Kong, the two largest unsupported sources outside China; and, for the baseline model, excluding China. A further model separates the two borders by interacting bridge usage with both the state block and OpenAI’s exclusion. The exclusion’s level is constant within countries and is absorbed by the fixed effects.

The WildChat window limits the event designs. It begins after both the China block (March 2) and the onset of the Italian suspension (March 31). It ends before OpenAI’s July 2024 enforcement step. Event plots for China and Italy are therefore descriptive. Because OpenAI’s exclusion is constant within each country across the window, it is absorbed by the country fixed effects, and no within-country estimate of vendor exclusion is possible. A difference-in-differences design around the July 2024 enforcement step would require data beyond April 2024.

## Between-country cross-section

For the 118 Claude-supported countries published in AEI with complete covariates, we estimate
``` math
\begin{equation}
\log \text{AUI}_c = \alpha + \beta_1 B^{pm}_c + \beta_2 R_c + \beta_3 B^{pm}_c \times R_c + X_c\theta + \varepsilon_c,
\end{equation}
```
where $`B^{pm}_c=\log(1+\text{bridge users per million})`$. A robustness check adds World Bank income-group fixed effects. Standard errors are heteroskedasticity-robust. Claude is available in all 118 countries. Under a purely censorship-specific mechanism, $`\beta_1`$ should be near zero. A clearly positive $`\beta_1`$ indicates that bridge usage also tracks general digital capacity.

We then estimate the same model with log WildChat conversations per million, $`\log(1+W^{pm}_c)`$, as the outcome on the same countries. We estimate it once without and once with $`\log\text{AUI}_c`$ as a control for general AI demand. Bridge usage that predicts WildChat beyond Claude adoption points to something specific to the gateway. Because WildChat and AEI cover different periods, we re-estimate all WildChat models with bridge usage measured over the WildChat window. A pooled WildChat model across all 179 countries interacts bridge usage with an indicator for Claude-unsupported regions.

Finally, two linear probability models on the 169 supported countries ask which countries are published in AEI and which are observed in WildChat, given the same covariates. Unlike the panel, these cross-sectional models describe between-country associations, not within-country change.

# Results

## Within countries, the bridge–WildChat link is weak outside China

<table id="tab:panel">
<caption>Within-country panel. Outcome: <span class="math inline">log (1 + WildChat conversations)</span>, country-month. Country and month FE; country-clustered 95% CIs.</caption>
<thead>
<tr>
<th style="text-align: left;"></th>
<th style="text-align: center;">(1) Baseline</th>
<th style="text-align: center;">(2) <span class="math inline">×</span> Repr.</th>
<th style="text-align: center;">(3) <span class="math inline">×</span> State block</th>
</tr>
</thead>
<tbody>
<tr>
<td style="text-align: left;">Bridge (<span class="math inline"><em>B</em></span>)</td>
<td style="text-align: center;">0.380</td>
<td style="text-align: center;">0.372</td>
<td style="text-align: center;">0.300</td>
</tr>
<tr>
<td style="text-align: left;"></td>
<td style="text-align: center;">[-0.30, 1.06]</td>
<td style="text-align: center;">[-0.33, 1.07]</td>
<td style="text-align: center;">[-0.39, 0.99]</td>
</tr>
<tr>
<td style="text-align: left;"><span class="math inline"><em>B</em>×</span>Repression</td>
<td style="text-align: center;"></td>
<td style="text-align: center;">0.221</td>
<td style="text-align: center;">0.117</td>
</tr>
<tr>
<td style="text-align: left;"></td>
<td style="text-align: center;"></td>
<td style="text-align: center;">[-0.33, 0.77]</td>
<td style="text-align: center;">[-0.43, 0.67]</td>
</tr>
<tr>
<td style="text-align: left;"><span class="math inline"><em>B</em>×</span>State-blocked</td>
<td style="text-align: center;"></td>
<td style="text-align: center;"></td>
<td style="text-align: center;"><strong>1.719</strong></td>
</tr>
<tr>
<td style="text-align: left;"></td>
<td style="text-align: center;"></td>
<td style="text-align: center;"></td>
<td style="text-align: center;">[0.87, 2.57]</td>
</tr>
<tr>
<td style="text-align: left;">Obs. / countries</td>
<td colspan="3" style="text-align: center;">1,098 / 102</td>
</tr>
</tbody>
</table>

Controls: repression, Internet penetration, log population. The state-blocked slope shift is identified by China only.

Table <a href="#tab:panel" data-reference-type="ref" data-reference="tab:panel">3</a> shows that within countries, months with more bridge users do not clearly have more WildChat activity. The baseline coefficient is positive but imprecise. Its interaction with repression is also imprecise. Bridge usage is therefore no more predictive of WildChat activity in repressive countries than elsewhere. This contradicts a strong circumvention-capacity account, which predicts a broad bridge–AI association across repressive settings. It also contradicts a generic “repression drives circumvention to AI” story.

Split-sample models give the same picture (Figure <a href="#fig:subgroup" data-reference-type="ref" data-reference="fig:subgroup">2</a>). In high-repression countries without a state block, the bridge coefficient is 0.23 \[-0.45, 0.91\]. In low-repression countries it is 0.39 \[-0.76, 1.53\]. Neither is distinguishable from zero, and they are not distinguishable from each other. The state-blocked subgroup cannot be estimated on its own because China is a fixed-effect singleton.

<figure id="fig:subgroup" data-latex-placement="t">
<img src="../analysis/tor/bridge_subgroup_coefficients.png" />
<figcaption>Within-country bridge coefficients by subgroup, with 95% CIs. The state-blocked subgroup (China) is not estimable with country and month fixed effects.</figcaption>
</figure>

The one clear signal appears in column (3) of Table <a href="#tab:panel" data-reference-type="ref" data-reference="tab:panel">3</a>. The bridge slope is 1.72 log points steeper in country-months under a state block of ChatGPT, that is, in China after March 2023. This fits the censorship-specific mechanism: bridge usage moves with gateway AI activity where the AI service itself was blocked by the state. Mainland China, however, is also excluded by OpenAI, so within China the state block cannot be separated from vendor exclusion. To check whether the signal reflects vendor exclusion instead, we add a bridge interaction with OpenAI exclusion, which is identified by Hong Kong, Russia, and Iran, the excluded regions without a state block that are in the sample. Their bridge slope is flatter than elsewhere, not steeper ($`-1.28`$, \[-2.48, -0.09\]), while China’s state-block shift grows to 3.13 \[2.03, 4.24\]. The China signal is therefore not a general feature of vendor-excluded regions. It is more plausibly tied to the state block, although three comparison regions and one treated country make this suggestive at best. The estimate rests on a single country, and WildChat begins a month after the block, so there is no pre-period. Figure <a href="#fig:china" data-reference-type="ref" data-reference="fig:china">3</a> shows co-movement after the block but cannot isolate the block’s effect. China’s bridge counts are also small (about 2 per million), so the slope reflects proportional swings in a small series. We read this result as a hypothesis for designs with pre-block data, not as an estimate of the effect of censorship.

<figure id="fig:china" data-latex-placement="t">
<img src="../analysis/tor/china_bridge_wildchat_event.png" />
<figcaption>China: monthly Tor bridge users and WildChat conversations (logs). The dashed line marks the March 2023 state block of ChatGPT. WildChat has no pre-block observations.</figcaption>
</figure>

The Italian suspension provides a descriptive placebo (Figure <a href="#fig:italy" data-reference-type="ref" data-reference="fig:italy">4</a>). WildChat records Italian conversations in April 2023, the suspension month, but there is no March pre-period. Italian bridge usage stays flat across the observed months. A brief privacy-law suspension in a democracy, with a clear end date, thus does not appear to trigger bridge-based circumvention. Users who wanted ChatGPT during the suspension more plausibly waited or used commercial VPNs.

#### Robustness.

Table <a href="#tab:panelrobust" data-reference-type="ref" data-reference="tab:panelrobust">4</a> shows that the panel pattern holds across alternative specifications. The general bridge coefficient stays small and imprecise in every variant, ranging from 0.16 to 0.40. The China state-block slope shift stays positive and clearly different from zero, ranging from 1.17 with lagged bridge usage to 2.21 with per-capita measures. Excluding China leaves the general bridge coefficient essentially unchanged (0.30). The China signal therefore does not drive the null result elsewhere, and the null result elsewhere does not depend on Russia or Hong Kong. The lagged specification gives the smallest China estimate. This is consistent with contemporaneous co-movement, for example a common shock to both series, rather than bridge adoption leading AI use.

| Specification |        Bridge        | $`B\times`$State-blocked |  Obs. |
|:--------------|:--------------------:|:------------------------:|------:|
| Main          | 0.38 \[-0.30, 1.06\] |   1.72 \[0.87, 2.57\]    | 1,098 |
| Per capita    | 0.40 \[-0.27, 1.06\] |   2.21 \[1.30, 3.13\]    | 1,098 |
| Drop Apr 2023 | 0.18 \[-0.57, 0.93\] |   1.54 \[0.70, 2.39\]    |   996 |
| Bridge lag 1  | 0.16 \[-0.52, 0.83\] |   1.17 \[0.36, 1.97\]    |   996 |
| Excl. RU, HK  | 0.39 \[-0.30, 1.07\] |   1.67 \[0.82, 2.52\]    | 1,076 |
| Excl. China   | 0.30 \[-0.39, 0.99\] |            –             | 1,085 |

Robustness of the within-country panel. Country and month FE; country-clustered 95% CIs. {#tab:panelrobust}

Bridge: baseline model (Table <a href="#tab:panel" data-reference-type="ref" data-reference="tab:panel">3</a>, column 1). $`B\times`$State-blocked: column 3 specification. Per capita: $`\log(1+\text{WildChat per million})`$ on $`\log(1+\text{bridge users per million})`$.

<figure id="fig:italy" data-latex-placement="t">
<img src="../analysis/tor/italy_bridge_wildchat_placebo.png" />
<figcaption>Italy: monthly Tor bridge users and WildChat conversations around the March 31–April 28, 2023 regulatory suspension.</figcaption>
</figure>

## Between countries, bridge usage predicts AI use where AI is not blocked

<figure id="fig:claude" data-latex-placement="t">
<img src="websci2027/figures/aei_bridge_claude_scatter.png" />
<figcaption>Claude usage per capita (AEI, April–May 2026) against Tor bridge users per million, Claude-supported countries.</figcaption>
</figure>

Among Claude-supported countries, bridge usage and Claude usage per capita are highly correlated ($`r=0.86`$; Figure <a href="#fig:claude" data-reference-type="ref" data-reference="fig:claude">5</a>). Table <a href="#tab:xsec" data-reference-type="ref" data-reference="tab:xsec">5</a> shows that the association survives adjustment. Holding repression and Internet penetration constant, a one-unit increase in log bridge users per million goes with 41% higher Claude usage per capita ($`e^{0.342}=1.41`$). The estimate barely moves with income-group fixed effects. Claude is not blocked in any of these countries, so the gradient cannot reflect circumvention of a block on Claude. Between countries, then, bridge usage proxies for general digital capacity. This is the confound named by the circumvention-capacity mechanism. Repression is independently and negatively associated with Claude usage. The bridge-by-repression interaction is small and imprecise, matching the panel: when the AI service is open, bridge usage is not more predictive in repressive settings.

| Outcome         | Specification                | Bridge coef. \[95% CI\] |
|:----------------|:-----------------------------|:-----------------------:|
| log AUI         | \+ Internet, population      |  0.473 \[0.38, 0.57\]   |
| log AUI         | \+ repression                |  0.342 \[0.25, 0.44\]   |
| log AUI         | \+ $`B\times R`$             |  0.388 \[0.24, 0.53\]   |
| log AUI         | \+ $`B\times R`$ + income FE |  0.337 \[0.22, 0.46\]   |
| log WildChat pm | \+ $`B\times R`$             |  1.056 \[0.71, 1.40\]   |
| log WildChat pm | \+ $`B\times R`$ + log AUI   |  0.718 \[0.37, 1.07\]   |

Between-country bridge gradients, Claude-supported countries with AEI data ($`N=118`$). Robust 95% CIs. {#tab:xsec}

$`B\times R`$ terms are small and imprecise in every model (AUI, income FE: 0.091 \[-0.01, 0.19\]; WildChat: 0.065 \[-0.23, 0.36\]). Repression in the AUI model: $`-0.345`$ \[-0.47, -0.23\]. $`R^2`$: 0.82–0.89 (AUI), 0.65–0.67 (WildChat).

Bridge usage predicts WildChat activity on the same countries about three times as steeply as it predicts Claude usage (Table <a href="#tab:xsec" data-reference-type="ref" data-reference="tab:xsec">5</a>). It still predicts WildChat activity after controlling for Claude usage as a proxy for general AI demand. Claude usage itself also predicts WildChat activity ($`b=0.873`$ \[0.37, 1.38\]). About a third of the bridge–WildChat gradient thus follows the general AI-adoption gradient that Claude also tracks. The remaining two thirds are specific to WildChat. A plausible reason is the gateway’s design. As a free service that required no account, WildChat attracted users facing payment, account, or regional barriers, and these barriers are more common in places where circumvention skills are common. This is a between-country association. It is consistent with WildChat recording constrained demand that vendor telemetry does not see, but it does not show circumvention directly.

Table <a href="#tab:robust" data-reference-type="ref" data-reference="tab:robust">[tab:robust]</a> shows that these results do not depend on when bridge usage is measured. With bridge usage measured over the WildChat window, the WildChat gradient is 1.08 without and 0.68 with the Claude control. These are nearly identical to the estimates with the 2026 measure.

<div class="tabular">

@lcc@ Bridge measured in & Apr–May 2026 & Apr 2023–Apr 2024\
\
Bridge & 1.056 (0.175) & 1.083 (0.182)\
Bridge, + log AUI & 0.718 (0.177) & 0.684 (0.215)\
log AUI & 0.873 (0.254) & 0.919 (0.282)\
\
Bridge & 0.852 (0.163) & 1.020 (0.172)\
Unsupported region & 1.471 (0.883) & 1.877 (0.817)\
Bridge $`\times`$ unsupported & $`-0.259`$ (0.334) & $`-0.577`$ (0.315)\

</div>

All models control for repression, Internet penetration, and log population; supported-country models also include $`B\times R`$.

The composition of Claude use points the same way (Table <a href="#tab:composition" data-reference-type="ref" data-reference="tab:composition">6</a>). In higher-bridge countries, a larger share of Claude use is personal ($`+3.7`$ percentage points per log unit) and a smaller share is coursework ($`-3.7`$ pp), with no difference in work use. Emotional-support requests make up a slightly larger share ($`+0.30`$ pp). The share of cybersecurity requests rises with repression, not with bridge usage ($`+0.13`$ pp per SD, $`N=83`$). Higher-bridge countries thus look like more mature AI markets, where use extends beyond study and work into personal life. They do not look like markets with a distinct need for circumvention or security.

| Outcome (share, %) | Bridge | Repression | $`R^2`$ |
|:---|:--:|:--:|:--:|
| Work use | $`-0.00`$ (0.59) | $`-0.55`$ (0.92) | 0.04 |
| Personal use | **3.72** (0.46) | 0.20 (0.60) | 0.58 |
| Coursework use | **$`-`$<!-- -->3.71** (0.70) | 0.36 (0.85) | 0.45 |
| Emotional support | **0.30** (0.08) | $`-0.10`$ (0.09) | 0.34 |
| Cybersecurity<sup>a</sup> | $`-0.01`$ (0.02) | **0.13** (0.04) | 0.40 |

Composition of Claude use (AEI shares, %) in supported countries. Robust SEs in parentheses. {#tab:composition}

$`N=118`$ (<sup>a</sup>$`N=83`$, countries where the topic is published). Controls: Internet penetration, log population. Bold: $`p<0.01`$.

## Vendor-published statistics miss geofenced populations

| Claude access | $`n`$ | In WildChat | In AEI | % WildChat | % bridge |
|:--------------|------:|------------:|-------:|-----------:|---------:|
| Supported     |   184 |          98 |    120 |       65.7 |     41.5 |
| Unsupported   |    13 |          12 |      0 |       34.3 |     58.5 |

Coverage of the two AI traces by Claude access status. {#tab:coverage}

Shares are of WildChat conversations (April 2023–April 2024) and of mean daily bridge users (April–May 2026). Excludes Taiwan and Vatican City, which lack World Bank population data. Taiwan is in AEI (121 countries in total) and has 11,893 WildChat conversations.

Table <a href="#tab:coverage" data-reference-type="ref" data-reference="tab:coverage">7</a> shows the main measurement result. None of the 13 Claude-unsupported regions appears in AEI, as expected for a geofenced service. Twelve of them appear in WildChat; only North Korea is absent from both. Together they account for 279,526 of the 813,980 WildChat conversations attributed to countries with population data (34.3%). Most come from Russia (113,415), mainland China (100,606), and Hong Kong (46,802). The same regions host 58.5% of the world’s Tor bridge users, mostly in Russia. A vendor index therefore excludes, by construction, the regions where most of the world’s Tor-based circumvention takes place. These are also the regions that a gateway corpus records heavily.

<figure id="fig:coverage" data-latex-placement="t">
<img src="websci2027/figures/aei_wildchat_coverage_scatter.png" />
<figcaption>WildChat conversations per million against period-matched bridge users per million, by Claude access status.</figcaption>
</figure>

The two traces also differ in how they select among the countries they *can* cover (Table <a href="#tab:selection" data-reference-type="ref" data-reference="tab:selection">8</a>). Among the 169 supported countries with complete covariates, AEI publication depends mainly on population and Internet penetration. Bridge usage does not clearly predict it. Bridge usage does predict being observed in WildChat: a one-unit increase in log bridge users per million raises the probability by 10.6 percentage points. WildChat’s footprint thus leans toward high-circumvention countries even where no AI service is blocked, whereas AEI’s footprint mostly reflects country size.

|                        |  Published in AEI  | Observed in WildChat |
|:-----------------------|:------------------:|:--------------------:|
| Log bridge per million |   0.042 (0.027)    |  **0.106** (0.029)   |
| Repression (SD)        | $`-0.062`$ (0.033) |  $`-0.009`$ (0.030)  |
| Internet penetration   | **0.006** (0.002)  |  **0.008** (0.001)   |
| Log population         | **0.153** (0.014)  |  **0.168** (0.012)   |
| $`R^2`$                |        0.53        |         0.64         |

Which supported countries each trace observes. Linear probability models, $`N=169`$. Robust SEs in parentheses. {#tab:selection}

Bold: $`p<0.01`$.

Figure <a href="#fig:coverage" data-reference-type="ref" data-reference="fig:coverage">6</a> shows that unsupported regions span the bridge–WildChat distribution. Hong Kong, Russia, and Belarus have high WildChat activity per capita. China’s per-capita figure is moderate because of its population size. In the pooled model (Table <a href="#tab:robust" data-reference-type="ref" data-reference="tab:robust">[tab:robust]</a>), unsupported regions have more WildChat activity than their covariates predict when the bridge measure matches the WildChat period ($`b=1.88`$ \[0.26, 3.49\]). With the 2026 bridge measure the estimate is imprecise ($`b=1.47`$ \[-0.27, 3.22\]). In neither specification does the bridge slope differ clearly for unsupported regions. Unsupported regions are thus not just present in the gateway trace. They are over-represented relative to what their connectivity and size predict.

#### What the excluded regions’ use looks like.

The excluded activity differs from the included activity in kind, not only in volume (Table <a href="#tab:language" data-reference-type="ref" data-reference="tab:language">9</a>). Using WildChat’s conversation-level language label, 63% of conversations from Claude-unsupported regions are in a language other than English, against 33% in supported countries. Chinese alone accounts for 30% of conversations from unsupported regions, against 6% elsewhere. Only 31% of Russian conversations are in English. Conversations from unsupported regions are also slightly longer on average (2.43 against 2.29 turns). A vendor index that cannot see these regions therefore loses a large share of non-English AI use. This compounds the known English-language bias of AI usage data. The unsupported share of WildChat also changed over time. It fell from about 40% in April–May 2023 to 22–26% in early 2024, before rising to 31% in April 2024. Even one gateway’s view of excluded populations is thus a moving target.

|                    | Conversations | English | Chinese | Turns |
|:-------------------|--------------:|--------:|--------:|------:|
| Claude supported   |       546,624 |   67.1% |    6.1% |  2.29 |
| Claude unsupported |       279,526 |   37.3% |   30.4% |  2.43 |
| Russia             |       113,415 |   30.9% |    0.3% |  2.48 |
| Mainland China     |       100,606 |   33.7% |   64.4% |  2.54 |
| Hong Kong          |        46,802 |   56.9% |   41.3% |  1.99 |
| Iran               |         7,077 |   64.2% |    0.0% |  2.70 |
| United States      |       166,800 |   86.5% |    9.0% |  1.96 |

WildChat language and length by Claude access status, April 2023–April 2024 (conversation-weighted). {#tab:language}

Supported total includes Taiwan and other areas without population data, so it exceeds the supported total implied by Table <a href="#tab:coverage" data-reference-type="ref" data-reference="tab:coverage">7</a>.

# Discussion

#### Circumvention indicators conflate demand and capacity.

Between countries, bridge usage strongly predicts the use of an AI service that is not blocked anywhere in the sample. Any pooled cross-national correlation between circumvention and AI activity would therefore overstate the role of censorship. This matters beyond AI. Tor, VPN, and bridge usage are often read as signals of censorship-driven demand. Our results suggest that they also act as markers of digital capacity and of an early-adopting population, in line with work showing that Tor use is high in liberal as well as repressive countries (Jardine 2018b; Jardine et al. 2020; Chen et al. 2024). Within-country designs that hold capacity fixed are needed to isolate censorship. In our panel, such designs find a censorship-specific signal only where the AI service itself was blocked by the state. The absence of any bridge-by-repression interaction, in both the WildChat panel and the Claude cross-section, makes it unlikely that this signal is a generic repression effect. This fits the friction view of censorship (Roberts 2018; Hobbs and Roberts 2018): what drives circumvention is the blocking of a specific valued service, not repression in general.

#### Bridges are a narrow window on circumvention.

Our descriptive results also caution against treating any single tool as *the* measure of circumvention. Mainland China, home to the world’s best-known firewall and to 100,000 WildChat conversations, has almost no Tor bridge users per capita. Iran’s bridge usage fell nearly tenfold between 2023–24 and 2026. Bridge counts respond to the tool’s own cat-and-mouse dynamics with censors (Winter and Lindskog 2012; Ensafi et al. 2015) and to the availability of alternatives, not only to demand for blocked content. Bridge usage is therefore best seen as one observable slice of a broader circumvention ecosystem. Commercial VPNs, proxies, and reseller services, which are largely unmeasured, account for much of how users in China and elsewhere reach overseas AI services. Future work could combine bridge data with network-measurement data on blocking (Filastò and Appelbaum 2012; Hoang et al. 2024) and with VPN-demand proxies.

#### Vendors are now drawing the Web’s borders.

State censorship, vendor geofencing, and regulatory suspension restrict access through different actors and for different reasons. Only one of them is an act of state information control. OpenAI’s and Anthropic’s supported-regions policies show that platform-side borders can be as sweeping as state ones. They also apply in places, such as Hong Kong, Macau, and Russia, where the state does not block the service. For users, the result is a two-layer fragmentation. To reach a frontier model from Hong Kong or Russia, a user must cross a vendor’s border, and sometimes a state’s as well. Hong Kong and Russia are telling cases. Neither state blocks ChatGPT, but OpenAI has never served either, so their users face a vendor border alone. Hong Kong has the highest per-capita WildChat activity of any large source, and Russia is WildChat’s second-largest source overall. Their heavy presence in the gateway corpus is best read as users routing around a vendor’s border, not a state’s. Research on Web fragmentation has focused on state sovereignty (Mueller 2017). Our coding shows that AI adds a commercial and compliance-driven layer that needs separate measurement.

The distinction matters for how users respond. A state block is resisted with tools that hide traffic from the state, such as VPNs, Tor, and bridges. A vendor block is resisted with tools that hide the user’s location from the vendor, such as foreign exit nodes, resold accounts, and third-party gateways. The two overlap in technique but differ in risk and in who is policing the border. A user in Hong Kong who reaches a model through a gateway works around a vendor’s terms of service, not a state firewall. A user in mainland China who does the same may cross both borders at once. Treating every restriction as “censorship” would erase these differences. It would also hide the growing role of private firms in setting the terms of access to the Web’s most consequential new services.

#### Whose AI adoption gets counted.

The finding with the broadest implications concerns measurement. Vendor-published indices such as AEI are rich, privacy-preserving, and increasingly central to research and policy on AI’s economic effects (<span class="nocase">Handa et al.</span> 2025; Massenkoff et al. 2026). By construction, however, they cannot observe regions the vendor does not serve. These regions are not a random set. They include most of the world’s Tor bridge users and a third of the conversations in a major open AI corpus. A related problem affects supported regions. Platform geography is assigned by network location, so users in unsupported regions who reach a service through a VPN or Tor are counted under their exit country. Supported-country usage is slightly inflated, and circumvention disappears from view. Comparisons of AI adoption across countries built on vendor data will therefore overstate how concentrated AI use is in open, wealthy societies. They will also miss the forms of use that access barriers produce.

For a Web that aims to be equitable, this is a problem of visibility. Users who are excluded from a service are also left out of the evidence about who is excluded. In the language of critical data studies, the exclusion is doubled: once by the access policy and once by the data the policy produces (D’Ignazio and Klein 2020). Gateway corpora such as WildChat partly fill this gap, but their samples depend on their own design, as the WildChat-specific bridge gradient shows. Neither kind of trace is a neutral record of AI adoption. Each is a product of its access regime.

#### Rethinking the “AI divide”.

These results also bear on how the global AI divide is described. Cross-national rankings of AI adoption usually place wealthy, open, highly connected countries at the top and lower-income countries at the bottom (Liu and Wang 2024). The regions excluded from vendor indices do not fit this pattern. Russia, mainland China, and Hong Kong are highly connected, middle- or high-income societies with large technical workforces. In WildChat, Hong Kong’s per-capita activity exceeds that of every large supported source. When such regions are absent from vendor statistics, a ranking built on those statistics mixes two different things: low adoption and exclusion by policy. Separating them matters for policy. Low adoption calls for investment in infrastructure and skills. Exclusion by policy calls for attention to the geopolitics of AI supply, including export controls and vendor compliance decisions. Web science, with its attention to how technical architecture and social outcomes shape each other, is well placed to keep the two apart.

#### Implications for data stewardship and Web science practice.

Our results suggest four practices. First, vendors publishing usage indices could state which regions are excluded by policy, not only by sample-size thresholds, so that “not published” and “not served” can be told apart. This is a small addition to existing documentation norms (Gebru et al. 2021). Second, curators of gateway corpora could document how network-location geography interacts with circumvention, for example by flagging traffic from known VPN and Tor exit ranges in aggregate. Third, researchers using either kind of trace for cross-national inference could model access regimes directly rather than treat missing countries as having low adoption. Fourth, triangulating across first-party and third-party traces, as we do here, can turn the biases of each into information about the access conditions that produced them.

# Limitations and Ethical Considerations

#### Limitations.

The design has several limits. First, WildChat begins after the China block and the Italian suspension and ends before OpenAI’s July 2024 enforcement step. As a result, interrupted time-series and difference-in-differences designs cannot yet be estimated. Second, China is the only case of state blocking, so the China-specific estimate is exploratory and should not be generalized. In China the state block also coincides with OpenAI’s exclusion, so the estimate cannot separate state censorship from vendor exclusion. Third, both AI traces assign geography by network location, so the location of circumventing users is uncertain. Fourth, Tor Metrics bridge-user figures are estimates derived from directory requests, not counts of people, and they cover only one circumvention tool. Fifth, requiring covariate coverage cuts the panel to 102 countries, and the excluded countries may differ systematically from those retained. Sixth, the AEI cross-section is from 2026, two years after the WildChat window. The two bridge measures correlate at 0.97, but AI adoption itself changed substantially between the periods. The Claude access coding relies on a policy page that postdates the AEI window, and income is controlled only through income groups. Seventh, the AUI measures adoption of one vendor’s service. Claude’s market share varies across countries, so part of the cross-national variation in the AUI reflects vendor competition rather than AI adoption as a whole. The strong bridge gradient for Claude may partly reflect the profile of Claude’s user base, which leans toward software development (<span class="nocase">Handa et al.</span> 2025). Replicating the unblocked-baseline test with another vendor’s country statistics would show how far it generalizes. Finally, all cross-sectional estimates are country-level associations. They do not show that the individuals who use bridges are the individuals who use AI.

#### Ethical considerations.

All data are public and aggregated: country-level Tor Metrics estimates, country-month counts derived from WildChat, whose users consented to data release (Zhao et al. 2024), and AEI country statistics published above privacy thresholds. We use only WildChat’s country, timestamp, language, and turn-count fields. We do not read or analyze conversation content, and we do not use hashed IP addresses or other identifiers. Research on circumvention could, in principle, inform censors. We report only aggregate, already-public country-level patterns that reveal no circumvention method, server, or endpoint. Our recommendation that gateway curators flag circumvention traffic is meant for aggregate documentation only, and should not be implemented in ways that expose individual users.

#### Data and code availability.

All inputs are public: Tor Metrics bridge-user estimates, the WildChat-1M corpus, the AEI release of 2026-06-26, Freedom House ratings, and World Development Indicators. Processing and analysis code, the access-restriction coding, and the derived country-month and country-level datasets will be released with the final version of the paper.

# Conclusion

Conversational AI is spreading across a Web that states and vendors are fragmenting. Linking Tor bridge usage to a third-party AI gateway and a first-party vendor index, we find that circumvention predicts AI use in two different ways. Between countries, it marks general digital capacity. Within countries, it is associated with gateway AI activity, tentatively, only where the state blocked the AI service. We also find that vendor-published AI usage statistics cannot see the geofenced regions where access is most contested, which hold most of the world’s bridge users.

Two extensions would sharpen these findings. Gateway data that span OpenAI’s July 2024 enforcement step would allow a first difference-in-differences test of stricter vendor geofencing, comparing unsupported regions before and after with supported regions. Gateway data that begin before a state block would allow an interrupted time-series test of the China result. A third extension is infrastructural. Web censorship is tracked by open, longitudinal measurement platforms (Filastò and Appelbaum 2012; Hoang et al. 2024). No comparable public record exists of where AI services are available, from whom, and under what terms. Vendors change their regional policies with little notice. Without such a record, researchers must reconstruct access regimes from press coverage and archived policy pages, as we did here. A shared, versioned registry of AI-service availability by country, combining vendor policies with network measurements of blocking, would make access regimes a measurable variable rather than an afterthought.

Until such data exist, claims about the global geography of AI adoption should state which populations the underlying data can observe.

<div id="refs" class="references csl-bib-body hanging-indent">

<div id="ref-anthropic2026regions" class="csl-entry">

Anthropic. 2026. *Supported Regions Policy*. <a href="https://www.anthropic.com/supported-countries" class="uri">Https://www.anthropic.com/supported-countries</a>.

</div>

<div id="ref-bick2024rapid" class="csl-entry">

Bick, Alexander, Adam Blandin, and David Deming. 2024. *The Rapid Adoption of Generative AI*. NBER Working Paper No. 32966. National Bureau of Economic Research. <https://doi.org/10.3386/w32966>.

</div>

<div id="ref-chen2019censorship" class="csl-entry">

Chen, Yuyu, and David Y. Yang. 2019. “The Impact of Media Censorship: 1984 or Brave New World?” *American Economic Review* 109 (6): 2294–332. <https://doi.org/10.1257/aer.20171765>.

</div>

<div id="ref-chen2024seeking" class="csl-entry">

Chen, Zhicong, Eric Jardine, Xiao Fan Liu, and Jonathan J. H. Zhu. 2024. “Seeking Anonymity on the Internet: The Knowledge Accumulation Process and Global Usage of the Tor Network.” *New Media & Society* 26 (2): 1074–95. <https://doi.org/10.1177/14614448211072201>.

</div>

<div id="ref-register2024openai" class="csl-entry">

Connatser, Matthew. 2024. *OpenAI to Pull Plug on “Unsupported” Nations from July 9*. <a href="https://www.theregister.com/2024/06/25/openai_unsupported_countries/" class="uri">Https://www.theregister.com/2024/06/25/openai_unsupported_countries/</a>.

</div>

<div id="ref-dignazio2020feminism" class="csl-entry">

D’Ignazio, Catherine, and Lauren F. Klein. 2020. *Data Feminism*. MIT Press.

</div>

<div id="ref-vandijk2020divide" class="csl-entry">

Dijk, Jan van. 2020. *The Digital Divide*. Polity.

</div>

<div id="ref-dingledine2006bridges" class="csl-entry">

Dingledine, Roger, and Nick Mathewson. 2006. *Design of a Blocking-Resistant Anonymity System*. Nos. 2006-11-001. The Tor Project.

</div>

<div id="ref-dingledine2004tor" class="csl-entry">

Dingledine, Roger, Nick Mathewson, and Paul Syverson. 2004. “Tor: The Second-Generation Onion Router.” *Proceedings of the 13th USENIX Security Symposium*, 303–20.

</div>

<div id="ref-ensafi2015gfw" class="csl-entry">

Ensafi, Roya, David Fifield, Philipp Winter, Nick Feamster, Nicholas Weaver, and Vern Paxson. 2015. “Examining How the Great Firewall Discovers Hidden Circumvention Servers.” *Proceedings of the 2015 Internet Measurement Conference (IMC ’15)*, 445–58. <https://doi.org/10.1145/2815675.2815690>.

</div>

<div id="ref-filasto2012ooni" class="csl-entry">

Filastò, Arturo, and Jacob Appelbaum. 2012. “OONI: Open Observatory of Network Interference.” *2nd USENIX Workshop on Free and Open Communications on the Internet (FOCI ’12)*.

</div>

<div id="ref-freedomhouse2025" class="csl-entry">

Freedom House. 2025. *Freedom in the World: Country and Territory Ratings and Statuses*. <a href="https://freedomhouse.org/report/freedom-world" class="uri">Https://freedomhouse.org/report/freedom-world</a>.

</div>

<div id="ref-garante2023chatgpt" class="csl-entry">

Garante per la protezione dei dati personali. 2023. *Artificial Intelligence: Stop to ChatGPT by the Italian SA. Personal Data Is Collected Unlawfully, No Age Verification System Is in Place for Children*. Press release, Rome, 31 March 2023. <https://www.garanteprivacy.it/home/docweb/-/docweb-display/docweb/9870847>.

</div>

<div id="ref-gebru2021datasheets" class="csl-entry">

Gebru, Timnit, Jamie Morgenstern, Briana Vecchione, et al. 2021. “Datasheets for Datasets.” *Communications of the ACM* 64 (12): 86–92. <https://doi.org/10.1145/3458723>.

</div>

<div id="ref-handa2025economic" class="csl-entry">

<span class="nocase">Handa, Kunal, Alex Tamkin, Miles McCain, Saffron Huang, Esin Durmus, et al.</span> 2025. *Which Economic Tasks Are Performed with AI? Evidence from Millions of Claude Conversations*. <https://arxiv.org/abs/2503.04761>.

</div>

<div id="ref-hargittai2002second" class="csl-entry">

Hargittai, Eszter. 2002. “Second-Level Digital Divide: Differences in People’s Online Skills.” *First Monday* 7 (4). <https://doi.org/10.5210/fm.v7i4.942>.

</div>

<div id="ref-hargittai2020biases" class="csl-entry">

Hargittai, Eszter. 2020. “Potential Biases in Big Data: Omitted Voices on Social Media.” *Social Science Computer Review* 38 (1): 10–24. <https://doi.org/10.1177/0894439318788322>.

</div>

<div id="ref-hoang2024gfweb" class="csl-entry">

Hoang, Nguyen Phong, Jakub Dalek, Masashi Crete-Nishihata, et al. 2024. “GFWeb: Measuring the Great Firewall’s Web Censorship at Scale.” *33rd USENIX Security Symposium (USENIX Security ’24)*, 2617–33.

</div>

<div id="ref-hobbs2018sudden" class="csl-entry">

Hobbs, William R., and Margaret E. Roberts. 2018. “How Sudden Censorship Can Increase Access to Information.” *American Political Science Review* 112 (3): 621–36. <https://doi.org/10.1017/S0003055418000084>.

</div>

<div id="ref-jardine2018privacy" class="csl-entry">

Jardine, Eric. 2018a. “Privacy, Censorship, Data Breaches and Internet Freedom: The Drivers of Support and Opposition to Dark Web Technologies.” *New Media & Society* 20 (8): 2824–43. <https://doi.org/10.1177/1461444817733134>.

</div>

<div id="ref-jardine2018tor" class="csl-entry">

Jardine, Eric. 2018b. “Tor, What Is It Good for? Political Repression and the Use of Online Anonymity-Granting Technologies.” *New Media & Society* 20 (2): 435–52. <https://doi.org/10.1177/1461444816639976>.

</div>

<div id="ref-jardine2020harms" class="csl-entry">

Jardine, Eric, Andrew M. Lindner, and Gareth Owenson. 2020. “The Potential Harms of the Tor Anonymity Network Cluster Disproportionately in Free Countries.” *Proceedings of the National Academy of Sciences* 117 (50): 31716–21. <https://doi.org/10.1073/pnas.2011893117>.

</div>

<div id="ref-king2013censorship" class="csl-entry">

King, Gary, Jennifer Pan, and Margaret E. Roberts. 2013. “How Censorship in China Allows Government Criticism but Silences Collective Expression.” *American Political Science Review* 107 (2): 326–43. <https://doi.org/10.1017/S0003055413000014>.

</div>

<div id="ref-liu2024who" class="csl-entry">

Liu, Yan, and He Wang. 2024. *Who on Earth Is Using Generative AI?* Policy Research Working Paper No. 10870. World Bank. <https://doi.org/10.1596/1813-9450-10870>.

</div>

<div id="ref-loesing2012bridgeusers" class="csl-entry">

Loesing, Karsten. 2012. *Counting Daily Bridge Users*. Nos. 2012-10-001. The Tor Project.

</div>

<div id="ref-massenkoff2026aei" class="csl-entry">

Massenkoff, Maxim, Eva Lyubich, Szymon Sacher, et al. 2026. *Anthropic Economic Index Report: Cadences*. Anthropic. <https://www.anthropic.com/research/economic-index-june-2026-report>.

</div>

<div id="ref-mueller2017fragment" class="csl-entry">

Mueller, Milton. 2017. *Will the Internet Fragment? Sovereignty, Globalization and Cyberspace*. Polity.

</div>

<div id="ref-olteanu2019social" class="csl-entry">

Olteanu, Alexandra, Carlos Castillo, Fernando Diaz, and Emre Kıcıman. 2019. “Social Data: Biases, Methodological Pitfalls, and Ethical Boundaries.” *Frontiers in Big Data* 2: 13. <https://doi.org/10.3389/fdata.2019.00013>.

</div>

<div id="ref-ooni2021russiator" class="csl-entry">

OONI. 2021. *Russia Started Blocking Tor*. <a href="https://ooni.org/post/2021-russia-blocks-tor/" class="uri">Https://ooni.org/post/2021-russia-blocks-tor/</a>.

</div>

<div id="ref-openai2024countries" class="csl-entry">

OpenAI. 2024. *Supported Countries and Territories*. <a href="https://platform.openai.com/docs/supported-countries" class="uri">Https://platform.openai.com/docs/supported-countries</a>.

</div>

<div id="ref-roberts2018censored" class="csl-entry">

Roberts, Margaret E. 2018. *Censored: Distraction and Diversion Inside China’s Great Firewall*. Princeton University Press.

</div>

<div id="ref-tamkin2024clio" class="csl-entry">

<span class="nocase">Tamkin, Alex, Miles McCain, Kunal Handa, Esin Durmus, Liane Lovitt, et al.</span> 2024. *Clio: Privacy-Preserving Insights into Real-World AI Use*. <https://arxiv.org/abs/2412.13678>.

</div>

<div id="ref-tormetrics2026" class="csl-entry">

The Tor Project. 2026. *Tor Metrics: Bridge Users by Country*. <a href="https://metrics.torproject.org/userstats-bridge-country.html" class="uri">Https://metrics.torproject.org/userstats-bridge-country.html</a>.

</div>

<div id="ref-tufekci2014big" class="csl-entry">

Tufekci, Zeynep. 2014. “Big Questions for Social Media Big Data: Representativeness, Validity and Other Methodological Pitfalls.” *Proceedings of the International AAAI Conference on Web and Social Media (ICWSM)* 8: 505–14. <https://doi.org/10.1609/icwsm.v8i1.14517>.

</div>

<div id="ref-winter2012gfw" class="csl-entry">

Winter, Philipp, and Stefan Lindskog. 2012. “How the Great Firewall of China Is Blocking Tor.” *2nd USENIX Workshop on Free and Open Communications on the Internet (FOCI ’12)*.

</div>

<div id="ref-worldbank2024wdi" class="csl-entry">

World Bank. 2024. *World Development Indicators*. <a href="https://databank.worldbank.org/source/world-development-indicators" class="uri">Https://databank.worldbank.org/source/world-development-indicators</a>.

</div>

<div id="ref-xue2022tspu" class="csl-entry">

Xue, Diwen, Benjamin Mixon-Baca, ValdikSS, et al. 2022. “TSPU: Russia’s Decentralized Censorship System.” *Proceedings of the 22nd ACM Internet Measurement Conference (IMC ’22)*, 179–94. <https://doi.org/10.1145/3517745.3561461>.

</div>

<div id="ref-zhao2024wildchat" class="csl-entry">

Zhao, Wenting, Xiang Ren, Jack Hessel, Claire Cardie, Yejin Choi, and Yuntian Deng. 2024. “WildChat: 1M ChatGPT Interaction Logs in the Wild.” *The Twelfth International Conference on Learning Representations (ICLR)*.

</div>

<div id="ref-zheng2024lmsys" class="csl-entry">

Zheng, Lianmin, Wei-Lin Chiang, Ying Sheng, et al. 2024. “LMSYS-Chat-1M: A Large-Scale Real-World LLM Conversation Dataset.” *The Twelfth International Conference on Learning Representations (ICLR)*.

</div>

</div>
