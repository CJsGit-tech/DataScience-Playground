# Dashboard verification

From the course root:

```sh
python3 -m unittest discover -s application/dashboard/tests -v
```

Expect five passing tests:

- Three HTTP tests bind temporary localhost ports and mock database snapshots. They verify empty data and threshold delivery, sanitize database failures, serve the page, and reject POST requests.
- `test_script_element_ids_exist_in_page` checks that every element ID used by `dashboard.js` exists in `index.html`. A missing ID makes rendering fail, and the page then reports Unavailable.
- `test_invalid_device_id_is_rejected_before_querying` checks that an unsafe device ID raises `ValueError` before any SQL runs.

No Docker, database credentials or frontend packages are needed, but the environment must permit local sockets.

For the real flow, run the dashboard and publisher using the [dashboard guide](../README.md). Verify that sequence and receipt time advance, pause the publisher and observe Stale after the configured threshold, then resume and observe Live with the next sequence. Refresh and command-bar links must work without console errors. Stop and restart the dashboard to check Unavailable and automatic recovery without discarding last-known readings.

Check desktop and a 390px mobile viewport: no horizontal page overflow, readable chart labels, stacked table labels, keyboard-operable Refresh and navigation. The history region is scrollable and keyboard focusable. Empty-data and backend-error HTTP cases are automated; screen-reader compatibility is not yet manually audited.


For order UI verification, generate orders using the dashboard guide. Confirm that each order retains its own current state; cancelled and returned counts match the visible state window; gross completion and returned quantities are separate; the activity table shows the expected transitions. Expand an ID, refresh and confirm expansion/focus persists. Check the labeled mobile rows and full-ID wrapping without horizontal page overflow. The real API demonstration verifies both arrays stay bounded to 12 and include completed, cancelled and returned states.


View-routing checks: click Orders and confirm temperature panels are hidden; click Temperature and confirm all order/material panels are hidden. Click Materials and confirm both Temperature and Orders are hidden. Verify the page title/current link and Back navigation for all three views. Test Orders at 1280px and 390px, and Materials, including the movement table's route/quantity labels and full lot ID disclosure. The API demonstration includes cancellation releases and customer returns, with all new history arrays bounded to 12.

For quality gates, publish a failed order followed by a passing scoped retest. Confirm Held with zero completed quantity and no dispatch before recovery, then Completed with completion/dispatch after recovery. Temperature shows the associated order/lot, and legacy ungated states are labeled separately.


## Run-scoped BI integration checks

With the provisioned PostgreSQL service running, use:

```sh
python3 -m unittest discover -s application/dashboard/tests -p 'live_*.py' -v
```

Expect two passing tests. They use an isolated device, retain a previous faulty run, and then create a newer 75-order run. They verify that old-run events/tests are excluded, all 73 held orders are counted even though only 12 order rows are displayed, the oldest five holds remain visible, source history stays at 60 samples, and material totals cover all 120 movement events in that window rather than only the 12-row ledger. The empty-station check verifies explicit null/empty output. Cleanup removes only the unique test device. No ongoing publisher or container restart is needed.

The BI browser pass checks Temperature → Orders → Materials and Back, closed-by-default record disclosures, Refresh, threshold and hold warnings, recovery, connection errors with retained values, and empty data. Desktop (1440 × 1000) and mobile (390 × 844) layouts were checked; all three mobile views have no horizontal page overflow. Isolated HTTP fixtures supplied warning/error states without restarting the factory writer. Browser console and interaction checks passed; a full screen-reader or cross-browser audit remains outside this pass.

The instrument-sheet redesign was rechecked on 2026-12-08 in the in-app browser at 1440 × 1000 and 390 × 844, using its system dark scheme. Navigation, Back, Refresh, collapsed source records, thermal/hold flags, retained values on API errors, recovery and empty states passed. The last-reading/peak labels were checked against the stored run and a fixture with a new peak at the last reading. A fixture with six holds verified that another order's Pass does not remove the critical strip, hold count or hold queue.

The initial mobile Material flow render had internal overflow despite the page width remaining 390px. Its screenshot was returned to the same Opus session. The CSS fix adds shrinkable inner tracks, wrapping labels and two columns per row below 640px, preserving the shared volume scale. The corrected render was inspected again and has no label/bar overlap.

All 48 chapter checks passed after the redesign: 28 offline simulator checks, 13 live factory checks, five dashboard HTTP/source checks and two live snapshot checks. The subsequent mobile fix changed CSS only and was verified in the browser. Light scheme, forced colours, reduced-motion behavior and full screen-reader compatibility have source-level support but were not manually exercised in this pass. The live factory writer stayed stopped; fixtures ran on a separate temporary localhost server and were removed afterward.
