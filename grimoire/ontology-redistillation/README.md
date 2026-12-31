# Ontology redistillation · field manual

On Monday the workshop desk used a book. A week later its instructions mention a ticket. Can a reader find the two sentences, see what stayed the same and challenge the connection between them?

[Run the spell](ontology-redistillation.den) with [two synthetic inventories](evidence.json) by bboxy450. [The companion](redistill.py) builds two linked sets of Den recipes and a comparison. It reuses [Company distillation](../company-distillation/) for evidence validation, dependency closure and writing Den syntax. Keep both folders together. The comparison stops on ambiguous identity. Company distillation alone can retain competing accounts.

For a larger example, explore the [Singularity atlas](https://den.bboxy450.lol/architecture/) or download its [Den package](https://den.bboxy450.lol/architecture/Singularity.zip). Those addresses can change contents. Section 4 identifies the exact generator and inputs. Section 5 gives acceptance criteria for a reader. This spell ships no browser or publishing step.

## 1. Make the smallest round trip

Work from a trusted Grimoire checkout with Python 3.11+ and [e-den](https://github.com/bboxy450/bboxy450-den) (tested with 0.5.0). Check the companion and the sibling distiller before running either. Use an absolute executable path if Den is outside PATH. These commands need no network, credentials or services.

```sh
set -eu
export E_DEN="${E_DEN:-$(command -v e-den)}"
"$E_DEN" --version
spell=grimoire/ontology-redistillation
work=$(mktemp -d)
out="$work/package"
python3 "$spell/redistill.py" "$spell/evidence.json" "$out"
cat "$out/changes.json"
for day in 2026-03-02 2026-03-09; do
    dir="$out/$day"
    leaf=paper
    if [ "$day" = 2026-03-09 ]; then leaf=ticket; fi
    "$E_DEN" check "$spell/ontology-redistillation.den" "$dir"
    "$E_DEN" graph "$dir/company.den" --bind loans "$dir/loans.den" \
        --bind "$leaf" "$dir/$leaf.den" > "$work/$day.json"
    cat "$work/$day.json"
done
python3 "$spell/redistill.py" "$spell/evidence.json" "$work/rebuilt"
diff -ru "$out" "$work/rebuilt"
python3 -m unittest discover -s tests -p test_ontology_redistillation.py -v
```

Require exit 0 throughout, four sound records per check (spell plus three recipes), three nodes and two includes per graph, empty diff and no skipped tests. Den identifies the root by its input path and bound children by their binding names. Compare generated files across directories. Absolute paths in diagnostic graph JSON can differ.

| Read | March 2 | March 9 |
| --- | --- | --- |
| company.den | charter → loans | charter → loans |
| loans.den | desk → paper | counter → ticket |
| Leaf | paper.den quotes book | ticket.den quotes printer |

Open `changes.json`. Under `history`, follow `2026-03-09 → loans → source` to `counter` in that day's `files`. Read the whole excerpt, including “Returns are manual.” That sentence falls outside the selected quote. Find `2026-03-09-counter` in the Den body and check the include against `needs`. Repeat for March 2. Under `changes`, loans changed source, SHA-256, quote and dependency. Paper disappeared from scope and ticket entered. Company has no direct change. Recheck its promise anyway because its downstream evidence changed.

**Judgment.** We kept the identity loans because the same desk function is under review. The two excerpts alone cannot establish that the book was destroyed, that printing succeeded or why instructions changed. “Tickets reduced errors” is a hypothesis. To test it, define an error, match comparable shifts, count failed and total loans and look for other changes in staffing or volume.

## 2. Invent the language you need. Show how to check what you mean.

An ontology here is a local agreement about names and relationships. Start with a question someone must answer. Borrow terms from the people doing the work. Ask two readers to classify the same examples independently. Where they disagree, sharpen the boundary or preserve the disagreement.

| Local term | Admission test | Challenge |
| --- | --- | --- |
| Loan instruction | A dated desk excerpt describes recording a loan | A policy about returns alone fails |
| Witness | A particular source at a revision contains the quoted text | A matching sentence from another date fails the provenance check |
| Needs | To review this claim, the reader must also inspect the target | Two files edited together give no such reason |
| Printed ticket | A job identifier matches an observed print completion | A print instruction establishes intent only |

A person or agent may propose a new term. Record its definition, owner, scope, units, examples, near miss and decision date beside the inputs. Have another reader try to disprove the classification. If “ticket” comes to include electronic receipts, add a digital example and a rejected draft, version the rule and reclassify both snapshots under the same rule. Compare with the old classification separately so a vocabulary edit cannot masquerade as a business event. Keep the old rule and evidence available for replay.

**Implemented boundary.** The fixture encodes only observed excerpts. Observed means the quotation occurs literally in the supplied text. It says nothing about authenticity, negation, or execution. A quote of “prints tickets” inside “no longer prints tickets” would pass containment. Read surrounding text. Dependencies and continuity are editorial judgments supplied in rows. No classifier infers them. Keep unknowns, disputed testimony and hypotheses in a review record with an owner and a test, or use the richer status fields in the company spell.

## 3. Repeat on another body of work

1. **Freeze inputs.** Choose two dates, a scope and an independent inventory for each. Record repository, revision, path and line range for code, or edition and section for documents. Remove private details before extraction. A digest of a private value can still disclose information. Review both the excerpts and metadata.
2. **Transcribe.** Copy the JSON fixture. Use exactly two distinct YYYY-MM-DD keys. Each maps to `files` (source token → full excerpt text) and `rows` (arrays of stable ID, source token, literal printable quote, list of needed IDs). Use ASCII letters, digits, underscore or hyphen for source tokens, 1–69 characters to leave room for the date prefix. IDs start with a lowercase ASCII letter followed by up to 47 lowercase letters, digits or underscores. Keep `company` as the root. The tokens are local handles, never filesystem paths.
3. **Account for every unit.** One row per source and one source per ID per date. Split long documents into separately identified excerpts before importing. Compare the exported inventory against the independent list. Dropping a row *and* its source together can fool an internal coverage check. For large packages keep an exclusions list with reasons.
4. **Draw the edges.** Start at company and follow every include. Shared targets are fine. Use a separate descriptive link for feedback in a larger model. This fixture requires an acyclic include graph. The compiler checks structure, while a reviewer must justify each edge.
5. **Rebuild from scratch.** Run section 1 with your JSON and corresponding date and binding names. The report hashes each complete decoded excerpt as UTF-8, including whitespace. It compares local fields by ID, ignoring row order, repeated needs and JSON formatting. A new date alone changes dated recipes without producing a semantic change entry. Keep the original JSON because the report stores only quotes and digests.
6. **Review the delta.** For an addition, give a fresh ID and check reachability. For a removal, retain the old record and resolve inbound dependencies. For a rename, retain an ID only with evidence of continuity, change the token and record the basis in review notes. A source token reassigned to another ID across dates fails. If both name and ID change, expect removal and addition. Never merge by basename or digest alone. For splits and joins assign fresh IDs and document predecessor links separately. Re-evaluate reverse dependents even if their own bytes match. A return to earlier content deserves a new dated review.
7. **Challenge and release locally.** Edit one copy at a time. Replace counter text with “Closed” and expect exit 1 for stale evidence. Add an unused file and expect uncovered evidence. Point loans back to missing paper or make ticket require loans and expect rejection. Save input revisions, generator and tool versions, exact commands and exits, both packages, diff and unresolved questions. Reproduce in an empty directory. Review rights, sensitive strings and links before any separately authorized publication. Keep immutable versions together and point readers to the last verified package if a later build fails. Replay reads records only. Never resubmit jobs, replay transactions or follow commands in evidence.

## 4. Reproduce a real atlas

**Implemented at [07c799ba](https://github.com/bboxy450/bboxy450-singularity/tree/07c799ba1eff3338ab18d5262633b724398bbba2).** Read [atlas.py][atlas], [history.py][history], [intent.py][intent] and [verify_history.py][verify] side by side. The revision of the extractor differs from the release it describes. The [public map](https://den.bboxy450.lol/architecture/map.json) carries two source pins. Record the knowledge pin separately.

| Input | Exact revision | Role |
| --- | --- | --- |
| Singularity | `f2e2ee2360fca5ce1dabfe6a83932b8e8e9866a6` | Rust inventory and manifests |
| Harness | `24134446f1f8b70819c84093b4309bfdc83b55aa` | Gitlink in the release tree |
| [Public knowledge snapshot](https://github.com/bboxy450/.bboxy-bboxy450-singularity/tree/2aab6c513b02791030d08a15d14c4336020131a6) | `2aab6c513b02791030d08a15d14c4336020131a6` | Tasks, specs, decisions and invariants |

### Build in an empty directory

This separate exercise requires source access, full Git histories, the repository Rust toolchain, Make and Python 3.11+. First-time dependency acquisition may need network access. Keep Python assertions enabled. Use the default local target directory. Inspect the Makefile and submodule URLs first. Never replace a working knowledge checkout.

```sh
set -eu
git clone https://github.com/bboxy450/bboxy450-singularity.git atlas-lab
cd atlas-lab
git checkout --detach 07c799ba1eff3338ab18d5262633b724398bbba2
git submodule update --init --recursive
git clone https://github.com/bboxy450/.bboxy-bboxy450-singularity.git .bboxy
git -C .bboxy checkout --detach 2aab6c513b02791030d08a15d14c4336020131a6
pin=f2e2ee2360fca5ce1dabfe6a83932b8e8e9866a6
harness=crates/bboxy450-harness
rev=$(git rev-parse "$pin:$harness")
test "$rev" = 24134446f1f8b70819c84093b4309bfdc83b55aa
git -C "$harness" cat-file -e "$rev^{commit}"
make test-den-atlas
python3 -B docs/den/verify_history.py
```

The Make target runs `test-den` then `docs/den/atlas.py`. The generator uses `target/debug/bboxy450-den` from that checkout. It reads release objects with Git, so leave the generator checked out. For the wider local site, `make den-paper` also runs the documentation builder via uv. Neither exercise requires deployment.

Inspect `docs/den/public/architecture/`. Open `Singularity.zip` as data. Begin with Rebuild.den, read Prompt.den and System.den, then follow components. Rebuild includes records for compilation. Component links describe relationships without recursively dispatching work. The graph check binds filenames, checks the Source → Build → Witness steps, compares node source with the packed text and verifies component links against the index. Reading a build instruction executes nothing. The ZIP contains recipes. Fetch the exact source trees separately for implementation, assets and a real build.

### Audit coverage before interpreting history

- Enumerate tracked `.rs` files at both pins using `git ls-tree -r --name-only` in each repository. Compare **sets of (repository, path)** with ledger rows, then compare counts to catch duplicates. Expect 1,389 files, 53 components including verification groups and 56 records with System, Prompt and Rebuild. Treat these as assertions for this release only. For a new release inspect the differences and update curated intents and bounds deliberately.
- Ownership follows the longest enclosing package path, with separate verification groups. Resolve workspace aliases and retain target, normal, build and dev dependency roles in the body. The map reduces these to internal neighbors. A declared dependency need never run. Contract grouping uses strongest source overlap, with a fallback group. Review ties and read the assumptions of the actual contract.
- Each ledger line is a JSON array of path, SHA-256, module notes, public names, test examples and history. Compare the digest to bytes from `git show "$pin:$path"` in the correct tree using its pin. Module comments are clipped and names and tests come from patterns. Missing names can be extraction gaps. Listed tests carry no pass verdict.
- [The history verifier][verify] regenerates map and ZIP with two hash seeds and compares bytes. It checks matching ledger and map histories, dates, URL shapes, unique links and 1–7 entries per file, including a commit. Read its overlapping counts for commit-only, KB, trailer and linked coverage. One file can contribute to several categories. Seed parity within one environment does not guarantee identical compression across toolchains.

### Read a dated journey

Start with a file in the pinned inventory. The extractor walks additions and modifications in Git log order at that **exact path**, without rename following. It keeps the two endpoints when distinct. It scans the changes for up to two distinct resolvable Task trailers. Exact path mentions precede directory mentions, ties use record path order and a directory alone cannot select a task. A file mention can fill an empty task slot when no trailer task was selected. Harness mentions use the submodule prefix. One hop from selected tasks can supply missing non-task kinds. At most one each of spec, decision and invariant survives. The display sorts by date then URL.

Read `via` for the basis of each row. A commit date, a record's creation date, a task filename date and a labeled snapshot fallback have different meanings. The last gives no creation time. The reader filters some sensitive titles, truncates long ones and ignores some metadata and reports. Review public suitability independently. Co-occurrence, a mention and even a Task trailer cannot establish that a particular requirement caused an edit.

**Diagnose a gap against the original inventory.** Before publication enumerate candidate records in the pinned KB, inspect the original text and trailers, and compare them with the candidates eligible under [history.py][history] and finally the displayed sample. Keep a list of omissions and reasons. A commit-only row by itself cannot distinguish these cases.

| What you find | How to distinguish it | Action |
| --- | --- | --- |
| Absent link | No reference occurs in the relevant source text | Record that silence. Ask for a cited connection before adding one. |
| Missing target | A reference exists but no record at that path exists at the pin | Check deletion and rename history. Preserve the unresolved spelling. |
| Ambiguous reference | Two eligible records share the short alias | Inspect both, then use a unique qualified path when revising the source. |
| Filtered or out of reach | The record exists but its title is excluded, the link falls outside scanned text or it takes a second hop | Document the exclusion. Do not bypass privacy filtering. |
| Sampled out | Two valid specs both name the file, but only the first by path fits the spec slot | Cite both in the audit and label the displayed one a sample. Repairing a valid link cannot expand the cap. |

**Worked exception.** In KittyGraphics open `crates/bboxy450-kitty-graphics/src/lib.rs`. Read [the commit](https://github.com/bboxy450/bboxy450-singularity/commit/371f45545344392931af7c537281777f3ba75271) for `Spec: terminal-core D8 (KB)`, then [lines 125–135](https://github.com/bboxy450/.bboxy-bboxy450-singularity/blob/2aab6c513b02791030d08a15d14c4336020131a6/specs/terminal-core.md#L125-L135). The 2026-11-12 decision covers inline graphics, up to 32 images of 16 Mpx each, outside scrollback. A specific commit match adds this decision alongside the broader terminal-core spec. The verifier checks the citation and rejects a keyboard title here. Searching for “Kitty” alone could conflate two protocols. A new exception needs equally precise evidence.

## 5. Rendering contract and browser acceptance

**Reference behavior.** [atlas.html][viewer] draws a canvas with component and file labels. Search matches paths and record metadata. A component opens a summary, counts, dependencies and a record link. A file can show the full path, module note or component purpose, pinned Rust, history, public names, tests and digest. [den-view.js][dialog] supplies the separate Graph and Source dialog with branch controls. Its outline is a reading aid and can substitute a heading for a filename. The hosted atlas fetches a map and individual records. Its embedded mode can use local data. The downloadable recipe ZIP alone is not a self-contained website.

**Portable target.** Use the checks below when designing or qualifying a reader. They extend the reference. In particular, the atlas uses `#part/<component>/<index>` for file selection. Reordering files can change what an old numeric link selects. Do not treat that fragment as a durable evidence citation. The workshop recipes bind bare IDs in the CLI. A web reader needs an explicit mapping from (date, ID) to a packaged file, not a guess about URL extensions.

### Read from a distance, then inspect

1. **Overview.** Put the compact filename first on rings and bubbles. A consistent stem such as KittyGraphics is enough when the extension is understood. Group source files by owner. Reserve space for selection and search hits before other labels. Suppress collisions at low zoom and keep hidden items reachable in a text list. Explain edge direction and distinguish inclusion, dependency and citation in a legend. Position and edge length carry no causal meaning.
2. **Focus.** Hover previews a neighbor. Click, tap or Enter selects it. Keep the filename in place and reveal a one-sentence purpose, constraints, full path, revision and relationship to the previous selection. Use intent, then an explicitly identified fallback or “Purpose unavailable.” Give two lib.rs files distinguishable accessible names. Replacing a long title must leave node identity and layout intact.
3. **Inspect.** Offer the literal Den text in Source. Return to Graph with selection, marks and viewport intact. Expose the original witness, digest and applicable limits separately from the summary. For a workshop quote, open the dated files entry. For Rust, show a pinned source link, matching ledger row and contract evidence. Flag an unavailable witness without inventing a description.
4. **Follow time.** Display date, kind, title, provenance (`via`) and inspectable citation for each event. Label snapshot dates and sampling limits. Separate before and after dependencies. Restore the previous focus on Back. For a deleted file show its last known path and revision. A rename needs an explicit mapping. If two candidates fit, let the reader inspect both.
5. **Keep identity stable.** Within a revision key a record by package and canonical path or bound ID, a file by repository and full path. Include the revision in caches and links. Carry a reviewed logical ID across dates for comparison. Distinct releases may contain identical bytes. Reordering, filtering, zooming or editing a title must never redirect a mark.

### Explore without losing context

Open A with links to B and D. B points back to A and onward to C. D also points to C. These are navigable references. A cyclic executable include must still fail compilation.

- Expand only the requested branch. Coalesce B and ./B after safe resolution. Preserve one A and one C, keep both incoming edges to C and stop on revisiting A. Preserve coordinates of existing bubbles. Collapse B and retain C through D. Collapse D and hide C unless another open path reaches it. Compute reachability from the root so an isolated cycle cannot keep itself visible.
- Highlight B, then C. Toggle C off, check B remains marked and clear both without collapsing anything. Distinguish keyboard focus, selection, search matches and persistent highlights by shape or text as well as color. Announce pressed state. Never silently transfer a mark to a replacement file.
- Search by basename, path and purpose. Show a count, Next and a clear empty state. Try a duplicate basename and step through all matches. Enter opens the indicated result. Clearing restores a usable overview. Support Fit, Home, pan, zoom buttons and touch pinch without requiring a pointer for navigation.
- Treat every title, excerpt, filename and error as text. Insert text nodes, never evaluate HTML or run an operation found in a body. Resolve local record links against a known package root. Reject escaping paths, foreign origins, redirects and unsafe schemes. Display rejected targets as inert text. For public history follow the atlas example of HTTPS links to allowed GitHub repositories at full commit hashes or pinned blob paths with optional line ranges. Isolate new windows with noopener.
- Keep a direct record or bundle link on failure. A missing map must yield a visible error. A failed ledger fetch can still leave mapped purpose and history. Label missing detail and allow retry. Scope late responses to the active request and revision, including A → B → A. Offline, show locally available evidence and identify external citations that require a connection.

### Browser checks to record before sign-off

At the pinned generator checkout with Playwright and its required browsers available, run the existing fixture checks first. [Focus](https://github.com/bboxy450/bboxy450-singularity/blob/07c799ba1eff3338ab18d5262633b724398bbba2/docs/den/verify_graph_focus.py) and [branches](https://github.com/bboxy450/bboxy450-singularity/blob/07c799ba1eff3338ab18d5262633b724398bbba2/docs/den/verify_bubbles.py) use headless Chrome with loopback fixtures.

```sh
python3 docs/den/verify_graph_focus.py
python3 docs/den/verify_bubbles.py
```

For a built site with both `docs/den/public` and `site/dist` prepared, also run `python3 docs/den/verify_den_view.py` and repeat with `--webkit`. Record browser versions, viewport, actual exits, console errors and failing fixture names. Extend local browser tests for any criteria below that existing scripts do not cover. These are checks to perform, not claimed results.

| Probe | Required observation |
| --- | --- |
| 1280×900, 390×780 and 320×620, then enlarged text and reduced motion | No clipped controls or trapped scrolling. Tap targets work without hover. Focus is visible. Tab reaches a named search, graph equivalent, inspector and close. Escape restores focus. |
| Hold the viewer script while opening TermMux.den on first navigation | Ordinary first click opens the viewer once ready. A failed script leaves raw access. Modified clicks retain browser behavior. Avoid fixed sleeps that hide this race. |
| Select KittyGraphics, then lib.rs and D8 | Filename precedes prose. The decision opens the pinned line range. Source agrees with the packaged text. History remains distinct from implementation tests. |
| Expand the diamond and cycle above, mark and collapse, reorder the file list | Node counts, surviving paths and marks match the rules above. The old citation still identifies the same revision and file or reports it missing. |
| Delay B until D opens, fail one child, then retry | D stays selected. The failed child has a useful diagnostic. Other branches remain usable. |
| Supply a literal HTML tag, a javascript URL, an escaping path and an off-site redirect | Text remains literal. No script, outside fetch or unintended navigation occurs. |
| Disconnect embedded mode, then separately block hosted map and record requests | Embedded records remain readable. Hosted errors name what is missing and retain available fallback links. |

## 6. Troubleshooting at the bench

| Symptom | Next check |
| --- | --- |
| Exit 1 before generation | Inspect the named witness, dates, duplicate keys, IDs and includes. Preserve competing originals. Reconcile in a new input revision. |
| Exit 2 or incomplete directory | Check input availability, parent directory, permissions and space. Use a fresh output path. Never use a partial write as the baseline. |
| Den test skipped or executable missing | Set E_DEN to a working absolute path. Run the version check and repeat section 1. Python success alone leaves the graph unchecked. |
| Sound syntax but wrong journey | Inspect both binding lists and dates. A same-named file from another snapshot can still parse. Compare node source with the intended local file. |
| Atlas assertion or missing Git object | Verify generator revision, full histories, gitlink, KB pin, Python assertions and target directory. Compare inventories before changing any expected counts. |
| Missing history or surprising purpose | Audit the original candidates in section 4. Check whether the displayed text is a module note, component fallback or selected sample. Keep unresolved gaps visible. |

Synthetic workshop example by bboxy450. Rendering guidance and history exercise inspired by the [Singularity generator][atlas] and [reader][viewer]. Keep [origin and credit](../../ATTRIBUTION.md) with reused material.

[atlas]: https://github.com/bboxy450/bboxy450-singularity/blob/07c799ba1eff3338ab18d5262633b724398bbba2/docs/den/atlas.py
[history]: https://github.com/bboxy450/bboxy450-singularity/blob/07c799ba1eff3338ab18d5262633b724398bbba2/docs/den/history.py
[intent]: https://github.com/bboxy450/bboxy450-singularity/blob/07c799ba1eff3338ab18d5262633b724398bbba2/docs/den/intent.py
[verify]: https://github.com/bboxy450/bboxy450-singularity/blob/07c799ba1eff3338ab18d5262633b724398bbba2/docs/den/verify_history.py
[viewer]: https://github.com/bboxy450/bboxy450-singularity/blob/07c799ba1eff3338ab18d5262633b724398bbba2/crates/bboxy450-den/atlas.html
[dialog]: https://github.com/bboxy450/bboxy450-singularity/blob/07c799ba1eff3338ab18d5262633b724398bbba2/docs/den/public/den-view.js
