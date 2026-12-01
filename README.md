# ONCF Live Map

A Morocco rail tracker: scheduled stop times, **live station departure boards**
and a rich interactive map.

All runtime ONCF API traffic goes through the private gateway:

```text
https://shortora.duckdns.org/oncf
```

The app never calls the upstream data host directly. This repository contains
only the gateway client; the upstream extraction and research notes are kept in
a separate private repository.

![ONCF Live Map](docs/gateway-ui.png)

## Highlights

- **Map-first interface** — opens on the map, with a compact **Plan / Live /
  Map** toolbar.
- **Live station departures** — real departure times, delay minutes and delay
  level, refreshed every 60 seconds.
- **Where is it now?** — timetable-based position estimate with the current leg
  and delay shift, or a clearly labelled GPS-observed view when you are onboard.
- **I'm on this trip** — one tap makes the map follow the GPS-projected position
  when available (otherwise the estimate), persists across reloads, and offers
  the mode when GPS finds you at the origin.
- **Direct destinations** — every city reachable from the current origin without
  changing trains, computed from the existing GTFS feed.
- **Speed card** — live GPS speed when the device reports it, otherwise the
  timetable average for the current leg, explicitly labelled as an estimate.
- **Observed punctuality** — local on-time/delay KPIs from the live boards this
  installation has actually seen.
- **Community reports** — travellers can report a cancellation or departure
  delay, confirm/dispute others, all marked unverified.
- **English / French / Arabic UI** — language selector with RTL Arabic.
- **Journey planner** — city or station autocomplete, popular routes, nearest
  station, recent routes, direct-train preselection.
- **Selected trip ribbon** — white/amber glowing route, animated direction
  dashes, green **Start** / red **End** markers, travelled portion filled amber.
- **Night map** — dark vector map by default, with all OpenFreeMap styles
  (Positron, Bright, Liberty, Dark, Fiord, 3D side view), Classic Leaflet,
  satellite and terrain, plus a Map settings dialog with performance modes and
  layer toggles.
- **Traffic notices** — official works/service notices from the gateway.
- **Station search, stops, dwell times, GPS, proximity alerts and fullscreen.**

## Live departures

```bash
python -m oncf departures --station 231
```

The sidebar card:

- auto-fills with the journey origin and refreshes every 60 s;
- highlights your train with an amber border;
- has a **Near me** GPS shortcut and quick chips for Rabat Ville, Casa
  Voyageurs, Marrakech and Fès;
- serves the last disk cache in `--offline` mode.

This is a **station board**, not a train GPS feed. The app never claims a live
position between stations.

## Where is it now?

For a loaded journey, the **Where is it now?** card estimates the current
position from the published timetable and route shape:

- **Not departed — Casa Voyageurs**
- **At Fès**
- **En route: Fès → Meknès**
- **Arrived at Oujda**

A live station board can supply the actual departure delay at the origin; after
the train has left, community delay reports can shift the estimate. The card
shows the progress, the current/next station, the applied delay and its source.
Without a valid onboard GPS fix, every value is labelled **Timetable estimate**
— ONCF publishes no train positions. With onboard GPS, the card switches to
**GPS-observed** and says it is the passenger's device, not train telemetry.
The API endpoint is:

```text
GET /api/trip-status?train=MA&from=200&to=490&date=2026-11-27
```

## Community reports

The **Report a problem** button opens a native dialog for:

- **Departure delay** (minutes),
- **Cancellation**,
- **Other**.

Reports are stored locally in `data/reports/reports.json` (not committed), shown
next to the trip, and can be **confirmed** or **disputed**. Each browser gets a
random anonymous client id (`oncf:clientId`); the server keeps **one vote per
client per report**. Repeating the same vote is idempotent, and switching from
confirm to dispute moves the count instead of incrementing both. Buttons are
disabled while a vote is in flight. They are explicitly **unverified community
observations**, not official ONCF cancellations. The API is:

```text
GET  /api/reports?train=MA&date=2026-11-27&client_id=...
POST /api/reports
POST /api/reports/{id}/vote   {"vote":"confirm","client_id":"..."}
```

A cancellation report adds an advisory but does not overwrite the timetable
status. A delay report shifts the estimate and is labelled `community`; a live
board delay takes precedence when the train is still at the origin.

## Languages

The UI language selector supports **English, Français and العربية**. The choice
is stored in `oncf:lang`; Arabic switches the document to RTL. All UI chrome,
labels, dates, counts and error/banner messages are translated (including the
static map controls, dynamic panels, page title and map summary). Station names
follow the selected language when the source publishes that name (Arabic and
English names are available for stations); otherwise they fall back to the
published French name. Official ONCF notice bodies and community report messages
remain in their published language.

## Accessibility

- The stops panel uses real buttons: Tab reaches every stop, Enter/Space selects
  it, and focus stays on the same stop when the list re-renders.
- **Plan journey** is a native modal dialog. Background content is inert, Tab
  stays inside, Esc closes it, and focus returns to the control that opened it.
- Journey progress and trip progress are exposed as progress bars with live
  values; completed stop/time changes are announced through a polite live region.
- `prefers-reduced-motion: reduce` disables route pulses, the live dot, train
  animation and map camera flights, and uses instant scrolling.
- Touch targets for small icon/clear controls are at least 32–40 px on mobile;
  inputs use a 16 px font to avoid iOS zoom.
- On phones and tablets the page scrolls naturally: the map is about 42 % of
  the viewport and the panel is a full-length page below it, so cards are not
  trapped in a tiny internal scroller. The header compacts to one row, the
  redundant route chip is hidden, and the train/source/status chips stay
  visible. Active-trip cards (status, next stop, speed, selected stop) come
  before the always-on cards.

## Performance

- The saved map engine is applied before the first paint, so the hidden classic
  Leaflet map can no longer paint as the largest element or flash before the
  vector map.
- Deep-linked trips show a stable loading card while the journey loads; the
  mobile chip row also reserves its height, so the map and panel do not jump
  when the trip data arrives.
- Preconnect hints cover the library and tile hosts, and MapLibre is preloaded
  in parallel with the page CSS.
- Local Chrome DevTools measurement at 390×844 with Fast 4G and 4× CPU
  throttling: the root page records **LCP ≈ 0.43 s / CLS ≈ 0.017**. A deep link
  that must wait for journey and trip-status APIs records **CLS ≈ 0.15**;
  its LCP is data-bound (≈ 3.5–4.5 s) rather than asset-bound.

## I'm on this trip

Tap **I'm on this trip** on the status card to enter a persistent follow mode:

- the map follows the **GPS-projected position** when the device has a valid
  fix; otherwise it follows the timetable estimate;
- a valid fix is fresh (≤45 s), accurate (≤150 m) and within roughly 150–400 m
  of the route, scaled by accuracy;
- the status card switches to **GPS-observed**, and the progress ribbon, train
  marker, stop list and next-stop card use that projected position;
- stops are marked **current**, **passed** or upcoming; arrival and departure
  times are recorded as **GPS-observed** and compared with the schedule;
- a stop is only marked **arrived** after the phone stays inside a 300 m station
  geofence, within 400 m of the stop's route position, at ≤8 km/h for at least
  10 s. Departure is recorded after moving beyond 350 m / route +120 m at
  ≥15 km/h. A fast pass-through does not create a false arrival;
- each observation stores its method (`dwell` or `geofence`), confidence and
  dwell seconds **on this device**, ready for opt-in aggregation later. Nothing
  is uploaded in this phase;
- if GPS is stale, weak or off the route, the app falls back to the timetable
  and says why in the onboard hint;
- the status card gets an amber onboard outline and the button becomes
  **Leave trip**;
- the choice survives a page reload (`oncf:onboard`), and observations survive
  in `oncf:onboardGps`;
- if GPS is enabled and you are within 2 km of the boarding station, the app
  offers **“Yes, I'm on board”** instead of requiring the button.

This is still **your device's GPS**, not train telemetry. Stop times marked GPS
are observed by the phone, not published by ONCF, and the projection is shown on
the note. **Leave trip** stops the follow behavior without closing the journey.

## Direct destinations

For the current origin, the **Direct destinations** card lists every downstream
station reachable on the same train — no changes, no new API. It is computed by
iterating the GTFS trips that call at the origin and collecting their later
stops, then keeping the earliest departure per destination.

Each row shows the destination, next departure, train, product/colour and
duration. Clicking a row opens that direct journey in the existing planner.

```text
GET /api/destinations?station=200&date=2026-11-28&limit=40
```

The station names are display-cleaned (`Aéroport Mohammed V`, `Aïn Taoujdate`,
`Beni Oukil`, `Sebaa Aioun`, `Facultés`, `Fès`, `Kénitra`, `Meknès`, `Salé`),
and Supratours `(suprat.)`/`(supra.)` markers are removed from route labels.
Station codes and trip identities are unchanged.

## Observed punctuality

Every fresh live station board is appended to a local JSONL log, but only when
a departure is first seen or its real time changes. Repeated identical polls do
not inflate the sample.

The **Observed punctuality** card shows:

- number of observations;
- on-time percentage (≤5 min);
- delayed (>5 min) and severe (>15 min);
- average/median/max delay;
- stations and trains covered.

```text
GET /api/punctuality?days=7
```

This is **your installation's sample**, not an official ONCF punctuality
statistic. The log lives in `data/punctuality/observations.jsonl` and is
git-ignored.

## Install and run

```bash
python -m pip install -r requirements.txt
python -m oncf live --port 8767
```

Open <http://127.0.0.1:8767>.

Defaults already point at the gateway. Override only if needed:

```bash
set ONCF_BASE_URL=https://shortora.duckdns.org/oncf
set ONCF_MOBILE_BASE=https://shortora.duckdns.org/oncf
```

Jump straight into a trip:

```bash
python -m oncf live --train MA --from 200 --to 490 --date 2026-11-27 --official-station 380
```

## CLI

```bash
python -m oncf stations --search Rabat
python -m oncf search --from 200 --to 490 --date 2026-11-27
python -m oncf stop --train MA --from 200 --to 490 --station 380 --date 2026-11-27
python -m oncf departures --station 231
python -m oncf sources
```

## Gateway

Only these read paths are used under `/oncf`:

| Path | Purpose |
|---|---|
| `POST /api/schedule` | station-to-station timetables |
| `GET /cache/stations`, `/cache/cities`, `/cache/getServerTimeZone` | reference data |
| `POST /mobile/DepartingTrains` | live station board |
| `POST /mobile/schedule` | mobile timetable |
| `GET /media/CMS/{fr,ar,en}/news` | traffic notices |
| `GET /media/CMS/{fr,ar,en}/pages` | timetable/notices fallback |
| `GET /media/static/...` | timetable PDFs |
| `GET /info-travaux` | official works page |

The gateway is read-only, rate-limited and makes its own TLS connection
upstream. No upstream hostnames, keys or cookies are part of this repository.

## Map

The default **Vector** engine uses MapLibre GL and a dark **Night** style. The
OpenFreeMap styles are available from the same selector:

- **Night** — CARTO Dark Matter (default);
- **Positron** — light minimal;
- **Bright** — light detailed;
- **Liberty** — detailed OSM-style streets/buildings;
- **Dark** — dark minimal;
- **Fiord** — blue minimal;
- **3D** — Liberty with a pitched side view (55°) and building extrusions;
- **Satellite** — Esri imagery;
- **Terrain** — Classic/Leaflet terrain.

- full Morocco network, stations, bilingual labels;
- selected journey ribbon with progress fill and direction dashes;
- station finder, scale, fullscreen, GPS;
- **Focus trip** dims the background network.

The **Classic** engine uses Leaflet with Night (Esri imagery + dark tint),
Satellite, Streets and Terrain. **3D map** adds pitch and building extrusions.
OpenFreeMap vector-only styles (Positron, Bright, Liberty, Dark, Fiord, 3D)
automatically switch to the Vector engine and are remembered across reloads.

The **Map settings** dialog adds **Auto / Smooth / High detail** quality modes,
toggles for network, places, city labels, 3D buildings, route glow and train
animation, plus fit/focus/Morocco/fullscreen/reset actions. Auto adapts label
density and effects to the device. Only the key-free Vector and Classic engines
are shown; Mapbox and Google are intentionally hidden and no API keys are
requested. **Rail infrastructure** in Map settings opens OpenRailwayMap at the
current map view in a new tab (tracks, signals, electrification). It is a link,
not an embedded overlay, so no GPL tile dependency is added. See
[`docs/MAP_RESEARCH.md`](docs/MAP_RESEARCH.md) for the key-free map survey.

## Honesty

- Live **station departure times and delay levels** are real.
- Train positions between stations, per-stop real times, platforms/voie and
  structured cancellations are **not published**. The orange map marker is a
  timetable estimate, or the passenger's projected GPS position in
  GPS-observed onboard mode; it is never train telemetry.
- GPS-observed arrival/departure times come from the phone crossing a stop on
  the route. They are not official ONCF times.
- The phone's GPS is live and stays on the device.
- Route geometry is static and checked against OpenStreetMap rail: all 56,176
  GTFS shape points are within 2 m of a mapped rail way, and long segments
  deviate by at most 10 m. This does not make the train marker live.
- ONCF data belongs to ONCF. This gateway is for personal/interoperability use;
  do not resell or redistribute the raw feed. The community GTFS feed remains
  ODbL.
- Timetable data from
  [oncf-gtfs-unofficial](https://github.com/orhazal/oncf-gtfs-unofficial)
  (ODbL), built from ONCF’s published timetables; station locations
  © OpenStreetMap contributors.

## Tests

```bash
python -m pytest -q
```

193 tests cover stop calculations, timezone quirks, GTFS, live departure
parsing/caching, route-shape fallback, works notices, trip status, community
reports and vote idempotence, direct destinations, punctuality logging, the
local API contract, source health and static web asset contracts, including the
GPS-observed onboard UI. Tests that require official fixtures skip
automatically when the fixtures are absent.

## Project layout

```text
oncf/
  api.py            timetable client through the gateway
  mobile.py         live station departures + 45 s cache
  traffic.py        works/service notices
  sources.py        gateway health checks
  tracker.py        scheduled progress interpolation
  trip_status.py    where-is-it-now estimator + delay shift
  reports.py        local community reports store
  names.py          display-only GTFS station/route cleanup
  punctuality.py    append-only live-board observations + KPIs
  live.py           local HTTP server + UI
  web/i18n.js       English / French / Arabic UI strings
  web/              MapLibre/Leaflet map, live panel, Night style
docs/
  MAP_RESEARCH.md   key-free map stack survey
```

## Private original

The full upstream extraction, source report, legacy notes and historical
research live in a separate **private** repository. This public repository is
intentionally limited to the gateway version.
