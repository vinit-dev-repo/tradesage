# TradeSage

TradeSage is a local research and labelling tool for Indian equities. It runs on one computer. It reads
its price history from a PostgreSQL database and local files, and it is opened in a browser at a
loopback address. It has three working parts: a chart for any liquid symbol, a screener that filters the
universe by indicator, pattern and trend elements, and a replay that shows one symbol bar by bar with the
later bars hidden, so that a person can mark where they would have acted.

This is a research tool. Nothing in it is investment advice.

> **This is the public showcase.** It holds the README, three diagrams with their sources, the diagram
> renderer, and two sample modules with their tests. The full application is kept in a private repository.
> Research material, labelled examples, market data and settings are not included.

## Who it is for

One person who studies Indian equities and wants the price history, the indicators and their own labelled
examples on their own machine, without a hosted service. The app has no sign-in. It is meant for one person
on one computer, and its server accepts connections from the loopback address only.

## What it does for its user

| Need | How TradeSage meets it |
|---|---|
| See a symbol's history with its indicators | Candles and volume from stored bars, volume-weighted averages, RSI, ATR and Bollinger panes, pattern markers, trend bands. The chart is computed on the server from the stored bars. |
| Find the symbols that match a combination of conditions | The screener has 44 selectable elements in seven groups. Groups combine with AND, elements inside a group with OR. The result is limited to liquid ordinary equities as of the chosen day. |
| Review a past move without seeing what came after | The replay hides every bar after the playhead, and the research panel is asked for the state as of the playhead. Marks are stored with their bar time. |
| Keep labels where they can be read and backed up | Labels and notes are plain JSON files in the project folder, written on each change, so they can be read without the app. A backup command packs them into an archive. |
| Get live ticks during market hours | A broker session, when connected, streams live ticks in market hours. The charts and the screener read stored data, so they do not depend on the stream. |
| Keep a background job running after a failure | Background collectors are supervised. A failed collector is retried with a delay that doubles up to five minutes, and a restart never overlaps the old worker. |

## How a replay works

The replay is the part used for labelling, so it comes first.

![Replaying a symbol bar by bar](docs/workflow-replay.svg)

A symbol is picked (1) and a window of its stored bars is loaded, starting at its first day (2). The
playhead moves one bar at a time, and the chart, overlays and panes are clipped to it. The research panel
reads the state as of the playhead, using only completed sessions before it (3). The person marks BUY or
SELL at the playhead bar (4), and the mark is saved for the symbol with its bar time (5). The furthest bar
reviewed is recorded, so a skip counts only over bars that were shown (6). Resuming starts from that bar (7).

The marks are the only output. Nothing in this tool trains, scores or predicts; that is a later step.
The hiding is a display guard. The window the page loads can run past the playhead, so a later bar is
kept out of the picture but is still in the page's memory. Anyone who turns the marks into a dataset has to
keep later bars out of its inputs; the page does not do that for them.

## How the screener works

![Screening the universe by grouped elements](docs/workflow-screener.svg)

A day is chosen and elements are ticked in groups (1 and 2). Elements inside a group combine with OR and the
groups combine with AND, so a symbol must match every group (3). The universe is limited to liquid ordinary
equities as of the chosen day (4). The matches are ordered by a score that counts the firing elements in a
fixed list, with ties sorted by symbol (5). Each row lists the selected elements that fired (6), and a row
opens the symbol's chart (7). The screen reads the stored daily data. It places no orders and fetches no
live prices.

## Architecture

![TradeSage architecture](docs/architecture.svg)

The browser pages talk only to a local server, which is bound to the loopback address. The server reads and
writes a PostgreSQL database for candles, research and news tables, and it reads and writes local files for
labels, notes and indicator datasets. Its background collectors run inside the same process. Broker
credentials and tokens are read from a local settings file by the server. A token pasted into the page goes
to the server once and is saved there; responses carry status only.

Outside the computer, the server makes three kinds of call, and each one is made only by a feature that is
running: requests to a broker's market-data API for historical candles and, during market hours, live ticks;
requests to news sources; and, optionally, calls to a model API that rates headlines. The model call sends story text and
derived market context. Labels and notes are never sent out.

## Stack

Python 3.12, FastAPI with uvicorn, SQLAlchemy, pandas and pyarrow for the research tables, and PostgreSQL.
The frontend is plain JavaScript with the open-source Lightweight Charts library from TradingView. Tests use
the standard `unittest` module. The diagrams are drawn by a small script renderer in this repository, in one
house style.

## Built and not yet

Built: the Symbol Explorer chart with its overlays, notes and live streaming in market hours; the screener;
the Training Set replay with BUY and SELL marks saved per symbol; the original trade labeler over a fixed pool
of historical trades; a stats endpoint; a backup command; and the supervised background collectors.

Not yet: the model that would learn from the marks, which is a separate later project; sign-in or multiple
users; a hosted deployment; and any order placement, which is outside the scope of the tool. The collection
controls do not submit, change or cancel orders.

Known limits: the replay hides later bars in the page, as described above. The launcher and its single-
instance guard are Windows-only. Live data and the historical download need a broker session, and the broker
requires a fresh login each day. The tests for the calculation run from this copy. The supervisor sample
imports the configuration module, which is not published here, so its tests run only in the private
repository.

## What is in this repository

| Path | Contents |
|---|---|
| `README.md` | This page. |
| `docs/` | The three diagrams and their source scripts. |
| `tools/diagrams/` | The renderer and the house style that draw every diagram from its source script. |
| `backend/vwma.py`, `tests/test_vwma.py` | A volume-weighted moving average and its tests. The calculation is textbook maths; nothing in it defines a setup. |
| `backend/service_runtime.py`, `tests/test_service_runtime.py` | The collector supervisor: retry with a capped, doubling delay, and a restart that cancels the old worker before a new one starts. |
| `LICENSE` | Licence. |

The samples are shown for their engineering: the calculation is checked against a plain loop, and the
supervisor is tested for its delays and for the order of cancel and start.

## Licence

All rights reserved. This repository is published for evaluation only; see [LICENSE](LICENSE).
The code, documentation and diagrams may not be copied, used or redistributed without written
permission from the authors.
