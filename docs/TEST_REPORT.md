# Test Report

## Scope

The report describes automated checks available in the repository. A physical-phone Expo Go run must be recorded separately after the user tests the app on a real device.

## Automated results

### Phase 11 and current suite

- Backend: `23 passed`, `2` deprecation warnings
- Mobile TypeScript: `npx tsc --noEmit` passed
- Expo: `npx expo-doctor` passed `20/20` checks
- Backend health: HTTP 200 with `database_connected: true`
- Expo Metro startup: HTTP 200

### Priority evaluation

The Random Forest model was trained on 300 clearly fictional reports.

- Training: 240 rows
- Test: 60 rows
- Accuracy: 0.8500
- Weighted F1: 0.8564
- HIGH recall: 0.9000

See [EVALUATION.md](EVALUATION.md). These numbers describe synthetic mock data and must not be reported as real civic accuracy.

## Covered behaviors

- Authentication and role guards
- Database and seed row counts
- Citizen report creation, ownership and support
- Officer status/priority/assignment rules
- Staff tasks, proof photos and status updates
- Admin list/create/update and audit flows
- Duplicate text similarity and duplicate decisions
- Rule and Random Forest priority fallback
- DBSCAN cluster/noise behavior and dashboard role guard
- EXIF removal and JPG/PNG re-encoding
- Citizen → Officer → Staff → Officer/Closed end-to-end flow

## Test commands

```powershell
Set-Location "C:\Users\Dell\Desktop\Civic Issue Mobile App\backend"
.\.venv\Scripts\python.exe -m pytest -q

Set-Location "..\mobile"
npx tsc --noEmit
npx expo-doctor
```

## Known validation gaps

- UI must be manually tested on at least two real Android 10+ devices.
- Mobile network behavior must be tested with the laptop LAN IP.
- Real-world duplicate and hotspot thresholds require labelled real or approved partner data.
- Physical Expo Go submission/retry, permission-denied and offline states require manual evidence.
