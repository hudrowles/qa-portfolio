# API-001 · Missing latitude gives a misleading error message

**System:** Open-Meteo forecast API (live, public) · found 2026-12-02

**Severity:** Low. The request is correctly rejected, but the message points the developer at the wrong problem.

**Steps to reproduce:**
1. Send `GET https://api.open-meteo.com/v1/forecast?longitude=0` (no `latitude`).

**Expected result:** HTTP 400 with a reason that says latitude is missing or required.

**Actual result:** HTTP 400 with `"reason": "Parameter 'latitude' and 'longitude' must have the same number of elements"`. That message is about list lengths, not a missing parameter, so a developer could waste time looking in the wrong place.

**Spec rule:** #9, error messages should say what's wrong in plain language.

**Automated test:** `api-tests/test_forecast_api.py::test_missing_latitude_says_latitude_is_required` (xfail, strict)
