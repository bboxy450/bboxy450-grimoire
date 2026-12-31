# Company distillation

[Open the spell](company-distillation.den). Wheelhouse promises a same-day puncture repair. Who owns that promise, and where would you look for a payment? Start with [eleven synthetic evidence excerpts](evidence.csv) by bboxy450, revision 1. No accounts, model calls or live systems are needed.

## Build and inspect

From the repository root with Python 3.11+ and [e-den](https://github.com/bboxy450/bboxy450-den) on PATH, use a fresh output directory. Only the Python step writes records. The two Den commands read them offline.

```sh
spell=grimoire/company-distillation
out=$(mktemp -d)/graph
python3 "$spell/distill.py" "$spell/evidence.csv" "$out"
e-den check "$spell/company-distillation.den" "$out"
set --
for file in "$out"/*.den; do
    id=$(basename "$file" .den)
    if [ "$id" != company ]; then set -- "$@" --bind "$id" "$file"; fi
done
e-den graph "$out/company.den" "$@"
python3 -m unittest discover -s tests -p test_company_distillation.py -v
```

Expect exit 0, 12 sound records including the spell, and 11 graph nodes. Without Den, inspect the files and run the Python tests. Compilation stays unchecked until you repeat with e-den available. Keep the input revision, Python and Den revisions, commands, exits and graph JSON together locally.

```mermaid
flowchart LR
  company --> promise
  promise --> riders
  promise --> repair
  repair --> mechanic
  repair --> pump
  repair --> checkout
  checkout --> orders
  orders --> receipt
  orders --> inspection
  inspection --> calibration
```

Follow each include to the matching file. The rota names the mechanic. The till sends work to Orders. Ledger row 9 records 20 USD for job 42. It cannot establish same-day delivery. The commuter preference is inferred and the gauge calibration date remains unknown.

## Try your own evidence

Start with a promise you can check. For example, take a repair shop’s price board, shift rota and one redacted receipt from the same day.

1. Copy the shop’s stated purpose from its charter into the company row. Use the public business name in the sentence. The graph displays “Wheelhouse keeps commuters riding” as its title and points to charter-1 in its intent.
2. Give the board photo a reference like menu-2. Transcribe the price and deadline into the promise row. Ask what has to happen to deliver it. Follow one job through the work order, rota and till, adding each handoff to the previous row’s needs.
3. Match the receipt to that job before recording the payment. If a step lacks evidence, write the open question as an unknown. If the ledger disagrees, keep both rows under the same ID. The graph asks readers to compare sources without endorsing either amount.

Copy the CSV header. Use one row per source statement, extracting a single fact per ID. Keep only public excerpts and opaque source references to a fixed revision. Redact first. The sheet and compiled graph both expose the text you provide.

- Use `company` for the purpose. Give each dependency a short lowercase ID and kind starting with a letter, using letters, digits and underscores. List direct dependencies in `needs`, separated by spaces. Split feedback loops into distinct events. Missing, circular and disconnected records fail with exit 1.
- Mark a direct report `observed`, a conclusion `inferred`, or a question `unknown`. These are your evidence judgments. The script cannot establish truth. Each locator is the ID within this graph. Operations are descriptive only.
- Append `audit-2,receipt,transaction,observed,Rider paid 15 USD,` and rebuild in a new directory. Expect both sources and a conflict. Any difference in wording, kind, status or dependency set for one ID calls for review. Includes show all candidates. Stop at disputed links until reconciled.
- Delete the receipt row instead. Expect exit 1 naming the missing receipt. A missing sheet or existing output directory gives exit 2. Correct the input or choose a fresh destination before retrying.
