"""Static checks for web assets that have no Python API surface."""

from pathlib import Path

WEB = Path(__file__).resolve().parents[1] / "oncf" / "web"


def test_rail_infrastructure_link_is_external_and_accessible():
    html = (WEB / "index.html").read_text(encoding="utf-8")

    assert 'id="settingsRailInfra"' in html
    assert "https://www.openrailwaymap.org/" in html
    assert 'target="_blank"' in html
    assert 'rel="noopener noreferrer"' in html
    assert 'data-i18n="settings.railInfra"' in html
    assert 'id="railInfraHint"' in html
    assert 'data-i18n="settings.railInfraHint"' in html


def test_rail_infrastructure_strings_exist_in_all_languages():
    i18n = (WEB / "i18n.js").read_text(encoding="utf-8")

    assert i18n.count('"settings.railInfra":') == 3
    assert i18n.count('"settings.railInfraHint":') == 3


def test_onboard_gps_mode_assets_exist():
    html = (WEB / "index.html").read_text(encoding="utf-8")

    for element_id in [
        "onboardGpsHint",
        "tripStatusModeBadge",
        "progressMode",
        "stopsGpsBadge",
        "selGpsRow",
        "legendTrain",
        "nextCountdownLabel",
    ]:
        assert f'id="{element_id}"' in html

    for function_name in [
        "projectOnRoute",
        "buildGpsStopDistances",
        "updateOnboardGps",
        "gpsEstimate",
        "renderGpsTripStatus",
        "renderGpsNextStop",
    ]:
        assert f"function {function_name}(" in html

    i18n = (WEB / "i18n.js").read_text(encoding="utf-8")
    for key in [
        "status.gpsObserved",
        "status.gpsNote",
        "onboard.gpsHint",
        "progress.gpsAt",
        "stop.gpsArrival",
        "legend.gpsTrain",
        "next.ahead",
    ]:
        assert i18n.count(f'"{key}":') == 3


def test_phase_one_metadata_and_landmarks():
    html = (WEB / "index.html").read_text(encoding="utf-8")

    assert '<h1 class="brand"' in html
    assert '<meta name="description"' in html
    assert '<meta name="theme-color"' in html
    assert '<meta property="og:title"' in html
    assert 'id="a11yStatus"' in html and 'aria-live="polite"' in html
    assert 'id="alertBanner" class="alert-banner" role="status"' in html
    assert 'id="mapSummary"' in html


def test_phase_one_source_badge_is_exact():
    html = (WEB / "index.html").read_text(encoding="utf-8")

    assert 'dataType === "scheduled_official" || dataType === "mixed"' in html
    assert 'dataType.includes("official")' not in html


def test_phase_one_progress_uses_transform_and_aria():
    html = (WEB / "index.html").read_text(encoding="utf-8")

    assert 'id="journeyProgressBar" role="progressbar"' in html
    assert 'id="tripStatusProgress" role="progressbar"' in html
    assert 'fill.style.transform = `scaleX(${fraction.toFixed(4)})`' in html
    assert 'fill.style.transform = pct == null ? "scaleX(0)"' in html
    assert 'style.transform = `scaleX(${speedScale.toFixed(3)})`' in html
    assert 'document.getElementById("progressFill").style.width' not in html


def test_phase_one_stops_are_keyboard_buttons():
    html = (WEB / "index.html").read_text(encoding="utf-8")

    assert 'const row = document.createElement("button");' in html
    assert 'row.type = "button";' in html
    assert 'localizedStationName(s)' in html
    assert 'row.setAttribute("aria-current"' in html
    assert 'el.children[focusedIndex].focus' in html


def test_phase_one_planner_uses_native_dialog_and_names():
    html = (WEB / "index.html").read_text(encoding="utf-8")

    assert '<dialog class="overlay" id="searchOverlay"' in html
    assert "overlay.showModal()" in html
    assert "overlay.close()" in html
    assert "fromCombo.setSelectedQuiet({ value: from, label: originName })" in html
    assert "toCombo.setSelectedQuiet({ value: to, label: destName })" in html
    assert "search.currentTripLoaded" in html


def test_phase_one_reduced_motion_and_touch_targets():
    html = (WEB / "index.html").read_text(encoding="utf-8")

    assert "@media (prefers-reduced-motion: reduce)" in html
    assert "function prefersReducedMotion()" in html
    assert "function motionMs(ms)" in html
    assert "function motionBehavior()" in html
    assert "font-size: 16px" in html
    assert ".link-btn { min-height: 32px; }" in html


def test_phase_one_friendly_errors_keep_technical_details():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    i18n = (WEB / "i18n.js").read_text(encoding="utf-8")

    assert "function appendErrorDetails(" in html
    assert 't("traffic.unavailable")' in html
    assert 't("departures.unavailable")' in html
    assert '"error.details":' in i18n
    assert '"traffic.unavailable": "Traffic information unavailable: {error}"' not in i18n
    assert '"departures.unavailable": "Live departures unavailable: {error}"' not in i18n


def test_phase_one_new_strings_exist_in_all_languages():
    i18n = (WEB / "i18n.js").read_text(encoding="utf-8")

    for key in [
        "app.title",
        "app.tripTitle",
        "map.summary",
        "map.summaryEmpty",
        "error.details",
        "status.unavailableHint",
        "search.currentTrip",
        "search.currentTripLoaded",
        "progress.journey",
        "progress.trip",
    ]:
        assert i18n.count(f'"{key}":') == 3, key


def test_phase_two_mobile_layout_is_full_page():
    html = (WEB / "index.html").read_text(encoding="utf-8")

    assert "body { overflow-y: auto; -webkit-overflow-scrolling: touch; }" in html
    assert "#app { height: auto; min-height: 100dvh; }" in html
    assert "main { grid-template-columns: 1fr; grid-template-rows: auto auto; align-content: start; }" in html
    assert "height: clamp(180px, 42svh, 420px);" in html
    assert ".panel-scroll { overflow-y: visible; }" in html
    assert "#routeChip { display: none; }" in html
    assert ".trip-strip > * { flex: 0 0 auto; }" in html


def test_phase_two_active_trip_cards_come_first():
    html = (WEB / "index.html").read_text(encoding="utf-8")

    assert "#tripStatusCard { order: 5; }" in html
    assert "#nextCard { order: 10; }" in html
    assert "#speedCard { order: 12; }" in html
    assert "#selectedCard { order: 15; }" in html
    assert "#stopsCard { order: 20; }" in html
    assert "#destinationsCard { order: 50; }" in html
    assert "body.trip-active #quickCard { order: 60; }" in html


def test_phase_two_mobile_native_baseline():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    map3d = (WEB / "map3d.js").read_text(encoding="utf-8")

    assert "interactive-widget=resizes-content" in html
    assert "overscroll-behavior-y: none" in html
    assert "@media (hover: hover) and (pointer: fine)" in html
    assert "user-select: none; -webkit-user-select: none;" in html
    assert "body:has(dialog[open]) { overflow: hidden; }" in html
    assert '[dir="rtl"] .map-find { left: calc(380px + 58px); }' in html
    assert "function journeyFitPadding()" in html
    assert "const fitPadding = () =>" in map3d


def test_phase_three_first_paint_engine_and_trip_loading():
    html = (WEB / "index.html").read_text(encoding="utf-8")

    assert '<link rel="preconnect" href="https://unpkg.com" />' in html
    assert 'href="https://unpkg.com/maplibre-gl@5.9.0/dist/maplibre-gl.js"' in html
    assert 'document.body.classList.add("vector")' in html
    assert 'document.body.classList.add("trip-pending")' in html
    assert 'document.body.classList.remove("trip-pending")' in html
    assert 'body.trip-pending .panel-scroll' in html
    assert 'id="tripLoadingCard"' in html
    assert "body.trip-pending .trip-strip, body.trip-active .trip-strip { min-height: 28px; }" in html


def test_phase_four_gps_station_detection_is_dwell_based():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    i18n = (WEB / "i18n.js").read_text(encoding="utf-8")

    assert "const GPS_STOP_GEOFENCE_M = 300;" in html
    assert "const GPS_STOP_ROUTE_WINDOW_M = 400;" in html
    assert "const GPS_STOP_DWELL_KMH = 8;" in html
    assert "const GPS_STOP_DWELL_MS = 10000;" in html
    assert "const GPS_STOP_DEPART_KMH = 15;" in html
    assert "const GPS_STOP_DEPART_M = 350;" in html
    assert "function tryGpsDeparture(" in html
    assert 'obs.arrivalMethod = "dwell"' in html
    assert 'arrivalMethod = "geofence"' in html
    assert "obs.dwellSeconds" in html
    assert "stop.gpsDwell" in i18n
    assert i18n.count('"stop.gpsDwell":') == 3
