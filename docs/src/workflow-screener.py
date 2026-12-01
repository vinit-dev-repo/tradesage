"""Workflow: from a chosen day to a ranked list of symbols, with the elements that fired shown per row."""
from scene import Scene

c = Scene("workflow-screener", 1240, 590, "Screening the universe by grouped elements")

W, H = 245, 128
X = [20, 338, 656, 974]
TOP, LOW = 80, 290

# Top row, left to right.
c.node(X[0], TOP, W, H, "Choose a day", ["The latest stored day by default", "Stored daily data only"],
       "person")
c.node(X[1], TOP, W, H, "Tick elements", ["44 elements in seven groups", "Tick as many as you need"],
       "module", "action")
c.node(X[2], TOP, W, H, "Combine the groups", ["Groups combine with AND", "Elements in a group: OR"],
       "process", "action")
c.node(X[3], TOP, W, H, "Limit the universe", ["Liquid ordinary equities", "As of the chosen day"],
       "shield", "action")

# Bottom row, right to left.
c.node(X[3], LOW, W, H, "Rank the matches", ["Ordered by a score", "Ties sorted by symbol"],
       "module", "action")
c.node(X[2], LOW, W, H, "Show what fired", ["Each row lists the selected", "elements that fired"],
       "file", "data")
c.node(X[1], LOW, W, H, "Open a chart", ["Any row opens the chart", "in the Symbol Explorer"],
       "browser", "result")
c.node(X[0], LOW, W, H, "Change and run again", ["Edit the selection", "Each run reads the day again"],
       "process", "action")

mid_top, mid_low = TOP + H / 2, LOW + H / 2
for i, label in enumerate(["day", "tick", "combine"]):
    c.link([(X[i] + W, mid_top), (X[i + 1], mid_top)], label, (X[i] + W + 36, mid_top - 12), None)
    c.step(X[i] + W + 36, mid_top + 24, i + 1)
c.link([(X[3] + W / 2, TOP + H), (X[3] + W / 2, LOW)], "limit", (X[3] + W / 2 + 44, 252), None)
c.step(X[3] + W / 2 - 24, 248, 4)
for n, (i, label) in enumerate([(3, "ranked"), (2, "shown"), (1, "opened")], start=5):
    c.link([(X[i], mid_low), (X[i - 1] + W, mid_low)], label, (X[i] - 36, mid_low - 12), None)
    c.step(X[i] - 36, mid_low + 24, n)

c.note(20, 458, 1200, 112, [
    "No match: the list is empty and the count is zero. Nothing is added to make a list look useful.",
    "The screen reads stored daily data as of the chosen day. It places no orders and fetches no live prices.",
    "Within a group one element is enough. Across groups every group must match.",
], title="Where it stops, by design")

c.finish("A day is chosen, then elements are ticked in groups. Elements inside a group combine with OR and the "
         "groups combine with AND, so a symbol must satisfy every group. The universe is limited to liquid "
         "ordinary equities as of that day. Matches are ordered by a score and each row lists the selected "
         "elements that fired; a row opens the symbol's chart. An empty result is shown as empty.")
