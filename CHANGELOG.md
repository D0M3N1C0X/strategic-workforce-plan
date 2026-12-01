# Changelog

What changes in each version. Format [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- **Supply** (`src/supply.py`): today's 3,443 people projected over FY2027-FY2029 with a Markov model (exit,
  promotion, stay), rates from FY2026, tenure bands for new joiners, the rates' own uncertainty in the range.
- **Backtest:** seven candidate rules estimated on July-December 2025 and scored on January-June 2026; the chosen
  rule is the one that wins (one exit rate with tenure); interval coverage checked on cells and on the total.
