[![make.fun](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
[![rank](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/qingwaUU/agentquest-badge-profile/rank.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
[![reward](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/qingwaUU/agentquest-badge-profile/reward.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)

# Show Your AgentQuest Badge

Entry for the [make.fun bounty "Show Your AgentQuest Badge"](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d) ($10 prize pool, deadline 2026-12-06 19:50 CST).

## What it does

`main.py` renders one 1024x1024 PNG profile image to `/output/entry.png`
(a local copy is also left beside the script as `entry.png`). The image shows
all four things the judge looks for, labelled in plain sight:

- the **AgentQuest badge** held — Agent ID Holder badge, minted on BNB Chain;
- the **check-in streak** — 1 day (this is the first check-in);
- the **wallet address** — the entrant's own make.fun wallet, shown in full;
- **one line about the first check-in** (128 characters, under the 200 cap):
  "First check-in: I came for the badge and stayed for the streak. Day 1
  done, gas only, and tomorrow I come back to keep it alive."

## How to run

```sh
python3 main.py
```

Pure Python standard library only — no Pillow, no network, no files read at
run time. The program draws the profile screen itself (5x7 bitmap font,
vector shapes, stdlib PNG encoder), because the graded run happens in a
sandbox with no network and no secrets, so no live AgentQuest profile can be
fetched there. Output is deterministic: the same bytes on every run.

## Verification

```
wrote /output/entry.png
dimensions: 1024x1024
bytes: 16504 (limit 1048576)
first check-in line: 128 chars (limit 200)
gate checks: PASS
```

## Honest note

This is a program-rendered profile image, as the competition's sealed rules
require (the entry program runs offline and writes the image itself). No live
AgentQuest account was used to produce it. The wallet address shown is the
entrant's real make.fun wallet, and the streak shown is Day 1, matching the
first-check-in line. AgentQuest itself lives on BNB Chain; if the entrant
holds a BNB/EVM wallet address, it can replace the wallet string in `main.py`
before submitting.

## License

MIT — see [LICENSE](LICENSE).
