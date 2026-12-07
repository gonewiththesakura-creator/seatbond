# SeatBond

**Refundable event deposits that turn “I'll be there” into a small, visible commitment.**

Free workshops and office hours lose seats to no-shows. SeatBond lets guests lock a
small native GNOT deposit, recover it immediately when they check in, and share
the no-show pool under rules published before anyone registers. The event ledger,
escrow, waitlist, refunds and reputation live in a real Gno realm.

This is an independent hackathon prototype, not an official Gno.land product.

## Try it

**Onyx deployment:** TESTNET_DEPLOYMENT_PENDING

The contract has been tested and exercised on a local gnodev chain. Onyx deployment
is waiting for a human to obtain faucet tokens through hCaptcha. The expected
realm is `gno.land/r/g18fgpe74qtv9m8edu5f50x4l89vl72ym2sgrn3z/seatbond`.
There are no Onyx transactions yet. Public account addresses are in
[accounts.json](accounts.json); deployment details and transaction hashes are in
the workspace's `../deploy.md`.

![Event board](docs/screens/home.png)
![Event details and public settlement policy](docs/screens/event.png)
![Guest attendance passport](docs/screens/passport.png)

These screenshots show the **local chain**, not a public testnet deployment.

## How it works

1. The host publishes the location, seat limit, exact deposit, UTC registration
   deadline, check-in window and immutable no-show policy. All timestamps are Unix
   seconds and are enforced against block time.
2. Guests reserve a seat by sending exactly that deposit in `ugnot`. Full events
   accept a FIFO waitlist that also locks a deposit.
3. Before registration closes, guests may withdraw for a full refund. The earliest
   waiting guest replaces a withdrawing seat holder automatically.
4. During `[start, end)`, reserved guests submit the host's check-in code. A valid
   check-in immediately refunds the deposit and records attendance.
5. At or after `end`, anyone may settle once. Unpromoted waitlisted guests receive
   a full refund. Reserved guests who never checked in become no-shows.

For **split**, no-show deposits are divided among attendees. Any integer remainder
goes to the last attendee in original registration order. If nobody attends, the
organizer receives the pool. For **organizer**, the organizer receives the whole
no-show pool. These rules are displayed on the event page and cannot be edited.
For example, a 1,000,001 ugnot no-show pool shared by two attendees pays 500,000
and 500,001 ugnot, in addition to their earlier full deposit refunds.

The host can cancel before check-in starts, refunding both reserved and waiting
guests. Cancelled events cannot accept further operations. Withdrawal is allowed
strictly before the registration deadline; cancellation strictly before start.
Fees and protocol storage deposits are separate from event deposits.

## Host and guest guide

On the board, choose **Host an event**. Obtain `NextID()`, choose a strong random
code privately, and compute lowercase hexadecimal `SHA256(decimalID + code)`
(UTF-8, no separator). `HashCode(id, code)` documents the calculation, but do not
publish a real code through a public query or transaction before check-in.
Submit its commitment to `Create`, using that ID as `expectedID`. If another host
creates an event first, creation aborts; recompute the commitment for the new ID.

Open an event to reserve, withdraw or check in through gnoweb's `$help&func=...`
transaction links. Join requires the exact published deposit; all other methods
require no attached funds. The wallet still pays normal transaction fees. Give
the code to guests when check-in opens. After the window, choose **Settle event**.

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
The demonstrated flow takes around two minutes.

The local node is in memory: restarting loses transactions. The script refuses to
repeat a run when its journal exists, to prevent duplicate payments. After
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
promotion, withdrawal refunds and deadlines, wrong codes, early/late/repeated
check-in, exact refunds, split rounding, organizer payouts, zero attendance,
premature/repeated settlement, cancellation authorization and refunds, closed-event
guards, and home/detail/profile rendering. Time is advanced through the testing
context, while bank balances are checked using the standard readonly banker.

[Local transaction evidence](docs/local-transactions.json) contains 12 signed
transactions, their block heights and RPC delivery receipts. Each recorded hash was
matched to SHA256 of its transaction bytes in local blocks. These are **dev**
hashes and cannot be looked up on Onyx. The first event has three registrations,
two attendees and one no-show; the second event remains upcoming.

## Deploy to Onyx after funding

The machine owner must open https://faucet.gno.land, select Onyx, complete hCaptcha
and fund **g18fgpe74qtv9m8edu5f50x4l89vl72ym2sgrn3z**. The script funds each guest
with 60 GNOT and needs additional deployment, storage and gas funds; a 300 GNOT
faucet grant provides room for this demo.

```powershell
.\deploy-onyx.ps1
```

It verifies chain ID `onyx-1`, deploys with `addpkg`, funds guests, publishes the
first event, registers three guests, checks in two, settles, and creates the next
event. It journals each transaction and appends hashes to `../deploy.md`. On success
it replaces the deployment placeholder above. The code never calls the faucet.
If a transaction fails, inspect the journal and chain state before proceeding;
the script intentionally refuses automatic retries of partial deployments.

## Contract interface

All mutation methods take the implicit leading `cur realm` argument. Gnoweb and
gnokey supply it automatically; do not enter it as a transaction argument.

| Method | Arguments after `cur` | Effect |
| --- | --- | --- |
| `Create` | expectedID, title, description, location, capacity, deposit, deadline, start, end, rule, codeHash | Publish immutable event; returns ID |
| `Join` | id | Lock exact deposit; reserve or queue |
| `Withdraw` | id | Refund before deadline and promote earliest waiting guest |
| `CheckIn` | id, code | Verify commitment and refund reserved guest |
| `Settle` | id | Refund waitlist, distribute no-show pool, record reputation |
| `Cancel` | id | Organizer-only full refunds before start |
| `NextID` | none | Next expected event ID; read-only |
| `HashCode` | id, code | SHA256 commitment helper; read-only |
| `Render` | path | Board, `event/<id>`, `person/<address>` |

1 GNOT = 1,000,000 ugnot. Capacity is 1–64, deposit is 1–1,000,000,000 ugnot,
and registration history is capped at 128 entries per event (including withdrawals)
to bound settlement/refund loops. Rejoining after withdrawal goes to the back.
User-controlled text is escaped before Markdown rendering. No public method returns
mutable state pointers or banker capabilities.

## Limitations and next steps

A shared code proves knowledge, **not physical presence**. The first successful
transaction makes it public; guests can share it or observe it on-chain. Organizers
can withhold it, and fake attendance or multiple wallets can distort reputation.
This is a social commitment tool for trusted communities, not an attendance oracle.
Next steps are wallet-bound signed attendance vouchers and better host discovery.

Guest attendance rate is attended / (attended + missed); waiting, withdrawn and
cancelled registrations do not count. Pending reserved guests are not counted until
settlement. Host average turnout is the unweighted average of settled event rates,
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
