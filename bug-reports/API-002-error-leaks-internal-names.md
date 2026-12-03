# API-002 · Invalid variable name leaks internal type names in the error

**System:** Open-Meteo forecast API (live, public) · found 2026-12-02

**Severity:** Low. No user data is exposed, but internal implementation details appear in a public error, and the message is hard to read.

**Steps to reproduce:**
1. Send `GET https://api.open-meteo.com/v1/forecast?latitude=45&longitude=-111&hourly=not_a_var`

**Expected result:** HTTP 400 with a plain reason such as "Unknown hourly variable: not_a_var".

**Actual result:** HTTP 400 with a reason that includes internal type names: `Cannot initialize SurfacePressureAndHeightVariable<VariableAndPreviousDay, VariableOrSpread<ForecastPressureVariable>, ForecastHeightVariable> from invalid String value not_a_var`.

**Spec rule:** #9, error messages should not expose internal code.

**Automated test:** `api-tests/test_forecast_api.py::test_bad_variable_error_does_not_leak_internal_names` (xfail, strict)

**Note:** both issues are cosmetic/low risk; reported here as portfolio findings, not yet sent to the Open-Meteo maintainers.
