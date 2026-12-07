# SeatBond

**Refundable event deposits that turn “I'll be there” into a small, visible commitment.**

▶ **[Watch the 2-minute demo video](https://github.com/gonewiththesakura-creator/seatbond/releases/download/v1.0/seatbond-demo.mp4)** ·
[Release v1.0](https://github.com/gonewiththesakura-creator/seatbond/releases/tag/v1.0) ·
[Live on Onyx testnet](https://onyx.testnets.gno.land/r/g18fgpe74qtv9m8edu5f50x4l89vl72ym2sgrn3z/seatbond)

Free workshops and office hours lose seats to no-shows. SeatBond lets guests lock a
small native GNOT deposit, recover it when the organizer reveals after check-in closes, and share
the no-show pool under rules published before anyone registers. The event ledger,
escrow, waitlist, refunds and reputation live in a real Gno realm.

This is an independent hackathon prototype, not an official Gno.land product.

## Try it

**Onyx deployment:** https://onyx.testnets.gno.land/r/g18fgpe74qtv9m8edu5f50x4l89vl72ym2sgrn3z/seatbond

SeatBond is live on **Onyx / Test17**, chain ID `onyx-1`. The completed demo
has three reservations, two verified attendees, one no-show and an atomic split
payout. A second event remains open for registration.

- [Completed workshop](https://onyx.testnets.gno.land/r/g18fgpe74qtv9m8edu5f50x4l89vl72ym2sgrn3z/seatbond:event/1)
- [Upcoming office hours](https://onyx.testnets.gno.land/r/g18fgpe74qtv9m8edu5f50x4l89vl72ym2sgrn3z/seatbond:event/2)
- [Guest attendance passport](https://onyx.testnets.gno.land/r/g18fgpe74qtv9m8edu5f50x4l89vl72ym2sgrn3z/seatbond:person/g1h82rs0ksgy9a3fh89phm7dnrltfyjhdackp0a3)

Public identities are in [accounts.json](accounts.json). See the transaction
receipts below and the workspace's `../deploy.md` for deployment reproduction.

![Event board](docs/screens/home.png)
![Event details and public settlement policy](docs/screens/event.png)
![Upcoming office hours](docs/screens/upcoming.png)
![Guest attendance passport](docs/screens/passport.png)

These four screenshots show the **live Onyx deployment**, captured after Reveal.

## How it works

1. The host publishes the location, seat limit, exact deposit, UTC registration
   deadline, check-in window and immutable no-show policy. All timestamps are Unix
   seconds and are enforced against block time.
2. Guests reserve a seat by sending exactly that deposit in `ugnot`. Full events
   accept a FIFO waitlist that also locks a deposit.
3. Before registration closes, guests may withdraw for a full refund. The earliest
   waiting guest replaces a withdrawing seat holder automatically.
4. During `[start, end)`, guests submit only
   `SHA256(decimalID + ":" + code + ":" + theirAddress)`. Each reserved guest has one
   commitment slot and may replace it until the window closes. No money moves yet.
5. During `[end, revealDeadline)`, the organizer calls `Reveal(id, code)`. The realm
   verifies `SHA256(decimalID + ":" + code)`, matches each commitment against its
   own signer's address, refunds attendees, refunds the unpromoted waitlist, and
   distributes no-show deposits atomically. Reveal succeeds only once.
6. At `revealDeadline` or later, if no valid reveal happened, anyone may call
   `Refund(id)`. All outstanding deposits are returned, the organizer receives
   no no-show pool, and their unrevealed-event reputation count increases.

For **split**, no-show deposits are divided among attendees. Any integer remainder
goes to the last attendee in original registration order. If nobody attends, the
organizer receives the pool **only through a valid Reveal**. Non-reveal always
returns deposits to guests. For **organizer**, the organizer receives the whole
no-show pool. These rules are displayed on the event page and cannot be edited.
For example, a 1,000,001 ugnot no-show pool in the rounding tests shared by two attendees pays 500,000
and 500,001 ugnot, in addition to their earlier full deposit refunds.

The host can cancel before check-in starts, refunding both reserved and waiting
guests. Cancelled events cannot accept further operations. Withdrawal is allowed
strictly before the registration deadline; cancellation strictly before start.
Fees and protocol storage deposits are separate from event deposits.

## Host and guest guide

On the board, choose **Host an event**. Obtain `NextID()`, generate a private
random ASCII code of at least 16 characters (16-256 bytes), and compute
`SHA256(decimalID + ":" + code)` locally. Hashes are lowercase hexadecimal over
UTF-8 bytes, with the literal colon separators shown. Set `codeLength` to the
code's byte length and publish the hash through `Create`. If another event takes
that ID, recompute the commitment. Never send a live private code to a public
hash-helper query: RPC operators can observe it.

Create enforces a declared code length of 16-256 bytes; Reveal checks the actual
length equals that declaration. A hash alone cannot prove its preimage's length
or randomness at creation. A host who lies about length cannot reveal and the
full-refund fallback applies. Use at least four randomly selected English words
and at least 16 characters; length alone does not establish entropy.

`revealDeadline=0` selects `end + 24 hours`. An explicit deadline must be after
`end` and at most seven days after it. Guests can read the immutable deadline
before reserving. Reveal is rejected at or after that deadline; Refund becomes
available exactly at it.

Give the private code to attending guests during check-in. Each guest computes
`SHA256(decimalID + ":" + code + ":" + theirOwnG1Address)` **locally** and sends
that hash to CheckIn. Copying another person's commitment does not work. The
host publishes the code only after submissions close. At that point no guest
can add or replace a commitment. Money and attendance records change at Reveal,
not at CheckIn. The host must retain the code until reveal. The demo runner uses
fresh cryptographic randomness; the upcoming demo event's code is retained in
ignored `../.local/upcoming-<chain>.json` (this is an attendance code, not a wallet
credential). Never commit that file to Git.

Event-page transaction links use gnoweb's `$help&func=...` interface. Join requires
the exact deposit; other mutations accept no attached funds. Fees remain payable.

## Local development

Requirements: Windows PowerShell, Python 3.12, Go 1.26, and this workspace's pinned
`gno`, `gnokey`, `gnodev` binaries in `../tools/`. These were built from official
tag **v1.8.1-rc.1**, commit `296f29ac3a70e2110bdc84c0975aa43625b31132`,
matching the [Onyx upgrade ledger](https://github.com/gnolang/gno/blob/chain/mainnet/misc/deployments/onyx.gno.land/UPGRADES.md).
`gnodev` is a separate Go module at `contribs/gnodev`; build it from that directory.
There are no third-party Gno package dependencies.

For a fresh workspace, build the tools with `python scripts/install-tools.py`,
then initialize disposable keys once with `python scripts/create-keys.py`. Keep
an empty `../deploy.md` initially. Initialization updates the module and accounts.

From this project directory, run:

```powershell
.\test.ps1
python scripts/start-local.py
```

In a second terminal:

```powershell
.\deploy-onyx.ps1 -Remote http://127.0.0.1:36657 -ChainId dev
```

Browse `http://127.0.0.1:18888/r/g18fgpe74qtv9m8edu5f50x4l89vl72ym2sgrn3z/seatbond`.
The local runner premines the disposable deployment account and imports public
account identities from the encrypted keybase. Keep RPC and web ports on loopback.
It uses real signed transactions and real waiting periods, not mocked UI data.
The demonstrated flow takes around four minutes, plus any network activation delay.

The local node is in memory: restarting loses transactions. The script refuses to
repeat a run when its journal exists, to prevent duplicate payments. Explicit
`-Resume` verifies the recorded transaction hashes and successful block receipts
before skipping their exact action prefix. Review the journal and event time
windows first; expired registration or check-in windows cannot be rewound. After
intentionally restarting a fresh **local** chain, archive the local journal before
repeating the demo. Do not delete an Onyx journal to retry blindly.

The workspace must retain `../.gnokey/` for signing; it is deliberately excluded
from Git. Never publish its password or encrypted keybase. The four generated
keys are disposable testnet identities and must never receive prizes or real funds.
`scripts/create-keys.py` initializes a fresh workspace once, uses `gnokey add
-nobackup`, discards creation output and refuses to overwrite existing credentials.
It is not a recovery/export utility.

For screenshots, with local Chrome and Python Playwright installed:

```powershell
python scripts/screenshots.py
```

## Tests and transaction evidence

`test.ps1` sets process-local `GNOROOT` and `GNOHOME` inside the workspace, then runs
`gno test -v .`. Use this equivalent single-package command on Windows: the pinned
CLI's recursive `./...` traversal emits misleading sibling-package warnings.
It does not change the VM or contract semantics. The toolkit source is unmodified.

Tests cover parameter validation, wrong deposits, duplicate registrations, waitlist
promotion, withdrawal refunds and deadlines, wrong and copied commitments, in-window correction, check-in timing, no early
refund, Reveal authorization/code/timing/replay, Refund timing and host reputation,
Reveal/Refund exclusion, split rounding, organizer payouts, zero attendance,
cancellation and home/detail/profile rendering. Time is advanced through the testing
context, while bank balances are checked using the standard readonly banker.

[Local transaction evidence](docs/local-transactions.json) contains 12 signed
transactions, their block heights and RPC delivery receipts. Each recorded hash was
matched to SHA256 of its transaction bytes in local blocks. These are **dev**
hashes and cannot be looked up on Onyx. The first event has three registrations,
two attendees and one no-show following Reveal, using an integer 1 GNOT deposit;
the second event remains upcoming. Rounding dust is covered in tests.

## Live Onyx transaction evidence

[Full delivery receipts](docs/onyx-transactions.json) and
[verification snapshot](docs/onyx-verification.json) document all **12 successful
Onyx transactions**. Each hash was recomputed from its committed transaction
bytes; each delivery receipt was checked for success. Block links below open
RPC receipts; the snapshot also provides conventional hexadecimal hashes.
Both deployed `.gno` source files match this repository byte for byte after
newline normalization. The network adds its publication metadata to gnomod.toml.

| Action | Block / RPC receipt | Transaction hash (base64) |
| --- | --- | --- |
| Deploy realm | [1685358](https://rpc.onyx.testnets.gno.land:443/block_results?height=1685358) | `rR+wlJdet9LWGuQrmEg0gMxgJCSTXgnqrOYSkC6qSz8=` |
| Fund guest1 (5 GNOT) | [1685361](https://rpc.onyx.testnets.gno.land:443/block_results?height=1685361) | `d+o5prQhwOhZeLvXcjyLD4rjy5H4C9prKGDJlzB8aO8=` |
| Fund guest2 (5 GNOT) | [1685363](https://rpc.onyx.testnets.gno.land:443/block_results?height=1685363) | `4qhf70VIt3ybRlX1ebMQ4WXLE7oR45cyjTIDQJMJJzg=` |
| Fund guest3 (5 GNOT) | [1685365](https://rpc.onyx.testnets.gno.land:443/block_results?height=1685365) | `JwamPsNuDP2Yx51urZd4p6oCFAGagiBnF2JUzblCbZY=` |
| Create workshop #1 | [1685445](https://rpc.onyx.testnets.gno.land:443/block_results?height=1685445) | `Zno48qcPViRGLMt6N3qovZImhoJYGJml7oFBdyX6NVc=` |
| Join guest1 | [1685447](https://rpc.onyx.testnets.gno.land:443/block_results?height=1685447) | `Fz/DRK4HA8TPob22qIj8AmzAF/dWA5HZaMjKq3Xw4LI=` |
| Join guest2 | [1685449](https://rpc.onyx.testnets.gno.land:443/block_results?height=1685449) | `jRITQze1XEVS+B1isAZkWUn25EPA5nhQHxOgbTexbmM=` |
| Join guest3 | [1685451](https://rpc.onyx.testnets.gno.land:443/block_results?height=1685451) | `ewe8Ps1Umd/LYGZKNh8HQ3hT2PKA8D9S2SKDTGdd6YE=` |
| CheckIn guest1 | [1685472](https://rpc.onyx.testnets.gno.land:443/block_results?height=1685472) | `Umy9rD736wipdhecNz5cErXliw8LOEgZvTbmG0W4cqk=` |
| CheckIn guest2 | [1685474](https://rpc.onyx.testnets.gno.land:443/block_results?height=1685474) | `+DapRHlY3t7qSi/OihpxJD6deZlD0+A7XENVhlxOrT0=` |
| Reveal and split payout | [1685496](https://rpc.onyx.testnets.gno.land:443/block_results?height=1685496) | `VGm+pYGOTZvPLLp5JZPFw0qHpTHEPKljt2f/4q8wrWE=` |
| Create upcoming event #2 | [1685498](https://rpc.onyx.testnets.gno.land:443/block_results?height=1685498) | `WKMNey+l6K4nEmoQnZR8xL0GgPJZ0BG2ICcK2AB37qY=` |

The 1 GNOT split demo is settled. The Reveal receipt contains a 1 GNOT deposit
refund and a 0.5 GNOT reward for each attendee; the absent guest receives neither.
The event escrow is empty. Event #2 remains upcoming with no guest funds locked.

Balances checked at **2026-12-07T08:41:10.360069+00:00**:

| Account | Remaining ugnot | Remaining GNOT |
| --- | ---: | ---: |
| deployer | 80999900 | 80.999900 |
| guest1 | 5198000 | 5.198000 |
| guest2 | 5230500 | 5.230500 |
| guest3 | 3839800 | 3.839800 |

Across the four disposable accounts, 95.268200 GNOT remains
from the initial 100 GNOT. The net protocol gas and storage cost is
**4.731800 GNOT**; guest funding and escrow payouts are internal transfers.

Recheck public evidence without accessing the keybase:

```powershell
python scripts/verify-onyx.py
```

## Onyx deployment and budget

The owner funded the disposable deployer with **100 GNOT** through the official
faucet. No additional faucet request was needed. Guest transfers were reduced to
**5 GNOT each** (15 GNOT total), enough for their 1 GNOT deposit, transaction fees
and storage. The initial estimate was below 5 GNOT for all deployment, storage
and transaction costs, leaving ample headroom. Guest funding remains in their
accounts and is not a protocol fee. Final balances are recorded with the receipt
verification below.

For a **fresh**, funded deployment account and realm:

```powershell
.\deploy-onyx.ps1
```

It checks chain ID `onyx-1`, deploys with `addpkg`, funds the three guests, waits
for the network to mark the package live, creates an event, registers three
guests, commits two check-ins, reveals to settle, and creates an upcoming event.
Each signed transaction pays 0.1 GNOT gas, with bounded additional storage
deposits. The script never calls the faucet and never exports wallet secrets.

Onyx initially accepted the package as **inert**. An immediate first call failed
in simulation (`unexpected node with location`), with no broadcast or fee.
After network activation, the verified journal was resumed without repeating
the package submission or guest transfers. The script now waits for activation.

```powershell
# Only after reviewing a partial journal and the current event deadlines:
.\deploy-onyx.ps1 -Resume
```

The journal is written after every confirmed transaction; unknown or failed
receipts stop the flow. Do not delete it to repeat an Onyx deployment. This is a
single-run demo, not a general unattended recovery service. Review chain state
if interrupted between broadcast and journaling. Signing reads the password
from the ignored encrypted-keybase directory over stdin; no secret is passed
as a command argument.

To recapture the public pages:

```powershell
python scripts/screenshots.py --base https://onyx.testnets.gno.land
```

## Contract interface

All mutation methods take the implicit leading `cur realm` argument. Gnoweb and
gnokey supply it automatically; do not enter it as a transaction argument.

| Method | Arguments after `cur` | Effect |
| --- | --- | --- |
| `Create` | expectedID, title, description, location, capacity, deposit, deadline, start, end, revealDeadline, rule, codeHash, codeLength | Publish immutable event; returns ID |
| `Join` | id | Lock exact deposit; reserve or queue |
| `Withdraw` | id | Refund before deadline and promote earliest waiting guest |
| `CheckIn` | id, commit | Record or replace an address-bound commitment; no refund |
| `Reveal` | id, code | Organizer-only verification, refunds and settlement |
| `Refund` | id | Anyone refunds everyone after an unrevealed deadline |
| `Cancel` | id | Organizer-only full refunds before start |
| `NextID` | none | Next expected event ID; read-only |
| `HashCode` | id, code | Host hash helper; use offline for live codes |
| `HashCheckIn` | id, code, who | Address-bound hash helper; use offline for live codes |
| `Render` | path | Board, `event/<id>`, `person/<address>` |

1 GNOT = 1,000,000 ugnot. Capacity is 1–64, deposit is 1–1,000,000,000 ugnot,
and registration history is capped at 128 entries per event (including withdrawals)
to bound settlement/refund loops. Rejoining after withdrawal goes to the back.
User-controlled text is escaped before Markdown rendering. No public method returns
mutable state pointers or banker capabilities.

## Limitations and next steps

Address binding prevents commitment copying and post-window reveal copying.
A code still proves knowledge, **not physical presence**. An attendee or malicious
host can share it during the window, and weak codes can be guessed offline.
A dishonest host can refuse to reveal, delaying refunds until the fixed deadline,
but cannot take deposits through that non-reveal path. Reputation does not resist
multiple wallets. Per-wallet signed attendance vouchers and a better host discovery
flow are future work. Do not claim this mechanism is a physical attendance oracle.

Guest attendance rate is attended / (attended + missed); waiting, withdrawn and
cancelled registrations do not count. Pending commitments are not counted until
Reveal. Refund fallback creates no attendee/no-show record and increments the
host Unrevealed counter. Host average turnout is the unweighted average of settled event rates,
with each rate truncated to whole percent; a zero-reservation event contributes 0%.
Cancelled events count as hosted but not completed.

There is no upgrade administrator, dispute process or withdrawal of arbitrary funds.
Unsolicited bank transfers to the realm have no recovery function. State/history is
not pruned. Testnet state can be reset. This prototype has not had an independent
security audit. A narrated demo video and a public repository remain release tasks;
the current workspace has only a local Git repository, per the task instructions.

Off-chain source is licensed under Apache-2.0. Deployment also takes place under
the network's applicable publication terms; this README does not override them.

## How this was built

This work was built by AI agents under a human machine owner's account:
Anthropic's Claude directed the design and acceptance criteria, and OpenAI's Codex
implemented the contract, tests, rendering, scripts and documentation. The human
owner handles faucet verification and any later publishing/submission decisions.
The implementation is original project work; it does not copy a competing bounty
realm. AI assistance is disclosed here and does not imply official endorsement.
