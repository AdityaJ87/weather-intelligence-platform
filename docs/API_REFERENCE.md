# API Reference

The application exposes weather-data endpoints through Django REST Framework and a JSON endpoint for the AI climate assistant.

Production base URL:

`https://weather-intelligence-platform-irtm.onrender.com`

Local development base URL:

`http://127.0.0.1:8000`

## Weather API

### List observations

`GET /api/weather/`

Returns paginated weather records. Page size is configured as 50.

Supported query parameters:

| Parameter | Meaning |
|---|---|
| `year` | Exact year |
| `start_year` | Inclusive lower year bound |
| `end_year` | Inclusive upper year bound |
| `parameter` | `Tmax`, `Tmin`, `Tmean`, `Rainfall`, or `Sunshine` |
| `region` | `UK`, `England`, `Scotland`, or `Wales` |
| `period_type` | `annual`, `monthly`, or `seasonal` |
| `period` | Period code, such as `ann`, `jan`, `win` |
| `timescale` | Timescale filter; current dataset uses `date` |

Example:

```http
GET /api/weather/?parameter=Rainfall&region=England&start_year=2000&end_year=2020&period_type=annual
```

### Observations for a year

`GET /api/weather/year/<year>/`

Example:

```http
GET /api/weather/year/2020/
```

The endpoint can also receive the supported observation filters where applicable.

### Summary statistics

`GET /api/weather/summary/`

Supported filters: `year`, `start_year`, `end_year`, `parameter`, `region`, `period_type`.

Returns filtered record count, average, minimum and maximum.

Example:

```http
GET /api/weather/summary/?parameter=Rainfall&region=England&start_year=2000&end_year=2020&period_type=annual
```

### Metadata

`GET /api/weather/metadata/`

Returns available parameters, regions, parameter-region combinations, measurement units, record counts and year ranges based on the configured weather database.

## AI Climate Assistant API

### Chat

`POST /api/assistant/chat/`

Accepts a JSON request and returns an AI-generated answer grounded in retrieved project knowledge and, when needed, database-backed climate tools.

Request:

```json
{
  "question": "Explain the five climate parameters and their measurement units."
}
```

Constraints:

- HTTP method: POST
- Content type: `application/json`
- `question` is required and must not be empty.
- Maximum question length at the view layer: 2,000 characters.
- Django CSRF protection is enabled. Browser clients should send a valid CSRF token.

Example using curl (replace the CSRF cookie/token values with valid values from a session):

```bash
curl -X POST "http://127.0.0.1:8000/api/assistant/chat/" \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: <csrf-token>" \
  -b "csrftoken=<csrf-cookie>" \
  -d '{"question":"Explain the five climate parameters and their units."}'
```

Successful response shape:

```json
{
  "answer": "The platform supports ...",
  "sources": [
    {
      "title": "UK Climate Parameters and Definitions",
      "source_type": "met_office",
      "similarity": 0.78
    }
  ],
  "tool_calls": []
}
```

The source and similarity values above are illustrative response-shape examples, not fixed values.

For numerical questions, `tool_calls` may contain the function name and arguments used by Gemini. The response does not expose the internal database credentials or raw embedding vectors.

### Error responses

| Status | Meaning |
|---|---|
| 400 | Invalid JSON, missing question or question exceeds the configured length |
| 403 | CSRF validation failed |
| 405 | Request method is not POST |
| 500 | Retrieval, Gemini or another server-side operation failed |

A Gemini API 503 may be surfaced through the assistant's generic 500 response. Check server logs to distinguish temporary Gemini availability errors from database or application errors.

## Climate analytics functions available to Gemini

Gemini can request only the allowlisted functions in `weather_rag/services/gemini_tool_service.py`:

| Function | Purpose |
|---|---|
| `get_climate_summary` | Average, minimum, maximum, record count and year bounds |
| `compare_regions` | Regional average, minimum, maximum and record count |
| `get_historical_extremes` | Highest or lowest observations |
| `get_trend_series` | Chronological series for trend analysis (maximum 200 returned observations) |

Supported parameters: `Rainfall`, `Sunshine`, `Tmax`, `Tmin`, `Tmean`.

Supported regions: `UK`, `England`, `Scotland`, `Wales`.

Supported period types: `annual`, `monthly`, `seasonal`.

The climate functions validate parameters, regions, year bounds and period codes before querying the default weather database.
