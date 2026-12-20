# Weekly Rewards — Android project

A local, manual tracker for Google Play Points weekly rewards.

## Features
- Add, rename, and delete account aliases.
- Record a reward amount after confirming it in Google Play.
- Update the points balance manually.
- Keep a small local history of recorded rewards.
- Store data in the app's private storage.

## Security and platform notes
- The app does not collect or store Google cookies, passwords, or session tokens.
- It does not send requests to undocumented Google endpoints or claim rewards automatically.
- Reward and balance values are manual records entered by the user; the app does not verify them with Google.

## Build on GitHub Actions
1. Upload the contents of this ZIP to the root of `yacine453/Weekly-Rewards`.
2. Keep `.github/workflows/build-android.yml` in that exact path.
3. Open **Actions** and run **Build Weekly Rewards APK**.
4. Download the `weekly-rewards-apk` artifact from the completed run.
