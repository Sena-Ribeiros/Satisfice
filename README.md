# satisfice

A small CLI tool that triages decisions before you make them, instead of
researching everything to the same depth.

Most decisions don't deserve deep research. `satisfice` asks two questions
first (reversible? costly to get wrong?) and routes you accordingly:

- **Fast path** (reversible, low/medium stakes): capped at 3 options, forces
  you to state a "good enough" bar up front, then stops at the first option
  that clears it. No scanning every option for the theoretical best one.
- **Deliberate path** (irreversible or high stakes): a real weighted-criteria
  comparison across your options, still bounded in scope.

Every run is logged locally so you can review later how a decision actually
turned out, and start noticing whether your gut sense of "this is low
stakes" tends to be right.

## Why the name

"Satisficing" is a term from decision theory (Herbert Simon, 1956): instead
of searching for the objectively *best* possible option (maximizing), you
pick the first option that meets a "good enough" threshold and stop looking.
Maximizing tends to produce marginally better outcomes but costs far more
time, effort, and second-guessing to get there, which is exactly the pattern
this tool exists to interrupt. The fast path here is a satisficing rule made
literal: set the bar, walk the options in order, take the first one that
clears it.

## Install

```bash
pip install git+https://github.com/YOUR_USERNAME/satisfice.git
```

Or, for local development:

```bash
git clone https://github.com/YOUR_USERNAME/satisfice.git
cd satisfice
pip install -e .
```

## Usage

```bash
satisfice            # walk through a new decision
satisfice --list     # list past decisions
satisfice --review   # add outcome notes to past decisions
satisfice --where    # print where the log file lives on this machine
```

## Where data is stored

`satisfice` stores a single `decision_log.json` file in your OS's standard
per-user app data folder (via [platformdirs](https://pypi.org/project/platformdirs/)):

- Linux: `~/.local/share/satisfice/decision_log.json`
- macOS: `~/Library/Application Support/satisfice/decision_log.json`
- Windows: `%LOCALAPPDATA%\satisfice\decision_log.json`

Run `satisfice --where` to see the exact path on your machine.

## License

MIT
