# README_PLAIN.md: the "fish tank" re-run in plain language

*Speculative computer modeling only. This is not medical information and makes no claims about real patients.*

## Your question: were the earlier cancer runs a conveyor belt or a fish tank?
**A conveyor belt.** In v3 and v4, each month every tumour cell was walked through the same steps in the same order: leave the tumour, float in the blood, land in an organ, sleep, wake, then grow or fail. Each cell was handled on its own. Cells only "felt" each other through a summary from the month before. There was no 3D space, the settings stayed fixed for each run, and the experiments changed one or two knobs at a time. The file EXECUTION_MODEL_VERDICT.md points to the exact lines of code.

## What I built this time
A **fish tank**: a simple 3D body with 7 organs, a bloodstream connecting them, and the sponge as a porous reservoir. Everything goes in at once:
- all the cells, all organ states, the immune system, the niche, tissue stiffness, the sponge and its materials and physics, and the Levy weights;
- in one version, all five cancer types in the same body.

Every month the model takes a single snapshot of the whole tank and decides what every cell does from that same snapshot. Then everything changes together. Things also interact:
- a busy organ sends signals through the blood that make other organs more inviting;
- crowded spots are harder to grow in;
- the immune system gets tired where there are many cells;
- the sponge's compartments fill up together.

Every setting was also randomly jiggled for each "patient". **Surprise events pop up at random times**: inflammation, an organ becoming more welcoming, an immune dip, a fresh wave of cells from the tumour, and a sudden setting change.

187,200 simulated patients went through 10 years each, in about 23 minutes of computing. Every bookkeeping check passed (22.5 million of them), and splitting the tank into parts and putting it back together always gave exactly the same answer.

## What came out
1. **The fish tank mostly agrees with the conveyor belt.** If the surprise events don't add new cells, the chance of a visible tumour comes out a little *lower* than in v4 (14.9% vs 17.2%, sponge off). The timing of the first tumour is the same.
2. **Random jiggling of all the settings barely matters**, and neither does the order in which cells move. What decides a patient's outcome is mostly **how many cells reach the bloodstream**. After that, it's how easily sleeping cells wake up.
3. **One surprise event type matters a lot: a fresh wave of cells.** Many simulated patients never shed a single cell. A surprise wave gives them some, and then far fewer end up "cleared" (59% instead of 79%). The other surprises, at the sizes I assumed, made no measurable difference.
4. **The sponge works the same way as before, only more strongly.** It still means fewer visible tumours, more cells held in reserve, and less full clearance. In the full tank it cuts visible tumours by 11 points (v4: 4 points). With the sponge on, about 62% of patients still carry hidden cells at 10 years.
5. **Things that only show up when everything is together:**
   - **Different cancers in one body help each other a little.** Each one's chance of a visible tumour goes up by about 3 points.
   - **Locked spots:** sleeping-cell pools that freeze in place for the last 5 years, and niches that stay full. These happen in about 6% of single-cancer tanks and 11–14% of mixed tanks. The sponge almost never locks up completely (under 1%).
   - **Clusters:** cells bunch together in organs, but mostly because I told arriving cells to sometimes land near existing ones. With that rule off, they're spread randomly. In the mixed tank, about 4 in 10 clusters contain more than one cancer type.
6. **It fits the public data worse than v4**, mainly which organs tumours show up in. It also doesn't fix v4's biggest miss: too few patients with tumours in several organs.

## The music file
Each tank's month-by-month organ states are written as **bits** (is something sleeping, growing, or held in the sponge in this organ?) and as a **MIDI song**. Each organ is a note, louder when more happened there, one beat per month. Single-cancer tanks are mostly silence with a few notes. The mixed tank is busier. It's a way to *hear* the run, not a result.

## Where things are
- `RESULTS_SUMMARY.md`: all the numbers with confidence ranges
- `EXECUTION_MODEL_VERDICT.md`: the conveyor-belt answer with code references
- `MAPPING.md`: how each piece was built, and which numbers are my assumptions
- `ITERATION_LOG.md`: what was run, in what order, and what changed
- `charts/`: pictures
- `midi/`: the bit strings and songs
- `code/`: everything needed to re-run it
