<p align="center"><img src="logo.png" width="150" alt="MANARA logo"></p>

# MANARA — Crypto News Events Benchmark (RU media & Telegram, 2024–2026)

**20,000 crypto news events** extracted from Russian-language media and Telegram channels, with event type,
tone, impact score, ticker binding and price reaction (CAR) for listed coins.

Built by **MANARA** (MANARA BI) — the crypto news data layer: **https://manara.bi** ·
news feed **https://coinnews.manara.bi** · API **https://api.manara.bi**.
The pipeline reads ~930k crypto documents, clusters them into events and enriches each event with an
LLM layer (single prompt per event).

**Kaggle mirror:** https://www.kaggle.com/datasets/fxcrypto24555/crypto-news-events-benchmark

## Why these sources — Russian-language media and Telegram

MANARA's event engine was built on the densest, fastest, continuously archived stream of crypto
coverage available to us: Russian-language crypto media plus Telegram channels. This corpus gives
high-volume, minute-level reporting of listings, hacks, regulation, token sales and exchange moves
across CIS markets, and it is archived back to 1994 (documents) — enough history to cluster
near-duplicate reporting into single events and to attach a price reaction to each event.
The extraction layer is language-agnostic: facts and events are stored in English
(`summary_en`, `event_type`, `tone`, `impact_score`), tickers are bound by a strict dictionary.
Of ~930k crypto documents, 574,704 events were clustered; 242,190 of them (as of 29.12.2026) start
in 2024 or later and carry an English summary.

## Why exactly 20,000 events

20,000 is a uniform deterministic sample of the eligible pool: all events with
`last_seen_at >= 2024-01-01` and a non-empty English summary (242,190 events on 29.12.2026).
Selection = `ORDER BY md5(event_id)` → first 20,000 (~8.3 %), drawn on 18.12.2026 from the
archive of 520,829 events. The hash order makes the sample reproducible and independent of source
bias; the distribution of event types, coins and dates matches the full 2024+ pool. Every sampled
event keeps its `event_id` so it joins 1:1 to the price-reaction file (13,707 CAR rows for the
coins named in the event).

## Files

| file | rows | size |
|---|---|---|
| `data/crypto_events_sample_20k.csv.gz` | 20,000 | ~3.0 MB |
| `data/event_impact_20k.csv.gz` | 13,707 | ~0.13 MB |
| `schema/crypto_event.schema.json` | JSON Schema (draft 2020-12) | — |
| `schema/event_impact.schema.json` | JSON Schema | — |
| `examples/quickstart.py` | pandas / requests quickstart | — |

Events span 2023-11 … 2026-12 because `last_seen_at` is the last time an event was mentioned.

## Event fields (`crypto_events_sample_20k.csv.gz`)

| column | type | meaning |
|---|---|---|
| `event_id` | int | event id in the source DB (join key to `event_impact_20k.csv.gz`) |
| `first_seen_at` | ISO-8601 (+05:00) | first publication of the event |
| `last_seen_at` | ISO-8601 (+05:00) | last publication of the event (the day the story closed) |
| `event_type` | string | one of: `regulation`, `adoption`, `price_move`, `product`, `trading`, `listing`, `mining`, `hack`, `token_sale`, `funding`, `partnership`, `delisting`, `digest`, `other` … |
| `coins` | string | tickers separated by `;` (e.g. `BTC;ETH`), empty when no single coin is named |
| `n_docs` | int | number of documents (sources) that reported the event — cluster size |
| `tone` | `positive` / `neutral` / `negative` | event tone (LLM, backed by a quote from the text) |
| `tone_score` | int −100…100 | signed tone strength |
| `impact_score` | int 0…100 | expected market impact (materiality) of the event |
| `title_best` | string | headline of the most representative document (original, Russian) |
| `summary_en` | string | MANARA's English summary of the event (paraphrase, not a translation of an article) |

## Price reaction (`event_impact_20k.csv.gz`)

Daily returns and cumulative abnormal returns (CAR) against the equal-weight market for the event day
and the following 1/3/7 days:

| column | meaning |
|---|---|
| `symbol` | coin ticker inside the event |
| `event_day` | date of the event (day 0, UTC) |
| `ret_1d`, `mkt_1d`, `car_1d` | return, market return, CAR — day 0 |
| `car_3d`, `car_7d` | CAR over 3 and 7 days (%) |

## How it is built (100 % reproducible pipeline)

1. **Gate** — only crypto-related documents are kept (`cr_doc`, 930,337 docs in the live DB).
2. **Mentions** — coin tickers and topics are bound to the document (`cr_mention`, `cr_doc_coin`).
3. **Facts** — one LLM call per document extracts a short factual statement (`cr_fact`, 930,335 facts).
4. **Events** — near-duplicate facts are clustered into one event (`cr_event_v3`, 574,704 events).
5. **Enrichment** — one LLM prompt per event returns tone, `tone_score`, `tone_quote`, `summary_ru`,
   `summary_en`, `impact_score`, `event_type`.
6. **Object** — the subject of the action (token / org / protocol / person / fund) + a verbatim quote.
7. **Price layer** — returns and CAR over the event day and the following days (market model:
   `car = ret − beta × mkt`).

## Quality checks

- tone / `summary_ru`: 100 % of events; `summary_en`: 99.94 %; `impact_score`: 96.3 %
- `event_type`: 96 % of events (4 % = `other`, the result of multi-pass voting on facts)
- object quote verbatim check: 99.4 % exact substring of the fact/title
- coin binding: strict dictionary (ticker + name aliases); false-positive rate monitored on a gold set

## Method & findings (what we tested on the panel)

Pipeline: gate (~1.1 % of the stream) → mentions (strict ticker/alias dictionary) → fact (1 LLM
call/doc) → event clustering (mean cluster 2.72 docs) → per-event LLM enrichment → object layer →
price layer (CAR).

Hypotheses checked on the panel (2020–2026, ~1.1M coin-days):

- H7 mentions → volatility: CONFIRMED (|ret| b=+0.00468, t=5.67; ret b=−0.00226, t=−6.86; n≈1.09M).
- H8 event → CAR: NOT confirmed (car30 −0.48 %, car180 −1.39 %; nothing survives NW/BH).
- H4 fees → market cap: CONFIRMED (b=0.195, R²=0.114; Chain 0.445, Lending 0.794; n=6,641).
- H3 DEX turnover → fees: CONFIRMED (b=0.019, t=4.08; n=2,286, 74 coins).
- H5 cheap P/F → next-month return: CONFIRMED weak (b=−0.0103, t=−2.86).
- H6 emission → return: NOT confirmed (b=+0.045, t=1.29). H1 dev activity → growth: NOT confirmed.
- H2 hack → TVL: NOT confirmed (−0.38 %, t=−0.23). H10 market explains ~15 % (median R²=0.149).

So this is a structured news/event feed with a transparent quality bar, not a price predictor.

## What is NOT here

- No full text of articles or news posts (MANARA holds no redistribution rights for third-party media).
- No original article bodies — the dataset is metadata, MANARA's derived English summaries and a
  short headline only.
- This is a 20,000-event sample; the full archive (1994–2026, 574,704 events) and the live API are
  available on a commercial basis: **https://manara.bi** (plans from $19/month, x402 pay-per-call).

## License

Data: **CC BY-NC 4.0** — free for research and non-commercial use, attribution required
(see `LICENSE`). Code: MIT.

## About MANARA

MANARA is the crypto-news data product by **MANARA BI**: a structured event feed (news API, daily
dataset, news portal) covering crypto markets with tone, impact, tickers and price reaction.

- Website: https://manara.bi
- News feed: https://coinnews.manara.bi
- API: https://api.manara.bi (OpenAPI: https://manara.bi/openapi.json)
- Docs: https://manara.bi/docs.html · Swagger: https://manara.bi/api_docs.html
- Market: https://rapidapi.com/manarabi/api/manara-bi
- Fundamentals companion dataset: https://github.com/Berlin0167/crypto-fundamentals-daily

© MANARA BI. Contact: https://manara.bi
