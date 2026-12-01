"""Architecture: what runs on this computer, what it keeps, and the outbound calls it makes when used."""
from scene import Scene

c = Scene("architecture", 1240, 700, "TradeSage architecture")

W, H = 250, 120
ROW1, ROW2 = 120, 290

# This computer: the browser, the local server, and the stores it reads and writes.
c.panel(20, 66, 1200, 380, "This computer")
c.node(60, ROW1, W, H, "Browser", ["Plain JavaScript pages", "Chart, screener, Training Set"],
       "browser", "input")
c.node(495, ROW1, W, H, "Local server", ["FastAPI, bound to 127.0.0.1", "Routes, screen, replay, labels"],
       "module", "action")
c.store(930, ROW1 - 10, 250, 140, "PostgreSQL", ["Candles by interval", "Research and news tables"])
c.node(60, ROW2, W, 110, "Local settings file", ["Connection settings and tokens", "Read by the server only"],
       "file", "ghost")
c.node(495, ROW2, W, 110, "Background collectors", ["Run inside the server", "Restart with back-off on error"],
       "process", "action")
c.store(930, ROW2 - 10, 250, 140, "Local data", ["Labels and notes in the project", "Indicator datasets, outside it"])

c.link([(60 + W, ROW1 + H / 2), (495, ROW1 + H / 2)])
c.label(402, ROW1 + H / 2 - 10, "same machine")
c.link([(495 + W, ROW1 + H / 2), (930, ROW1 + H / 2)])
c.label(837, ROW1 + H / 2 - 10, "queries")
c.link([(620, ROW1 + H), (620, ROW2)])
c.label(660, ROW1 + H + 36, "starts")
c.link([(495 + W, ROW1 + 110), (837, ROW1 + 110), (837, ROW2 + 70), (930, ROW2 + 70)])

# Outside this computer: each call is made by a feature that is running.
c.panel(20, 470, 1200, 170, "Outside this computer")
OUT = 520
c.node(60, OUT, 330, 110, "Broker market data", ["Historical candles on request", "Live ticks in market hours"],
       "plug", "input")
c.node(455, OUT, 330, 110, "News sources", ["Headlines and stories", "Polled while the server runs"],
       "cloud", "input")
c.node(850, OUT, 330, 110, "Model API, optional", ["Headline ratings", "Gets story text and market context"],
       "cloud", "action")
c.link([(560, ROW2 + 110), (560, 452), (225, 452), (225, OUT)], dashed=True)
c.link([(620, ROW2 + 110), (620, OUT)], dashed=True)
c.link([(680, ROW2 + 110), (680, 452), (1015, 452), (1015, OUT)], dashed=True)

c.note(20, 652, 1200, 80, [
    "Labels and notes are kept in the local stores and are never sent out. The outbound calls ask for market",
    "data and news; the model call sends story text with derived market context.",
], title="Where data goes")

c.finish("Browser pages talk only to the local server on this computer. The server reads and writes PostgreSQL and "
         "local files, runs its background collectors, and reads a local settings file. Outside this computer, "
         "the server calls a broker's market-data API and news sources, and optionally a model API for headline "
         "ratings. Labels, notes and screener results are not sent anywhere.")
