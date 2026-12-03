# Open-Meteo Forecast API: test spec

The API under test is the free, public **Open-Meteo forecast API** (`https://api.open-meteo.com/v1/forecast`). No key needed.
These are the rules the tests check. They come from the API's public docs and were confirmed by sending real requests on 2026-12-02.

| # | Rule | Valid | Invalid |
|---|---|---|---|
| 1 | `latitude` must be between -90 and 90 | -90, 90 | 90.01, -90.01 |
| 2 | `longitude` must be between -180 and 180 | -180, 180 | 180.5 |
| 3 | `forecast_days` must be between 0 and 16 | 0, 16 | 17 |
| 4 | Bad input returns **HTTP 400** with JSON `{"error": true, "reason": "..."}` | | |
| 5 | Good input returns **HTTP 200** with the requested data | | |
| 6 | `hourly` data: one value per hour, so 1 forecast day = 24 times, and every variable list is the same length as `time` | | |
| 7 | `temperature_unit=fahrenheit` returns °F, and the values equal the °C values converted (F = C × 9/5 + 32, within rounding) | | |
| 8 | `timezone=America/Denver` returns a UTC offset of -7 h (MST) or -6 h (MDT) | | |
| 9 | Error messages should tell the user what's wrong in plain language, without exposing internal code | | |
