# MEH–ECHO transfer-fee review

An independent Python review aid for the published transfer conditions between
ONEOK East Houston (MEH) and Enterprise Crude Houston (ECHO). Twenty-two
synthetic cases demonstrate conditional fee calculations and explicit review
of missing evidence. It uses the Python standard library.

## Public rules used

Source snapshot: **11 December 2026**.

| Direction | Operator source | General fee | Qualified mismatched-buyer fee |
| --- | --- | ---: | ---: |
| MEH → ECHO | [ONEOK HOU Futures](https://www.oneok.com/customers/rpco/crude-oil/hou-futures) | 0.10 USD/bbl | 0.00 USD/bbl |
| ECHO → MEH | [Enterprise transfer conditions](https://www.enterpriseproducts.com/media-library/epd/501fa12f-9ce6-4c8e-90e4-5cfda6c7399b.pdf) | 0.10 USD/bbl | 0.00 USD/bbl |

The published mismatched-buyer conditions relate to HOU volumes delivered at
a non-preferred terminal and transferred during the HOU delivery month. Both
operator sources state validity through 31 December 2028. Transfers outside
that delivery month use the published general fee. The
[ICE announcement of 29 January 2025](https://s2.q4cdn.com/154085107/files/doc_news/Enterprise-and-ONEOK-Extend-Terminal-Transfer-Fee-Waiver-for-ICE-Midland-WTI-HOU-Crude-Deliveries-to-the-End-of-2028-2025.pdf)
also addresses EFP/ADP waiver proof supplied to the operator.

The source, applicable customer terms, quality requirements, eligibility and
accepted waiver evidence need review for actual transfers. This program takes
that review as an input with a record reference; it does not perform it.

## Run

Python 3.10 or newer. No API credentials or third-party packages are required.

```sh
python run_checks.py
python meh_echo_check.py fixtures/cases.json
```

The recorded run matched all **22 of 22** expected synthetic results. The cases
cover both directions, general and waived transfers, an out-of-month transfer,
unverified mismatch, EFP/ADP evidence, source expiry, historical dates outside
the card's scope, missing contract/quality review and invalid inputs.

## Read a result

Each result reports the conditional classification, rate, public-fee amount,
invoice difference, source and missing evidence. `unverified` leaves the rate
and amount empty. `expired_source` requires an updated source.

For a synthetic 500,000-barrel general transfer:

```text
500,000 bbl × 0.10 USD/bbl = 50,000.00 USD
```

An invoice difference is a candidate for review. Accepted contractual
entitlement and a confirmed financial correction are needed before reporting
recovered cash. No operational saving has been measured by this repository.

## Input evidence

The examples' `verified` flags and `SYNTHETIC-REVIEW-ONLY` references are test
data. For operational use, a responsible reviewer would need to verify:

- transfer direction, actual barrel quantity and dates;
- applicability of the public conditions and customer terms;
- crude quality and transfer eligibility;
- the buyer's HOU terminal preference and actual delivery;
- acceptance of EFP/ADP waiver evidence where relevant.

Monetary arithmetic uses Decimal and half-up cent rounding, an explicit
prototype convention to be reconciled with the applicable contract. This
dated card declines historical transfers before 29 January 2025 and dates
after the published validity end; it does not automatically refresh its sources.

## Scope

This repository is an independent contribution by Philipp Gandolfi using
public sources and synthetic records. It has not been reviewed or endorsed by
ONEOK, Enterprise or ICE. Original operator documents and customer records
are excluded. The code covers this limited fee review and does not reconcile
an entire invoice or independently establish a waiver entitlement.
