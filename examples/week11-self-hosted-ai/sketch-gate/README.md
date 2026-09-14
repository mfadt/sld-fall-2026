# sketch-gate — does this p5.js sketch actually run?

`sketch_gate.py` loads one p5.js sketch in a headless browser on your node, watches it for
about two seconds, pokes it with a click, and writes down what it found: console errors, a
drawing loop that stopped, sound that never started. It is deterministic — the same sketch
gated twice gives the same answer and the same picture — which is what lets you hand it to
`delegate.py` as a test. Below assumes a ready-to-run copy at `~/sketchgen/gate/` on your
node; from a clone of this repo, use the path to this directory instead.

## Run it in three commands

### 1 — Turn on the Python environment that has the browser in it

```bash
. ~/sketchgen/.venv/bin/activate
```

**You know this worked when…** your prompt starts with `(.venv)`.

### 2 — Run the gate on a sketch directory (it needs an `index.html` and a `sketch.js`)

```bash
python3 ~/sketchgen/gate/sketch_gate.py ~/my-sketch --out ~/my-sketch-gate
```

**You know this worked when…** it prints nothing at all, gives you your prompt back after a
second or two, and `~/my-sketch-gate` now holds four files: `report.json`, `gate.png`,
`strip.png`, `console.log`. Silence means it ran; when it cannot run it is loud, one line
beginning `sketch_gate: refused`.

### 3 — Read the report

```bash
cat ~/my-sketch-gate/report.json
```

**You know this worked when…** you can see a `"checks"` block naming five checks, and an
`"exit"` line at the very bottom. `"exit": 0` means everything that can fail, passed;
`"exit": 1` means something came back `false`, and that check is your bug. `"notes"` says
how the gate got there. Look at the pictures too: `gate.png` is the canvas at the end of the
watch window, `strip.png` three moments across it — a frozen sketch gives three identical panels.

## The five fixed checks — every run does these; `null` means "did not apply here"

| Check | What it means |
|---|---|
| `console_clean` | Nothing threw and nothing printed an error, at any point in the run — not just at load. |
| `is_looping` | The sketch's own answer to `isLooping()` at the end of the run. `false` means it called `noLoop()`. Never fails a run on its own. |
| `frame_advancing` | The drawing loop was still going in the *second half* of the watch window. `null` when the sketch declared itself still. |
| `sound_lib_ok` | Only if your source mentions `p5.AudioIn`, `p5.FFT`, `p5.Oscillator` or `loadSound`: the p5.sound library really loaded. |
| `audio_context_running` | Same condition: after a click, the browser's audio is actually running and not suspended. The bug you cannot find by reading the code. |

## Assertions you can ask for — optional, one `--assert` per word

| Word | What the gate does |
|---|---|
| `motion(idle)` | The canvas must change on its own across the watch window. |
| `no_motion` | The opposite, for work that is meant to be still. |
| `responds(click)` | The canvas must change after a click at its centre. |
| `responds(drag)` | The canvas must change after a drag across it. |
| `responds(audio)` | The canvas must look different under a 440 Hz test tone than under silence. Launches the browser twice, so it is the slow one. |
| `uses(webgl)` | The sketch must be drawing in WEBGL rather than 2D. |
| `size(w,h)` | p5's `width` and `height` must be exactly your numbers, e.g. `size(800,600)`. |

```bash
python3 ~/sketchgen/gate/sketch_gate.py ~/my-sketch --out ~/my-sketch-gate \
  --assert "motion(idle)" --assert "responds(click)"
```

Quote them: the parentheses mean something to the shell. Ask for a word not in this table
and the gate refuses rather than guessing.

## Using it as the `--test` for `delegate.py`

The gate's exit code is the verdict `delegate.py` reads: `0` passed, `1` failed, `3` it
could not run at all (no such directory, no browser, a word it does not know).

```bash
python3 ~/sld-fall-2026/examples/week13-delegation/delegate.py --model qwen3.5:4b \
  --test "python3 ~/sketchgen/gate/sketch_gate.py ~/my-sketch --out ~/my-sketch-gate --assert 'motion(idle)'" \
  "make the particles drift instead of sitting still"
```

**Give the gate by its full path**, not a bare `sketch_gate.py` or an alias. `delegate.py`
keeps a copy of every file it can find named in your `--test` command and compares it
afterwards, which is how it tells you the model rewrote its own test. A test script it
cannot find on disk is a test script it cannot protect.

## Two traps

**A sketch opened as a file is not the same sketch.** Double-click `index.html` and it
opens as `file://`, where browsers refuse audio outright — p5.sound throws and you spend an
afternoon on the wrong bug. The gate hands your directory to the page from
`http://sketch.localhost/` instead, which browsers do trust, and opens no port. The one
thing it fetches is p5.js, from the CDN your `index.html` names, so the node must be online.

**`noLoop()` is a declaration, not a failure.** A sketch that calls it gets `is_looping:
false`, has `frame_advancing` skipped, and can still pass — the gate takes the sketch at its
word. If you wanted motion and got `false`, you left a `noLoop()` somewhere.

## The fixtures

Six tiny sketches in `fixtures/`, each a known answer:

- `good-motion` — runs, moves, answers a click. The clean pass.
- `good-static-noloop` — correct and deliberately still: calls `noLoop()` and still passes.
- `bad-missing-p5sound` — asks for p5.sound without loading it, so `setup()` throws.
- `bad-audio-no-gesture` — looks perfect; only `audio_context_running` says otherwise.
- `bad-console-error` — throws at frame 11, which is why the console is read for the whole run.
- `bad-frozen` — repaints the same thing forever; only `motion(idle)` catches it.

`./accept.sh` runs all six and prints `PASS` or `MISMATCH` on one line each. Run it
whenever you change the gate.

## What it does not check

What the sketch depicts. The gate can tell you the loop is alive, the console is clean and
the canvas moved when clicked; it cannot tell you the thing on screen is a flock of birds
rather than three grey rectangles, or that it is any good. That judgement is yours.
