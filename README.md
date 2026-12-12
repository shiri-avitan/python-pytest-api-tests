# Python + pytest API Tests

[![API Tests](https://github.com/shiri-avitan/python-pytest-api-tests/actions/workflows/api-tests.yml/badge.svg)](https://github.com/shiri-avitan/python-pytest-api-tests/actions/workflows/api-tests.yml)

A REST API test framework in **Python** with **pytest**, **requests** and **pydantic**. It tests [Restful-Booker](https://restful-booker.herokuapp.com/apidoc/index.html), a public hotel-booking API made for practicing API testing.

The suite runs in **GitHub Actions** on every push and once a day. While writing it I found **5 bugs** in the API. They're kept as tests that are marked as expected failures (see below).

| Area | What's covered | Tests |
|---|---|---|
| **Health & auth** | Health check with response time, valid token, 4 invalid login cases | 6 |
| **CRUD** | Create, read, full update (PUT), partial update (PATCH), delete, and update/delete without a token (403) | 8 |
| **Search** | List IDs, filter by name, filter with no match, 404 for missing IDs | 6 |
| **Validation** | Edge cases that must be accepted: zero price, Hebrew name, apostrophes, 100-character name, optional fields | 7 |
| **Known bugs** | 5 tests that assert the correct behavior and are marked `xfail` | 5 |

**Total: 32 tests: 27 pass and 5 are expected failures (known bugs).**

---

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt

pytest                          # all tests
pytest -m smoke                 # only the fast health checks
pytest -m "crud and not bug"    # choose tests by marker
pytest --html=reports/report.html --self-contained-html   # with an HTML report
```

On Windows, if PowerShell blocks `activate` ("running scripts is disabled on this system"), skip it and run the virtual environment's Python directly:

```powershell
.venv\Scripts\python -m pytest
```

To run against another environment: `BASE_URL=https://my-staging-url pytest`

---

## How the framework is built

```
api/
  client.py      # BookingClient: one method per endpoint. Tests never build URLs or headers.
  models.py      # pydantic models: validate a whole response (fields, types, dates) in one line
  data.py        # build_booking(): valid test data with a unique name on every call
tests/
  conftest.py    # fixtures: clients, auth token, a booking created before a test and deleted after it
  test_*.py      # the tests, grouped by area
pytest.ini       # markers, settings, and xfail_strict
```

- **API client layer.** Like Page Object Model, but for an API: if an endpoint or header changes, the fix is in one file.
- **Fixtures with cleanup.** `created_booking` creates a booking before a test and deletes it afterwards, even if the test fails. Every test that creates data cleans up after itself, because the API is shared with other people.
- **Session-scoped auth.** The token is requested once per run and shared by all tests.
- **Schema validation with pydantic.** `Booking.model_validate(response.json())` checks every field, type and date, and rejects unexpected fields.
- **Data-driven tests with `@pytest.mark.parametrize`.** One test function runs many cases, each with a readable name in the report.
- **Read-after-write checks.** After create, update or patch, the test reads the booking again to prove the change was saved, not only echoed back.
- **Markers** (`smoke`, `auth`, `crud`, `search`, `validation`, `bug`) to run a subset of the tests.
- **Retries for a slow host.** The client retries GET requests on 502/503/504, because the demo API runs on Heroku and can be slow to wake up.

---

## Bugs found

These tests assert what the API *should* do and are marked `@pytest.mark.xfail`, so they don't break the run. `xfail_strict = true` in `pytest.ini` means that if a bug is ever fixed, the test passes, the run fails, and I know to move the test into the main suite.

| ID | Request | Expected | Actual | Severity |
|---|---|---|---|---|
| BUG-001 | `POST /auth` with a wrong password | 401 Unauthorized | **200 OK** with `"reason": "Bad credentials"` | Medium |
| BUG-002 | `DELETE /booking/{id}` (success) | 200 OK or 204 No Content | **201 Created** | Low |
| BUG-003 | `POST /booking` with missing required fields | 400 Bad Request | **500** Internal Server Error | High: the server crashes on bad input |
| BUG-004 | `POST /booking` with `totalprice: -50` | 400 Bad Request | **200 OK**, booking saved | High: invalid business data is stored |
| BUG-005 | `POST /booking` with checkout before checkin | 400 Bad Request | **200 OK**, booking saved | High: invalid business data is stored |

---

## Tech stack

Python 3.12 · pytest · requests · pydantic · pytest-html · GitHub Actions

Built by **Shiri Avitan**, Senior QA Engineer.
