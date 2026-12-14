# AI Divide Codes

This folder contains the active processing and statistical-analysis workflow for the AI Divide paper project. The project studies regional variation in AI use and AI-related communication using WildChat-1M Chinese- and English-language conversations.

The workflow combines three analytical threads:

- knowledge analysis of Chinese-language conversations, including STEAM-domain classification, language-mixing analysis, and domain-specific topic modeling
- mental-health analysis of English conversations using transparent rule-based candidate extraction and labels
- privacy-disclosure analysis across English and Chinese conversations using bilingual PII and self-disclosure rules

## Main Entry Points

- `processing.py`: canonical Python CLI for knowledge, mental-health, and privacy preprocessing.
- `analysis.R`: canonical Rscript entry point for statistical summaries and downstream figures.

Useful commands from this `codes/` directory:

```powershell
python processing.py --list-io
python processing.py
python processing.py --steps function-llm-classify --limit 100
python processing.py --steps mental-health
python processing.py --steps privacy
python processing.py --steps all
Rscript analysis.R --list-io
Rscript analysis.R --section mental-health
Rscript analysis.R --section privacy
Rscript analysis.R --section all
```

Run order:

1. Ensure the language subsets exist under `wildchat_lang_en_cn/`.
2. Run `python processing.py` for the default non-topic knowledge workflow.
3. Run `python processing.py --steps function-llm-classify` for STEAM-domain labels. The retained classification artifact is `function_llm_classifications.csv`.
4. The former `function-sample`, `function-reliability`, `classify`, and `topics` function-classification paths are disabled under the simplified LLM-only workflow.
5. Run `python processing.py --steps mental-health` and `python processing.py --steps privacy` after the English and Chinese subset files exist.
6. Run `Rscript analysis.R --section all` to refresh statistical CSVs and R-generated paper figures.

## Processing Inputs

| Input | Path | Used by |
|---|---|---|
| Chinese-language WildChat subset | `wildchat_lang_en_cn/chinese_chats.jsonl` | knowledge analysis, privacy analysis |
| English-language WildChat subset | `wildchat_lang_en_cn/english_chats.jsonl` | mental-health analysis, privacy analysis |
| Full WildChat export | `rawdata/wildchat_all.jsonl` | conservative Chinese mental-health baseline |
| Cleaned Chinese conversation table | `chinese_conversations_cleaned.parquet` | later knowledge steps, Chinese mental-health baseline |
| STEAM-domain classifications | `function_llm_classifications.csv` | retained LLM classification artifact |

### Conversation Hash Note

In `wildchat_lang_en_cn/chinese_chats.jsonl`, `conversation_hash` is a top-level attribute of each conversation record. It should be treated as a content-level fingerprint rather than a guaranteed unique row ID.

The Chinese subset contains:

- `119,302` JSONL rows
- `118,317` unique `conversation_hash` values

The duplicate hashes are already present in the upstream HuggingFace WildChat dataset; local validation confirms that the downloaded files match the source exactly. Rows sharing a `conversation_hash` may still differ in metadata such as timestamp, country, state, or model.

For analyses that use conversation content as the unit of analysis, deduplicate by `conversation_hash`, for example:

```python
df = df.drop_duplicates(subset=["conversation_hash"], keep="first")
```

For analyses where repeated observations or metadata differences matter, inspect duplicate hashes before deduplicating.

## Processing Outputs

Knowledge outputs in this `codes/` directory:

- `chinese_conversations_cleaned.parquet`
- `descriptives_summary.csv`
- `language_mixing_summary.csv`
- `language_mixing_per_conversation.csv`

STEAM-domain classification output in this `codes/` directory:

- `function_llm_classifications.csv`

STEAM-domain classification codebook:

- `function_codebook.md`

Function-topic outputs in this `codes/` directory:

- Disabled under the simplified LLM-only classification workflow because `function_classifications.csv` is no longer produced.

Mental-health outputs in this `codes/` directory:

- `mental_health_candidate_turns.csv.gz`
- `mental_health_candidate_conversations.csv.gz`
- `mental_health_labeled_turns.csv.gz`
- `mental_health_labeled_conversations.csv.gz`
- `mental_health_annotation_sample.csv`
- Chinese baseline files including `mental_health_candidate_conversations_zh.csv.gz`, `mental_health_labeled_conversations_zh.csv.gz`, `mental_health_prevalence_summary_zh.csv`, `mental_health_topic_distribution_zh.csv`, `mental_health_intent_distribution_zh.csv`, `mental_health_severity_distribution_zh.csv`, `mental_health_geographic_distribution_zh.csv`, and `mental_health_major_chinese_contexts_mental_health.csv`

Privacy outputs in this `codes/` directory:

- `privacy_candidate_turns_en.csv.gz`
- `privacy_candidate_turns_zh.csv.gz`
- `privacy_candidate_conversations_en.csv.gz`
- `privacy_candidate_conversations_zh.csv.gz`
- `privacy_summary.csv`
- `privacy_category_prevalence.csv`
- `privacy_severity_distribution.csv`
- `privacy_scored_conversations.csv.gz`
- `privacy_annotation_sample.csv`

R statistical outputs are written into this `codes/` directory. Paper-facing figures are written to `../figures/`.

## What `processing.py` Does

The Python workflow is organized into three major sections:

1. **Knowledge Analysis** -- Processes Chinese-language conversations into a cleaned conversation table, descriptive summaries, language-mixing measures, STEAM-domain classifications, and domain-specific topic models.
2. **Mental Health Analysis** -- Processes English conversations with regex-based candidate extraction and rule-based labels for topic, intent, severity, empathy, and safety-referral signals.
3. **Privacy Analysis** -- Processes English and Chinese conversations with bilingual rules for PII and sensitive self-disclosure, severity scoring, composite-score computation, and annotation sampling.

The topic-modeling step is expensive and is not included in `python processing.py --steps all` unless `--include-topics` is supplied.

The active STEAM-domain workflow uses `function_codebook.md` and an LLM-assisted classifier to write labels to `function_llm_classifications.csv`. Historical task-rule labels are retained only as `legacy_function_type_rule` metadata for auditing. The former human-coding sample, reliability, derived classification summary, and function-topic paths are disabled.

## What `analysis.R` Does

The R workflow has two statistical sections:

1. **Mental Health Analysis** -- Computes prevalence estimates, topic and intent distributions, severity profiles, topic co-occurrence, model-family tests, optional high-severity regression, assistant behavior summaries, temporal trends, geographic distributions, and paper-facing plots.
2. **Privacy Analysis** -- Computes descriptive statistics by language, severity distributions, category prevalence, chi-square and Mann-Whitney tests, high-severity regression, model-family summaries, geographic patterns, redacted-conversation summaries, conversation-length summaries, and paper-facing plots.

## Figures

Paper-facing figures are stored in `../figures/`. Knowledge-analysis figures are generated by `processing.py`; mental-health and privacy figures are generated by `analysis.R`.

| File | Source | Description |
| --- | --- | --- |
| `cluster_volume_engagement_overview.png` | Knowledge | Conversation volume and engagement patterns across regional clusters |
| `crosstab_function_cluster_stacked.png` | Knowledge legacy | Stacked bar chart of function type by cluster |
| `crosstab_turns_function_cluster_facet.png` | Knowledge legacy | Faceted chart of turns by function type and cluster |
| `function_type_distribution.png` | Knowledge legacy | Disabled under the simplified LLM-only classification workflow |
| `language_mixing_overview.png` | Knowledge | English token ratio and language mixing by region |
| `topic_prevalence_by_function_region.png` | Knowledge legacy | Disabled under the simplified LLM-only classification workflow |
| `plot_topic_distribution.png` | Mental Health | Top mental-health topic frequencies |
| `plot_severity_distribution.png` | Mental Health | Severity level distribution |
| `plot_intent_distribution.png` | Mental Health | Intent type distribution |
| `plot_monthly_trend.png` | Mental Health | Monthly conversation volume trend |
| `plot_category_prevalence.png` | Privacy | Top privacy disclosure categories by language |
| `plot_composite_boxplot.png` | Privacy | Composite privacy score boxplot by language |
| `plot_length_vs_composite.png` | Privacy | Mean composite score by conversation length |
| `privacy_severity_distribution.png` | Privacy | Privacy severity distribution by language |

## Figure Input/Output Map

This table documents the current `../figures/*.png` files and the data/script path that produces each figure from this `codes/` directory.

| Figure filename | Input data | Output artifact(s) | Script / command |
| --- | --- | --- | --- |
| `cluster_volume_engagement_overview.png` | `chinese_conversations_cleaned.parquet` | `descriptives_summary.csv`; `../figures/cluster_volume_engagement_overview.png` | `python processing.py --steps descriptives` |
| `crosstab_function_cluster_stacked.png` | Legacy figure; no current generator found in `processing.py` or `analysis.R` | `../figures/crosstab_function_cluster_stacked.png` | Legacy figure; no current generator found in `processing.py` or `analysis.R` |
| `crosstab_turns_function_cluster_facet.png` | Legacy figure; no current generator found in `processing.py` or `analysis.R` | `../figures/crosstab_turns_function_cluster_facet.png` | Legacy figure; no current generator found in `processing.py` or `analysis.R` |
| `function_type_distribution.png` | Disabled | Disabled | Former `classify` and derived-summary paths are disabled |
| `language_mixing_overview.png` | `chinese_conversations_cleaned.parquet` | `language_mixing_summary.csv`; `language_mixing_per_conversation.csv`; `../figures/language_mixing_overview.png` | `python processing.py --steps language-mixing` |
| `plot_category_prevalence.png` | `privacy_scored_conversations.csv.gz` | `privacy_category_prevalence.csv`; `../figures/plot_category_prevalence.png` | `Rscript analysis.R --section privacy` |
| `plot_composite_boxplot.png` | `privacy_scored_conversations.csv.gz` | `../figures/plot_composite_boxplot.png` | `Rscript analysis.R --section privacy` |
| `plot_intent_distribution.png` | `mental_health_labeled_conversations.csv.gz` | `mental_health_intent_distribution.csv`; `../figures/plot_intent_distribution.png` | `Rscript analysis.R --section mental-health` |
| `plot_length_vs_composite.png` | `privacy_scored_conversations.csv.gz` | `privacy_length_vs_disclosure.csv`; `../figures/plot_length_vs_composite.png` | `Rscript analysis.R --section privacy` |
| `plot_monthly_trend.png` | `mental_health_labeled_conversations.csv.gz` | `mental_health_temporal_monthly_volume.csv`; `mental_health_temporal_severity_by_month.csv`; `../figures/plot_monthly_trend.png` | `Rscript analysis.R --section mental-health` |
| `plot_severity_distribution.png` | `mental_health_labeled_conversations.csv.gz` | `mental_health_severity_distribution.csv`; `../figures/plot_severity_distribution.png` | `Rscript analysis.R --section mental-health` |
| `plot_topic_distribution.png` | `mental_health_labeled_conversations.csv.gz` | `mental_health_topic_distribution.csv`; `../figures/plot_topic_distribution.png` | `Rscript analysis.R --section mental-health` |
| `privacy_severity_distribution.png` | `privacy_scored_conversations.csv.gz` | `privacy_severity_by_language.csv`; `../figures/privacy_severity_distribution.png` | `Rscript analysis.R --section privacy` |
| `topic_prevalence_by_function_region.png` | Disabled | Disabled | Former topic path is disabled because `function_classifications.csv` is no longer produced |

## Project Outputs

- `../eduhk_bookchapter.Rmd` / `../eduhk_bookchapter.pdf`: book chapter manuscript and compiled PDF.
- `../eduhk_presentation.Rmd` / `../eduhk_presentation.pdf`: Beamer presentation source and compiled PDF.
- `../icssi_2026_abstract.tex` / `../icssi_2026_abstract.pdf`: ICSSI 2026 conference abstract source and compiled PDF.

## Required Software and Packages

### Python

- Python 3.9+
- Packages used in `processing.py` include `pandas`, `numpy`, `matplotlib`, `seaborn`, and `jieba`.
- Topic modeling additionally uses `sentence-transformers`, `bertopic`, `hdbscan`, and `scikit-learn`.

### R

- R 4.x with `Rscript` on `PATH`
- Packages: `data.table`, `R.utils`
- Optional package: `logistf` for Firth penalized regression in the rare-event mental-health model. If unavailable, `analysis.R` falls back to standard logistic regression.

### LaTeX

- A LaTeX distribution such as TeX Live or TinyTeX for compiling the abstract and rendering the Beamer presentation.

## How to Reproduce

From `research/papers/ai_divide/codes/`:

1. Confirm expected inputs and outputs:

   ```bash
   python processing.py --list-io
   Rscript analysis.R --list-io
   ```

2. Run the Python processing workflows:

   ```bash
   python processing.py --steps all
   ```

   Optional smoke tests with row caps:

   ```bash
   python processing.py --steps mental-health --max-rows 10000
   python processing.py --steps privacy --max-rows 10000
   ```

   Optional topic modeling:

   ```bash
   python processing.py --steps topics
   ```

3. Run the R statistical script:

   ```bash
   Rscript analysis.R --section all
   ```

4. Render external-facing documents if needed:

   ```bash
   Rscript -e "rmarkdown::render('../eduhk_bookchapter.Rmd')"
   Rscript -e "rmarkdown::render('../eduhk_presentation.Rmd')"
   ```

5. Compile the LaTeX abstract if needed:

   ```bash
   latexmk -pdf ../icssi_2026_abstract.tex
   ```
