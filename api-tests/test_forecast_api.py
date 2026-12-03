# Open-Meteo forecast API - test suite (Python + requests + pytest)
# Each test sends one real request and checks the answer against api-tests/SPEC.md.
# Bozeman, MT is the test location (45.68, -111.04).
import pytest
import requests

URL = "https://api.open-meteo.com/v1/forecast"
BOZEMAN = {"latitude": 45.68, "longitude": -111.04}


def get(**params):
    """Sends a GET request to the forecast API and returns the response."""
    return requests.get(URL, params=params, timeout=15)


def known_issue(issue_id, summary):
    """Marks a test that fails because of a filed issue (see bug-reports/)."""
    return pytest.mark.xfail(reason=f"{issue_id}: {summary}", strict=True)


def expect_error(response, words_in_reason):
    """Spec rule 4: bad input -> HTTP 400 + {"error": true, "reason": ...}."""
    assert response.status_code == 400
    body = response.json()
    assert body["error"] is True
    assert words_in_reason.lower() in body["reason"].lower()


# ---------- Rule 5 + 6: a normal request works ----------

def test_bozeman_hourly_forecast_returns_24_hours():
    r = get(**BOZEMAN, hourly="temperature_2m", forecast_days=1)
    assert r.status_code == 200
    hourly = r.json()["hourly"]
    assert len(hourly["time"]) == 24                          # 1 day = 24 hours
    assert len(hourly["temperature_2m"]) == len(hourly["time"])  # one value per hour


def test_response_is_near_requested_location():
    # The API snaps to its nearest grid point, so allow a small difference
    body = get(**BOZEMAN).json()
    assert abs(body["latitude"] - 45.68) < 0.1
    assert abs(body["longitude"] - (-111.04)) < 0.1


# ---------- Rule 1: latitude boundaries ----------

@pytest.mark.parametrize("lat", [-90, 90])
def test_latitude_at_the_limits_is_accepted(lat):
    assert get(latitude=lat, longitude=0).status_code == 200


# Designed by Hudson (value + expected message), typed with AI help:
# 90.01 is the smallest step past the +90 limit, so it must be rejected.
def test_latitude_just_over_90_is_rejected():
    expect_error(get(latitude=90.01, longitude=0), "latitude must be in range")


# ---------- Rule 2: longitude boundaries ----------

@pytest.mark.parametrize("lon", [-180, 180])
def test_longitude_at_the_limits_is_accepted(lon):
    assert get(latitude=0, longitude=lon).status_code == 200


def test_longitude_over_180_is_rejected():
    expect_error(get(latitude=0, longitude=180.5), "longitude must be in range")


# ---------- Rule 3: forecast_days boundaries ----------

@pytest.mark.parametrize("days", [0, 16])
def test_forecast_days_at_the_limits_is_accepted(days):
    assert get(**BOZEMAN, forecast_days=days).status_code == 200


def test_forecast_days_17_is_rejected():
    expect_error(get(**BOZEMAN, forecast_days=17), "forecast days is invalid")


def test_daily_data_has_one_entry_per_day():
    r = get(**BOZEMAN, daily="temperature_2m_max", forecast_days=3)
    assert len(r.json()["daily"]["time"]) == 3


# ---------- Rule 4: bad input types ----------

def test_text_instead_of_a_number_is_rejected():
    expect_error(get(latitude="abc", longitude=0), "invalid")


# ---------- Rule 7: unit conversion ----------

def test_fahrenheit_matches_celsius_converted():
    c = get(**BOZEMAN, daily="temperature_2m_max", forecast_days=3).json()
    f = get(**BOZEMAN, daily="temperature_2m_max", forecast_days=3,
            temperature_unit="fahrenheit").json()
    assert f["daily_units"]["temperature_2m_max"] == "°F"
    for c_val, f_val in zip(c["daily"]["temperature_2m_max"], f["daily"]["temperature_2m_max"]):
        assert f_val == pytest.approx(c_val * 9 / 5 + 32, abs=0.2)  # both are rounded to 0.1


# ---------- Rule 8: time zone ----------

def test_denver_timezone_offset():
    body = get(**BOZEMAN, timezone="America/Denver").json()
    assert body["utc_offset_seconds"] in (-7 * 3600, -6 * 3600)  # MST or MDT


# ---------- Rule 9: error messages (known issues) ----------

@known_issue("API-001", "missing latitude gives a misleading error message")
def test_missing_latitude_says_latitude_is_required():
    expect_error(get(longitude=0), "latitude is required")


@known_issue("API-002", "bad variable name leaks internal type names in the error")
def test_bad_variable_error_does_not_leak_internal_names():
    r = get(**BOZEMAN, hourly="not_a_var")
    assert r.status_code == 400
    assert "<" not in r.json()["reason"]   # internal generic type names use < >
