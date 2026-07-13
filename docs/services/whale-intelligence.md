# Whale Intelligence Engine

## Purpose

The Whale Intelligence Engine detects whether large market participants
appear to be accumulating or distributing an asset.

## Inputs

- Symbol
- Buy Volume
- Sell Volume

## Outputs

- WhaleAssessment
    - whale_score
    - confidence
    - direction

## Current Version

Version 1 uses deterministic buy/sell volume ratios.

## Future Enhancements

- Exchange inflow/outflow
- On-chain wallet monitoring
- Stablecoin flows
- OTC transfer detection
- Exchange reserve changes
