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
