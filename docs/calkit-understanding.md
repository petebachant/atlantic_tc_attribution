# Making an agent-built analysis understandable with Calkit

Pete Bachant, with Claude (Anthropic), December 2026

> A design note on what Calkit could build to make agent-created science easier to understand, verify, and validate, using this reproduction as the case study. The failures it describes are the original repo's, before the conversion. See [REPRODUCTION.md](../REPRODUCTION.md) for the project's current state.

## Summary

Converting `atlantic_tc_attribution` to Calkit made it traceable from the NOAA downloads to the preprint PDF in 11 stages. That does not make it understandable yet. The questions a reviewer actually asks are still answered by reading prose the agent wrote:

- Where does a number in the abstract come from?
- Why was a given data choice made?
- Which of the repo's seven narrative documents is current?

An agent-built repo has a specific shape. It has plenty of code, tests and notes, but the reasoning is spread across session logs, and the claims are typed by hand. Calkit already holds the pieces that fix this: the DAG, questions with evidence, `\ckvalue`, and `calkit describe file`. What's missing is joining them up so a person can start from a claim and walk down to the data.

The five ideas worth building, in priority order:

1. **Number-level provenance:** every number in the paper and in the answers is read from a pipeline output. The paper and the questions cite the same values, so neither has to copy the other.
2. **Provenance all the way to the source:** from any figure, number or answer, the trace walks every stage back to an import or to something a human or agent created. An import is a URL or DOI, with when it was fetched.
3. **Questions as the front door, with decisions inside them:** each answer says how it was found, why that approach beat the alternatives, and the evidence, which includes the alternatives run in the pipeline as robustness checks. Answers nobody has validated still show, with lower confidence.
4. **Lifecycle labels:** each file is marked as current, superseded, exploratory or frozen, and views hide the dead branches by default.
5. **Agent sessions, optionally linked to the DAG:** a stage or commit can point to the conversation that produced it, when the project keeps one.

## The case study

The repo supports a preprint by A. H. Sobel. The preprint attributes the 1980–2025 rise in North Atlantic accumulated cyclone energy (ACE) to two predictors: MDR SST relative to the tropical mean (RSST), and Niño-3.4 SST relative to the tropical mean (RN34). Claude wrote nearly all the code, the notes and the paper text, across several sessions from October to December 2026. The human steered with questions and decisions.

How it got here:

1. A first pass in an offline sandbox: hand-rolled regression code (`code/`), tables pulled through a browser (`data/legacy/`), a write-up and a slide deck.
2. A rebuild as the `tcattr` uv package (2,428 lines of Python) that downloads its own data, plus regression tests that pin the first-pass numbers.
3. Extensions driven by the collaborator's questions: out-of-sample tests, an 8-way Atlantic-index grid, two more SST datasets, and a paused CMIP6 aerosol branch.
4. A GRL-format paper, revised after a ChatGPT peer review, then archived on Zenodo for arXiv.

What the conversion to Calkit involved:

| Piece | What was added |
| --- | --- |
| Environments | `main` (uv, `pyproject.toml`) and `tex` (TeX Live 2025, no Docker) |
| Pipeline | 11 stages, 17 with iterations: `fetch-data` → `report`, `report-legacy`, `oos`, `indices` (each over 3 SST datasets), `robustness`, `figure` → `datasets` → `paper`, `deck`, `forced` |
| Datasets | `data/legacy` and the CanESM5 table declared as inputs no stage produces, with notes on where they came from |
| Code change | `report` and `oos` now also write JSON, so results can be cited by key; until now they wrote only Markdown |
| New edge | The paper's Figure 1 was a manual copy of `outputs/fig_attribution_rebuilt.png`; now the paper includes that file with `\ckfigure`, which records the edge |

The first full `calkit run`, from the downloads through to the PDF, reproduced the paper. The PDF text is identical across all 9 pages, and every headline number is unchanged. Three things surfaced along the way:

- **A fresh download.** No run of `fetch-data` had been recorded, so the first run downloaded everything again. Two sources had changed upstream: RONI had gained a 2026 value, and ERSST moved by up to 0.0002 K. The only visible effect was one coefficient changing in its third decimal. From now on Calkit records when `fetch-data` ran, and a forced rerun updates everything downstream.
- **A stale output.** `key_results_legacy.md` had never been regenerated after the peer-review revision added the decomposition, so it was missing that whole section.
- **Ambiguous evidence.** One bootstrap range in the paper matches the out-of-sample output but not the key-results output for the same quantity (see below).

## Where understanding breaks down

The agent was careful. It wrote tests, kept notes and checked its references. The repo is hard to understand anyway, because every claim is held in several places and none of them points to the others. These are the failures observed in this repo, roughly in order of cost to a reviewer.

| Problem | Example in this repo | Cost to the reader |
| --- | --- | --- |
| Numbers typed by hand | The paper gives the ACE trend as 0.140 per decade (5–95%: 0.041–0.257). `key_results_rebuilt.md` gives a different bootstrap range for the same trend, \[0.043, 0.259\]. The paper's range is in `out_of_sample_rebuilt.md`. | Only a text search shows which output a number came from. `grl_draft.md`, `grl_paper.tex` and the tests each keep their own copy. |
| Results that exist only in prose | The detrending check (7 methods) and the stop-at-2020 check are marked "one-off; not in the pipeline" in `docs/notes.md` | These answer the collaborator's direct questions, but nothing can rerun them or tell when they've gone stale. |
| Too many narrators | README, `CLAUDE.md`, `docs/notes.md`, a 646-line transcript, the first-pass write-up, `grl_draft.md` and `grl_paper.tex` | Each overlaps the others. The "Key results" in `CLAUDE.md` are on the legacy data (97% / 14%), but the paper uses the rebuilt data (98% / 13%). |
| Generations side by side | `code/`, the first-pass deck and figure at the repo root, `data/legacy/`, the current `src/tcattr/`, and a paused CMIP6 branch in the same package | A newcomer can't tell live from dead without reading `CLAUDE.md`. |
| Decisions buried | Subtropical storms are counted. East Pacific fixes are dropped behind a hand-drawn divide (Bonnie 2022). ERSST is fetched in 5-year chunks after one request silently returned all zeros. | The reasons sit in notes and code comments, not on the stages they affect. |
| Monolithic outputs | `key_results_rebuilt.md` holds about 100 numbers as formatted text | Nothing can cite a single value from it. |
| Gaps that only showed up during conversion | `CanESM5.csv` was built in an interactive session and no stage makes it. The RONI URL points at a live file that changes monthly. | The repo looks reproducible until you try to declare every edge. |

## Tracing a figure or number back to the data

After the conversion, Figure 1 traces back through three declared stages to the data download. As first converted, a number in the results section stopped at the first hop, because someone typed it. Now each result is a `\ckvalue`, so it traces the same way.

`calkit describe file --all`, in progress on a branch, walks the whole chain. For the paper PDF it lists each stage upstream, with its command, environment, last run and inputs (abridged):

```text
Stage paper (latex)
  Inputs: outputs/fig_attribution_rebuilt.png: from stage figure
Stage figure (shell-command)
  Command: tcattr figure --source rebuilt
  Inputs: data/processed/*.csv: from stage fetch-data; src/tcattr/...
Stage fetch-data (shell-command)
  Command: tcattr fetch
  Inputs: src/tcattr/fetch.py, hurdat.py, ersst.py, ...
```

Three gaps remain for a repo an agent wrote:

- **The chain ends at a stage, not a source.** `fetch-data` downloads from five URLs but declares none of them, so the trace stops at `tcattr fetch`. Every chain should end at an import (a URL or DOI, with when it was fetched and its checksum) or at something a named human or agent created. Here, the HURDAT2, RONI and HadISST files can be declared as imported datasets that a processing stage reads. ERSST and COBE are OPeNDAP subsets, so their download stage should record the URL and the subset.
- **Above the file.** `\ckvalue` makes the edge from a sentence to a value, but only if someone writes it. A detector could match typed numbers against every JSON value in `outputs/` and flag the ambiguous ones. 0.140 appears in three outputs, but its range appears in only one.
- **Forward, not just back.** The same graph can answer "what does this change affect?" The fresh download moved ERSST by up to 0.0002 K. That changed one coefficient in its third decimal and no number in the paper. An impact view would say so without anyone diffing outputs by hand.

## Q&A: questions, answers and evidence

Three of the paper's headline claims are now Calkit questions, and so are two choices behind them: whether to detrend the predictors, and which Atlantic index to use. The answers read every number from the pipeline's JSON, and `calkit check questions` reports all 5 backed by current evidence. Here is one answer as `calkit show question` renders it:

```markdown
**Stages:** fetch-data, report, indices, figure, paper

**Answer:** About 31% with ERSSTv5 (5-95%: 7% to 63%), positive in 98%
of bootstrap resamples; 24% with HadISST1.1 and 31% with COBE-SST2.
```

That is a better place to start reviewing than `CLAUDE.md`. Every number in it has a key, a file and a stage behind it, and the stage list is worked out from the DAG.

What the exercise showed:

- **Answers can only cite numbers the pipeline wrote down.** The Atlantic net share (80%) and the out-of-sample ratios (85% / 77%) were computed only inside the Markdown formatting code. Two small code changes added them as JSON keys. An agent building a project should emit derived values as results by default.
- **Some claims summarise many files.** The paper says "24–31% across three SST datasets" and "30–31% for all 8 indices". The answer can list three values, but it can't say "the range across these" without a summary stage.
- **The most useful questions often start without evidence.** "Are the predictors detrended?" got a careful answer: a 7-method comparison table in `docs/notes.md`. With no stage behind it, the question could hold only notes, not an answer. Once the `robustness` stage produced that table, the answer could cite it.
- **Staleness has to be trustworthy.** Right after a successful run, all 3 answers were reported stale. Python's `__pycache__` files sit inside the `uv` environment's dependency folder. Adding them to `.dvcignore` fixed it, but a reviewer seeing "0/3 current" would have stopped trusting the check.

Ideas for the Q&A interface:

1. **Answer from questions first, prose second, and label which is which.** A question asked in the hub is matched against the project's questions. A match gets a backed answer with its evidence chain. Without a match, the answer comes from the paper or notes, marked "not backed by the pipeline", with an offer to draft a question for it.
2. **Mine questions from agent sessions.** The transcripts hold the human's questions verbatim. Calkit could propose each as a question, pre-filled with the files the agent touched while answering.
3. **Treat validation as confidence, not a gate.** An answer with evidence appears in the summary whether or not anyone has validated it. One nobody has validated, which here is all of them, is shown as lower confidence, like a paper before peer review.
4. **Keep decisions inside the question.** `approach` says what was done. The question should also say why that approach was chosen over the alternatives, and the alternatives should run in the pipeline and be cited as evidence. The detrending question is the model case: the linear time term was chosen, and six other detrending methods give the same conclusions. That comparison table is now the `robustness` stage’s output, not a section of the notes.
5. **Let the paper and the questions cite the same values.** Neither has to derive from the other. The paper reads its numbers with `\ckvalue`, and the answers read the same keys as value evidence, so every number in both has a referenced origin. Wording can be shared the same way, through a questions-to-latex stage the paper quotes from.

## Other views on the same material

All of these views can be generated from what a Calkit project already records, or nearly so. Each one answers a question that, in this repo, is currently answered by reading `CLAUDE.md`.

| View | What it shows | Built from | Question it answers |
| --- | --- | --- | --- |
| Robustness matrix | One headline number, e.g. the Pacific total share, across every variant the repo computes: 3 SST datasets, 8 Atlantic indices, 3 estimators, block lengths 3–10 | `iterate_over` dimensions plus JSON results; today `CLAUDE.md` holds a hand-assembled copy | Does the conclusion survive the choices? |
| Decisions per question | For one question: the approach chosen, why, and each alternative with its result. Example: the linear time term against six other detrending methods, all giving the same conclusions | The question's `approach`, plus a field for why it beat the alternatives; the alternatives run as stages (often `iterate_over`) and cited as evidence | Why is it done this way? |
| Lifecycle map | The repo tree, coloured current / superseded / exploratory / frozen; `code/` and the first-pass deck greyed out, the CMIP6 branch marked paused | A `status` field on stages, datasets and paths, plus a `superseded_by` link | What can I ignore? |
| Results diff | How each headline number changed between two commits, e.g. before and after the peer-review revision (`72eaae1` → `41ed869`) | `dvc.lock` and JSON results at both commits | What did the revision change? |
| Session timeline | Commits, agent sessions and the human questions that started each piece of work, on one time axis | Commits plus session transcripts, linked by `with_ai` and time, where the project keeps transcripts | Who decided what, and when? |
| Definitions | RSST, RN34, MDR and the other regions, each shown with the code constant that defines it and a map of the boxes | `config.REGIONS`, with symbols in the paper linked to those constants | What exactly is "MDR − S. Atl. 0–60S"? |

The robustness matrix matters most for this project. Its central claim is "30–31% for all 8 indices". That is a statement about a whole grid of runs, and today the only way to check it is to open three Markdown tables.

## Compression: making the compendium predictable

A reader understands a repo to the extent they can predict it. In Shannon's terms, every file, number or claim the project's own structure can't account for costs the reader bits, because they have to open it to learn what it is. Agents make this worse: they write a lot, quickly, so volume grows faster than information. Calkit already knows enough about a project to measure that cost and shrink it.

Six principles follow:

1. **Derived things carry no information.** Given the sources, code and environments, every pipeline output is determined. The incompressible core is the sources, the code, the environments and the decisions, and views should show that core first.
2. **Convention is the codebook.** A shared schema and layout lets a person or an agent know where to look without reading. Bits go only to deviations from it.
3. **Surprise should be flagged, not found.** A file the project can't account for should be listed for the reader, not discovered by them.
4. **Redundancy only helps when it's checked.** A typed copy of a result drifts: `CLAUDE.md` gives key results on the legacy data, and `paper/grl_draft.md` retypes every number. A copy earns its place only when something compares it with its source, the way a parity bit does; tests that pin key numbers and `calkit check questions` are such checks. Otherwise, reference the source.
5. **The most-asked information gets the shortest path,** as in a prefix code: questions and answers on one screen, then rationales and robustness, then the DAG, then the code.
6. **Changes should be predictable too.** When an output changes, the DAG should say which input or code change caused it, and a change it can't explain should be flagged, like the upstream RONI revision that surfaced on the first run.

This repo, measured: of 96 files in Git, 44 are pipeline inputs (code and config), 16 are pipeline outputs, 4 are declared datasets and 10 are project machinery (`calkit.yaml`, locks and the like). The other 22 are unexplained: nothing in the project says what they are.

| Unexplained files | Count | What would explain them |
| --- | --- | --- |
| Orientation: `README.md`, `LICENSE`, `CITATION.cff`, `CLAUDE.md`, `REPRODUCTION.md`, the design note, `.gitattributes` | 7 | Declared as documentation, with a role each |
| First pass, superseded: five scripts in `code/`, `build_deck.js`, the AGU deck, the write-up and its figure | 9 | A lifecycle label and `superseded_by` pointing at the pipeline |
| Narrative: `docs/notes.md`, a session transcript | 2 | Optional history (see Positions), labeled as such |
| Tests: `tests/test_key_results.py`, `tests/test_forced.py` | 2 | A test stage, which would make them checks on the outputs |
| Orphans: `outputs/cmip6_damip_availability.md` (an output no stage makes), `paper/grl_draft.md` (a typed mirror of the paper) | 2 | A stage, or deletion |

Numbers compress the same way. Before the conversion, the paper typed 333 numbers, and a search matched only 50 of them to an output. Now every result is a `\ckvalue`, and three approximate values ("\~30%" and "about 30%") are the only typed numbers left.

That suggests a coverage-style report, like test coverage: the share of tracked files with a declared role, and the share of numbers in documents with a referenced origin. It would list the unexplained remainder, so the target is 100% and the gap is a to-do list.

## What to build

The first three items turn existing Calkit pieces into a reviewer's path from claim to data. The rest make that path easier to walk.

**Built so far**:

- [#2407](https://github.com/calkit/calkit/pull/2407) (merged) fixes the two bugs the conversion hit: stages looking stale from bytecode written into the package source (row 6), and a status check naming itself as the running DVC process.
- [#2408](https://github.com/calkit/calkit/pull/2408) (open) adds a `rationale` field to questions (row 5), and agent guidance for rows 3, 4 and 8. [#2485](https://github.com/calkit/calkit/pull/2485) (open), split out of it, adds `%` and `+` formats to `\ckvalue`, since most of this paper's numbers are shares or signed trends.
- Existing, both open: [#2351](https://github.com/calkit/calkit/pull/2351) checks that every value in a document has a defined origin, and walks through fixing those that don’t (row 1), and [#2228](https://github.com/calkit/calkit/pull/2228) traces a file or value back to its sources in `calkit describe file` (row 2).

The hurricane paper now uses them. Its results are `\ckvalue` citations of pipeline outputs, and the detrending and Atlantic-index decisions are questions with rationales citing a new robustness stage.

**A reproduction can't correct the author's text.** Tracing each number to its output found three sentences whose wording doesn't match the source:

- The abstract says 1950–1979 sensitivities predict 85–104% of the trend "for MDR-based indices"; two of the four give 77% and 53%.
- §3.1 says three detrending methods give β\_A of 1.02–1.36 K⁻¹; they give 1.17–1.36, and 1.02 is from no detrending.
- §3.3 calls −1% a share "of the forward prediction"; it is a share of the observed trend.

In the author's own project, the fix is an edit to the paper. Published as a reproduction, a GitHub fork under another account, the paper must say what the author wrote, so the corrections were reverted and kept as notes in `REPRODUCTION.md`. Calkit has no place for these yet. Each is a finding about one claim, made by someone other than the author, that should stay checkable as outputs change. That sits between verification (does the sentence follow from its value?) and validation (is the claim right?). It could be a review note anchored to a `\ckvalue` or a sentence, or a question whose answer is marked disputed, which `calkit check questions` re-checks. The hub also can't mark a project as a fork of a non-Calkit repo: `derived_from` needs a Calkit project to point at.

| # | Feature | Builds on | What this repo showed |
| --- | --- | --- | --- |
| 1 | **Typed-number detector for documents.** Find numbers in `.tex` and `.md` that match a pipeline output, suggest a `\ckvalue` for each, and report the ones that match nothing | `check-reproducibility` skill, `\ckvalue` | Before the conversion, the paper typed every number; its Markdown mirror still does. One range matches the out-of-sample output and not the key-results output for the same quantity. |
| 2 | **Trace to the source.** From any figure, number or answer, walk every stage back to imports and to what a human or agent created | `calkit describe file` (on a branch), stage run records, `imported_from` | The trace reaches `tcattr fetch` and stops, because the download stage declares none of its five URLs. |
| 3 | **Agent writes questions as it works.** When a human asks something in a session, the agent records a question. It promotes one-off checks to stages so the answer has evidence. | `questions`, `calkit check questions` | The collaborator's questions and suggestions steered the work: AMO-style indices, whether the predictors are detrended, whether HadISST is more La Niña-like. At first, only the paper's 3 headline questions could be backed by pipeline evidence; the detrending answer needed a new stage. |
| 4 | **Results-first outputs.** Nudge stages to emit JSON with every derived number, including ratios and per-decade units, not just formatted Markdown | `value` and `result` evidence | Answers can't do arithmetic. The Atlantic net share and the out-of-sample ratios had to be added to the code before they could be cited. |
| 5 | **Decisions inside questions.** A field for why the approach beat the alternatives, with the alternatives run as stages and cited as evidence | `approach`, value evidence, `iterate_over` | The detrending comparison was explained only in notes, until a `rationale` and a stage replaced them. Five data decisions still are, in notes and `CLAUDE.md`. |
| 6 | **Finer invalidation for uv projects.** Hash the imported modules a stage uses, not the whole package | Env locks | Every `main` stage depends on the whole `src/tcattr` folder, so one edit reruns all 16 of them, and the per-module inputs had to be read off the imports by hand. Bytecode written during a run also made every stage look stale; [#2407](https://github.com/calkit/calkit/pull/2407) fixes that. |
| 7 | **Lifecycle labels.** `status` and `superseded_by` on stages, datasets and paths, so views can hide dead branches | Datasets and `misc` provenance | Three generations of code and a paused CMIP6 branch sit side by side, explained only in `CLAUDE.md` |
| 8 | **An orientation file, not a status copy.** `CLAUDE.md` says how to understand the project and where its status lives: `calkit status`, the questions, `calkit describe file`. It doesn't restate results. | `calkit status`, `calkit list questions` | `CLAUDE.md` is 14.7 KB written by hand, and its key results are for a different dataset than the paper's |
| 9 | **Coverage report.** The share of tracked files with a declared role (input, output, dataset, documentation, superseded, test) and of document numbers with a referenced origin, listing the rest | Pipeline, datasets, row 1's detector, row 7's labels | 22 of 96 tracked files have no declared role, including an output no stage makes and a typed mirror of the paper |

## Positions and open questions

Positions taken:

- **Data needn't be refetched routinely.** Calkit records when the fetch stage ran. Anyone can force a rerun, and everything downstream updates.
- **Every chain ends at a source.** That's either an import or something a named human or agent created, reached through as many stages as it takes, and the trace should be easy to inspect.
- **Provenance stops at the stage.** The trace reaches a stage's command, environment and inputs, and the reader follows the code from there; here one command writes about 100 numbers. Later, the DAG could be split into sub-script or notebook chunks, e.g., a node per notebook cell, so a value traces to the chunk that set it without instrumenting the code.
- **Agent sessions are optional.** A project may keep its transcripts, but doesn't have to. A session is like the thoughts in someone's head, or code run and never saved because it produced nothing of value. What did produce value is already recorded as questions, rationales, stages and outputs. Where transcripts are kept, stages and commits can link to them.
- **Decisions belong in the pipeline and the questions, not a separate registry.** ASTRA puts decisions at the centre. Here, every option tried runs in the pipeline, and each question says why its approach was chosen over the alternatives, citing their results, including robustness checks across statistical tests, as evidence.
- **The paper and the questions share wording as well as numbers.** A `questions-to-latex` stage renders each question's text, hypothesis, approach, answer and notes into a command the paper quotes, e.g., `\questions[pacific-share.answer]`. Neither has to copy the other. Value injection with provenance already works in LaTeX. Injecting questions and answers the same way into LaTeX, Quarto, Markdown and MyST (and later Google Docs and Office) was built on a branch and may come back, but isn't needed yet.
- **Validation sets confidence, not visibility.** An unvalidated answer still appears in the summary, but should be read like an unreviewed paper.
- **`CLAUDE.md` orients rather than reports.** It says how to understand the project and where its status lives. It isn't generated, and doesn't restate results.

Still open:

- **Where do dead ends live?** There are two homes. One is history: an approach was tried in the pipeline, failed, and was dropped or frozen, which Git and the stage run records show. The other is the current state, kept as evidence that the chosen approach is robust. One possible rule: an alternative that bears on an answer stays in the pipeline as evidence, and one that was simply wrong (a bug, a bad mask) lives in history.
- **How should a download stage declare its sources?** Plain files can be imported datasets. An OPeNDAP subset like ERSST's has no single file to import, so the stage itself needs a way to name its URL and subset.
