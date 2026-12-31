# Demo Script and Android Delivery

## Demo accounts

Demo passwords are not stored in source. Set `DEMO_PASSWORD` in the ignored `backend/.env`, run the seed script, and share the password only privately.

| Role | Email |
|---|---|
| Citizen | `citizen1@example.com` |
| Officer | `officer@example.com` |
| Department Staff | `staff@example.com` |
| Admin | `admin@example.com` |

All data and locations are fictional academic sample data.

## In-person demo

1. Start MySQL.
2. Start the backend on `0.0.0.0:8000`.
3. Confirm `GET /api/v1/health` reports `database_connected: true`.
4. Start Expo and open it in Expo Go SDK 58 on the phone.
5. Log in as the citizen and show a sample ward and report form.
6. Submit a report and show the reference code and status timeline.
7. Log in as the officer and show the queue, duplicate suggestions and priority.
8. Assign a department and staff member.
9. Log in as staff, open the assigned task, upload proof and resolve it.
10. Return to the citizen or officer flow and show the resolved/closed state.
11. Open the officer dashboard and hotspot map.
12. Log in as admin and show deactivation rather than deletion.

For a mock-only presentation, set `EXPO_PUBLIC_USE_MOCKS=true`. For real API calls, set it to `false` and use the laptop LAN IP.

## Android APK with EAS

EAS builds require an Expo account and network access.

```powershell
Set-Location "C:\Users\Dell\Desktop\Civic Issue Mobile App\mobile"
npm install -g eas-cli
eas login
eas build:configure
eas build -p android --profile preview
```

Before the build:

1. Set `EXPO_PUBLIC_API_URL` to a public HTTPS API URL or a reachable development URL.
2. Set `EXPO_PUBLIC_USE_MOCKS=false`.
3. Configure a Google Maps API key if Android map tiles/screens are enabled.
4. Add the API key to the EAS project environment or build profile according to the current Expo/EAS documentation.
5. Restrict the key to the Android package and required Google Maps APIs.

The key must not be placed in tracked source or committed `.env` files.

## Known limitations

- Remote push notifications do not work in Expo Go.
- An APK needs a reachable deployed backend or a local/LAN setup that the APK can access.
- The prototype uses fictional sample data, not a live municipal service.
- Algorithm predictions are advisory and may be wrong.
- Real Android build/package names and Google Maps configuration must be set before distribution.
- Expo Go SDK and project SDK versions must match.
