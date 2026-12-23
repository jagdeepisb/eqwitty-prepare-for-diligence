<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg">
    <img src="assets/banner-light.svg" alt="eqwitty. Which claims can you defend?" width="900">
  </picture>
</p>

# Prepare for Due Diligence

Turn the claims in your pitch into answers you can defend in a meeting. Use the method to reconstruct a number, rehearse a hard follow-up, or decide which claim to hold until you have better evidence.

Copy the [full prompt](prompts/website.md) into a private assistant and add your decision and available records. You can leave the version out. The assistant checks the latest published stable edition by default. If access or verification fails, it can still complete the supported work from the prompt and should explain the limits.

[Copy the master prompt](prompts/master.md) · [Read the founder guide](methodology.md) · [Open the editable workpaper](templates/decision-record.md)

The [reading edition](reading/index.html) brings the guide, workpaper and copyable prompt together. Open it in a browser from a downloaded repository for offline use.

## Start with a decision

Tell the assistant what you need to decide, who will ask the questions and which records you can use privately. A concept sketch is enough to rehearse what you know and design a first test. An operating business can reconcile customer, cash and ownership claims before the meeting.

Copy the full prompt above when working offline. For an assistant with repository access, use this short invocation.

```text
Prepare me for diligence on [decision].
Use my records for private rehearsal.
Use the GitHub repository
jagdeepisb/eqwitty-prepare-for-diligence.
Check the latest stable release unless I specify a revision. Verify its full commit and required files. If unavailable, disclose the gap and ask for the full offline prompt.
Follow prompts/master.md at that SHA.
List unavailable paths. Give me answers,
open questions and actions due.
```

## See a founder answer the hard question

A fictional manufacturer projects $44,000 of cash on June 21 if a customer pays on time. Paying a supplier on June 3 would first take cash to $6,000, below the board's $12,000 floor. The founder rehearses why the order must wait, what would change the answer, and what remains unknown about production and IP. [Read the interview and finance handoff](examples/loom-yard.md).

## Find the workpaper you need

| Question | Start here |
| --- | --- |
| Where do I start with a sketch or partial records? | [Choose a route](methodology.md) |
| Who paid, what did we earn, and can we fund the next obligation? | [Commercial and cash workpapers](handbook/commercial.md) |
| Who can sign, what can we deliver, and which rights can we substantiate? | [People, capacity and rights](handbook/operations.md) |
| What changes when records arrive late, cash restrictions overlap or a subtotal identifies a buyer? | [Revisit the decision](handbook/decision-changes.md) |
| How do I trace an answer, assign an owner and review a change? | [Private decision record](templates/decision-record.md) |
| How do I check a dated cash bridge offline? | [Reproduce the example](tools/README.md) |

## Use the files

[Open the offline reader](reading/index.html) · [Sources and limits](research/sources.md) · [How to verify this edition](RELEASE.md)

Download and extract the repository first. Keep your completed work in a separate private folder. The examples are fictional. Review the evidence, timing and assumptions before relying on a conclusion.

## Licensing

Original methodology, educational content, prompts and instructional templates use [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Original code, scripts and automated tests use [MIT](LICENSES/MIT.txt). All rights reserved for Eqwitty branding, logos and visual identity. Fonts and other third-party material retain their own terms.

See the [licensing guide](LICENSE.md) for attribution and mixed files, and [notices](NOTICE.md) for credits and third-party rights.

**eqwitty.** · [tryeqwitty.com](https://tryeqwitty.com)

## Independent retention controls

Two accounts paid in the base window. One returned and one new account joined. If an independent record confirms both later accounts and their net receipts, retention is one of two. With missing receipt controls it stays unknown.

Use this fictional check before relying on the editable [decision record](templates/decision-record.md). The [automated example](tests/test_decision_check.py) shows the inputs and expected result.
