# Wealth Playbook Toolkit

[![Live](https://img.shields.io/badge/Live-shimrana00--ux.github.io-2ea44f)](https://shimrana00-ux.github.io/wealth-playbook-toolkit/) [![Eleanor Ridge](https://img.shields.io/badge/Eleanor_Ridge-200_tools-0b3d2e)](https://shimrana00-ux.github.io/fin/) [![Built by Shimran Alam](https://img.shields.io/badge/Built_by-Shimran_Alam-blue)](https://github.com/shimrana00-ux)

An independent financial-education product in the Eleanor Ridge portfolio.

The browser calculator illustrates dividend income math with visible assumptions. The Python utilities support repeatable video-production workflows for The Wealth Playbook channel.

## Browser tool

Open the [live dividend income calculator](https://shimrana00-ux.github.io/wealth-playbook-toolkit/). It estimates position value, illustrative annual/monthly dividends, and capital/share counts for a user-entered income target.

**Model limits:** constant indicated yield is assumed. Taxes, fees, price changes, reinvestment timing, inflation, and dividend cuts are not modeled. Outputs are illustrative, not forecasts or guarantees.

## Python utilities

- **dedupe.py** checks a proposed video topic against the existing topic history.
- **captions.py** creates word-timed ASS captions for vertical video workflows.
- **topics_used.txt** stores the channel's covered-topic list.

Python 3; no paid APIs required.

## Quality and privacy

- Calculator output is rendered with DOM text nodes rather than injecting user-derived HTML.
- Numeric inputs are bounded and non-finite or negative values are handled safely.
- The calculator runs in the browser and does not require account creation.
- No financial result should be represented as guaranteed income or verified investment performance.

## Development

Run the browser tool from the repository's GitHub Pages deployment. Python utilities can be run with Python 3 from the repository root.

MIT License.
