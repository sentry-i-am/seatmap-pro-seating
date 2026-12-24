# Seatmap Pro seating for pretix and eventyay

This plugin lets buyers pick seats on a [Seatmap Pro](https://seatmap.pro) venue map in pretix or eventyay.
Prices, reservations, the cart, and orders stay in your ticketing system. Seatmap Pro supplies the venue
drawing and the map the buyer clicks on.

The Seatmap Pro knowledge base has a step-by-step guide for each system:

- [Connect Seatmap Pro to pretix](https://seatmap.pro/knowledge-base/ticketing-plugins/pretix/)
- [Connect Seatmap Pro to eventyay](https://seatmap.pro/knowledge-base/ticketing-plugins/eventyay/)

**Status:** early version. GitHub Actions runs the tests on every push and every Monday against pretix
2026.9.0, the latest pretix release, and the current eventyay `dev` branch. We also checked it by hand in a
browser: a full purchase with three seats on pretix 2026.10.0, and seat selection on eventyay.

## What you need

- You have a Seatmap Pro account. Its settings give you an organization token and a public key.
- The venue is drawn in the Seatmap Pro editor, and an event on that venue is published.
- You can install Python packages on your pretix or eventyay server.

## Install

Install the package into the Python environment of your pretix or eventyay server. Then run the host's
database migrations and collect the static files. The static files include the plugin's `frame.js`, and the
buyer's seat map stays empty without it.

On pretix:

```bash
pip install seatmap-pro-seating
python -m pretix migrate
python -m pretix rebuild
```

On eventyay, the `app` directory holds a virtual environment that `uv` manages. Run these commands there:

```bash
. .venv/bin/activate
uv pip install seatmap-pro-seating
python manage.py migrate
python manage.py collectstatic --noinput
```

On eventyay, `uv sync` removes packages that are not in the eventyay lock file, including this plugin. After
you update eventyay with `uv sync`, run `uv pip install seatmap-pro-seating` again, or run `uv sync --inexact`
instead.

Restart the web and worker processes. Then enable **Seatmap Pro** in the plugin list of your event.

If you run pretix or eventyay from a Docker image, the image collects static files at build time. Build
your own image on top of the official one that installs the plugin, then rebuilds the static files. On the
pretix image, that step is `cd /pretix/src && make production`.

## Set up an event

1. In the event settings, open **Seatmap Pro**.
2. Fill in the organization token and the public key. Add the ID of the Seatmap Pro event, then select
   **Load venue**.
3. Each Seatmap Pro pricing zone appears as a seat category. Choose the product sold for each one and
   select **Save seating plan**.

The plugin stores the plan in the system's own seating model, one seat per Seatmap Pro seat. A seat keeps
its ID when you edit the venue in Seatmap Pro and load it again. The host refuses the new plan if it
removes a seat that is already sold.

## What the buyer sees

The host shows the seat map on the event front page, on the voucher page, and in the separate window for
choosing seats. There the plugin loads the Seatmap Pro renderer and shows the venue. Only seats that are
free in your ticketing system can be selected, and they show the price of the mapped product. The selected seats
go to the cart through the standard seat fields, so availability checks, quotas, and checkout work as usual.

![The pretix event page with the Seatmap Pro map zoomed in to one section. Three seats in row 20 carry a check mark, and the line under the map reads "Selected seats: 3, total €60.00".](https://raw.githubusercontent.com/sentry-i-am/seatmap-pro-seating/main/docs/images/pretix-seat-map-selection.webp)

![The pretix cart with three Seat products for row 20, seats 38, 39, and 40, at €20.00 each and €60.00 in total.](https://raw.githubusercontent.com/sentry-i-am/seatmap-pro-seating/main/docs/images/pretix-cart-with-seats.webp)

Both screenshots come from pretix 2026.10.0 with this plugin.

The organization token stays on your server. The browser receives only the public key and the event ID.

## Privacy and security notes

- The renderer is the published npm package `@seatmap.pro/renderer`, version 1.75.0. The page loads it
  from `cdn.jsdelivr.net`.
- The renderer reads the venue from the Seatmap Pro public API.
- The renderer sends usage statistics to `stat.seatmap.pro`: map interactions such as clicks on seats and
  the address of the page that shows the map. On the voucher page, that address contains the voucher code.
  The plugin gives the renderer no buyer data such as a name, an email address, or an order. The plugin
  cannot turn the statistics off, so list them in your privacy statement.
- The plugin stores no personal data of buyers. It keeps the connection settings and the seating plan, so
  it needs no data shredder.
- On pages that show the map, the plugin adds these hosts to the Content Security Policy and allows images
  over `https:` for the venue background.
- The plugin writes connection changes and loaded plans to the event log. The organization token is never
  written to the log.
- The server sends the organization token only to `booking.seatmap.pro` over HTTPS and does not follow
  redirects. If you run Seatmap Pro on premise, the server administrator lists its Booking API host in the
  `SEATMAP_PRO_ALLOWED_API_HOSTS` environment variable, for example
  `SEATMAP_PRO_ALLOWED_API_HOSTS=seatmap.example.com`. Organizers can choose only from these hosts.

## Limitations

- Event series are not supported.
- Products with variations cannot be mapped to a pricing zone.
- Standing areas from Seatmap Pro are not imported.
- The price on the map is the product's default price. Vouchers apply in the cart.
- The plugin's own texts are in English and German.

## Quality checklist

The table goes through the [quality checklist that pretix publishes for plugins](https://docs.pretix.eu/dev/development/api/quality.html).
Items marked "Not applicable" cover features the plugin does not have, such as payment providers.

| Item | Status |
|---|---|
| A1. Clear license | Done. Apache License 2.0 in `LICENSE` and in the package metadata. |
| A2. Name, description, and author in the metadata | Done. `PretixPluginMeta` and `pyproject.toml`. |
| A3. Version scheme and compatibility with the latest pretix | Done. Semantic versions. `__version__` comes from the package metadata. CI tests the oldest pretix that `compatibility` allows (2026.9.0) and the latest release every Monday. |
| A4. Packaged with standard Python tools | Done. `pyproject.toml` with setuptools, published to PyPI from GitHub Actions. |
| A5. External dependencies declared | Done. `requests` is the only dependency outside pretix. |
| A6. Contact address for security issues | Done. See [Security](#security). |
| B1. Signal receivers use a `dispatch_uid` with the plugin name | Done. Every receiver uses a `seatmap_pro_` prefix. |
| B2. Templates and static files in a directory named after the plugin | Done. `templates/seatmap_pro/` and `static/seatmap_pro/`. |
| B3. Settings keys prefixed with the plugin name | Done. Every key starts with `seatmap_pro_`. |
| B4. Session keys prefixed with the plugin name | Not applicable. The plugin stores nothing in the session. |
| B5. URLs that do not clash with other plugins or pretix | Done. The only URL is `/control/event/<organizer>/<event>/seatmap-pro/`. |
| C1. Important actions logged with a readable text | Done. Connection changes and loaded plans go to the event log. The organization token is never logged. |
| C2. Views check permissions | Done. The settings view needs the event settings permission and an enabled plugin. Tests check both. |
| C3. Customer data kept in the cart session system | Done. Selected seats go to the cart through the standard seat fields. |
| C4. Payment provider rules | Not applicable. |
| D1. Only necessary personal data stored | Done. The plugin stores no personal data. |
| D2. Data shredder for stored personal data | Not applicable. There is no personal data to remove. |
| E1. User-facing strings translatable | Done. Python code and templates use gettext. English and German are included. |
| E2. No hardcoded languages, time zones, or date formats | Done. Prices on the map use the event currency and the page language. |
| E3. Translations compiled on installation | Done. The package build compiles the `.po` files to `.mo` files. CI checks that the wheel contains them. |
| F1. Copy-data signals for own models and settings | Not applicable. The plugin has no models. pretix copies the event settings, the seating plan, and the seat category mappings when it copies an event. |
| F2. Payment provider functionality | Not applicable. |
| F3. Checkout steps tested with the pretix widget | Not applicable. The plugin adds no checkout step. The widget opens the host's own seat selection window, which shows the map. |
| G1. isort and flake8 | Done. CI runs both. |
| G2. Unit tests for business logic | Done. `tests/test_layout.py` and `tests/test_security.py`. |
| G3. Functional tests for the interface | Done. `tests/host/test_host_flow.py` covers settings, import, seat map, and cart. |
| G4. Tests for permission checks | Done. `test_settings_need_permission` and `test_settings_need_enabled_plugin`. |
| G5. Continuous integration for tests and style | Done. GitHub Actions on every push and every Monday. |
| H1, H2. Specific to pretix.eu | Not applicable until pretix.eu hosts the plugin. The privacy notes above list what a privacy statement needs. |

## Security

Report security issues to hello@seatmap.pro and do not open a public issue for them.

## Development

```bash
pip install -e .
pytest tests/test_layout.py
```

`tests/host/test_host_flow.py` runs the full flow inside a host: settings, import, seat map, cart, and
permission checks. Set `SEATING_PLAN_SCHEMA` to the host's `seating-plan.schema.json` to check the
generated plan against it.

To run the tests on pretix, install pretix and the test packages next to the plugin:

```bash
pip install pretix -e . pytest pytest-django beautifulsoup4 jsonschema
pytest tests --ds=pretix.testutils.settings
```

eventyay runs its tests on PostgreSQL. Set up the eventyay `dev` branch as its README describes, then
copy the plugin tests into the eventyay test suite and run them from the `app` directory:

```bash
uv sync --group test
uv pip install -e /path/to/seatmap-pro-seating beautifulsoup4 jsonschema
mkdir tests/tickets/seatmap_pro
touch tests/tickets/seatmap_pro/__init__.py
cp /path/to/seatmap-pro-seating/tests/test_*.py /path/to/seatmap-pro-seating/tests/host/test_host_flow.py tests/tickets/seatmap_pro/
.venv/bin/python -m pytest tests/tickets/seatmap_pro
```

Outside CI, eventyay creates the test database without migrations. If that fails with an error about
`gin_trgm_ops`, run `CREATE EXTENSION pg_trgm;` in the `template1` database of your PostgreSQL server.

The `eventyay` job in `.github/workflows/tests.yml` runs the same steps on the current eventyay `dev`.

## License

The plugin is licensed under the Apache License 2.0. The Seatmap Pro renderer and services are covered by
the [Seatmap Pro terms of service](https://seatmap.pro/tos/).
