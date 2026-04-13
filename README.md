# RiskOps Console

RiskOps Console is a lightweight risk management platform prototype built as a
single-page web application. It provides an executive dashboard, a risk
register, an incident log, and a controls library without requiring any build
step or external dependencies.

## Features

- Portfolio KPI dashboard with overdue action tracking
- 5x5 likelihood / impact heatmap
- Risk register with search and status/category filters
- Incident logging with optional linkage to a risk
- Control library with review scheduling and effectiveness tracking
- Local browser storage for persisted demo data
- JSON export for snapshots and reporting handoff

## Run locally

Because the app is fully static, you can run it with any simple web server.

### Python

```bash
python3 -m http.server 4173
```

Then open `http://localhost:4173`.

## Project files

- `index.html` - application shell and platform layout
- `styles.css` - responsive UI styling
- `app.js` - state management, rendering, and interactions

## Notes

- Demo records are seeded automatically on first load.
- User changes are stored in `localStorage`.
- Use the **Reset demo data** button to restore the seeded dataset.
