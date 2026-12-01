"""Workflow: a Training Set symbol replayed bar by bar, and where the marks are kept."""
from scene import Scene

c = Scene("workflow-replay", 1240, 590, "Replaying a symbol bar by bar")

W, H = 245, 128
X = [20, 338, 656, 974]
TOP, LOW = 80, 290

# Top row, left to right.
c.node(X[0], TOP, W, H, "Pick a symbol", ["From the Training Set list", "Each has a first day to start"],
       "person")
c.node(X[1], TOP, W, H, "Load a window", ["Bars and volume for a range", "Built from the stored bars"],
       "module", "action")
c.node(X[2], TOP, W, H, "Move the playhead", ["Bars after it are hidden", "Overlays are clipped too"],
       "browser", "action")
c.node(X[3], TOP, W, H, "Read the research", ["Asked as of the playhead", "Completed sessions only"],
       "shield", "action")

# Bottom row, right to left, so the path reads as one loop.
c.node(X[3], LOW, W, H, "Mark BUY or SELL", ["At the playhead bar", "Its bar time is stored"],
       "person", "action")
c.node(X[2], LOW, W, H, "Save the marks", ["One file per symbol", "Keyed to bar time"],
       "file", "data")
c.node(X[1], LOW, W, H, "Reviewed range", ["Furthest bar shown", "A skip counts when watched"],
       "file", "data")
c.node(X[0], LOW, W, H, "Step on or stop", ["Next bar or next symbol", "Resumes at the last bar"],
       "process", "action")

mid_top, mid_low = TOP + H / 2, LOW + H / 2
for i, label in enumerate(["pick", "window", "playhead"]):
    c.link([(X[i] + W, mid_top), (X[i + 1], mid_top)], label, (X[i] + W + 36, mid_top - 12), None)
    c.step(X[i] + W + 36, mid_top + 24, i + 1)
c.link([(X[3] + W / 2, TOP + H), (X[3] + W / 2, LOW)], "marks", (X[3] + W / 2 + 44, 252), None)
c.step(X[3] + W / 2 - 24, 248, 4)
for n, (i, label) in enumerate([(3, "saved"), (2, "reviewed"), (1, "resume")], start=5):
    c.link([(X[i], mid_low), (X[i - 1] + W, mid_low)], label, (X[i] - 36, mid_low - 12), None)
    c.step(X[i] - 36, mid_low + 24, n)

c.note(20, 458, 1200, 118, [
    "The marks are the only output. Nothing here trains, scores or predicts; that is a later step.",
    "A symbol with no completed daily data shows as unavailable, not as a price from a later day.",
    "The page hides later bars. The window it loads can run past the playhead.",
    "The hiding is a display guard, not a limit on the data sent to the page.",
], title="Where it stops, by design")

c.finish("A symbol is picked and a window of its stored bars is loaded. The playhead moves one bar at a time and "
         "the chart, overlays and research panel show only what is up to the playhead. A BUY or SELL mark is "
         "saved for the symbol at its bar time, and the furthest bar reviewed is recorded so that resuming starts "
         "there. The marks are the only output; no model is trained here.")
