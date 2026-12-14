# Mobile

Follow navigation, state restoration and offline API conventions. Cancel stale requests and use platform credential storage. Verify safe areas, rotation, text scaling, screen reader navigation and permissions. Profile startup, frames and memory on target hardware.

- React Native / Expo — respect native bridge and managed configuration boundaries. Run declared Jest tests, use the installed Expo CLI for expo start when applicable, and check lifecycle on Android and iOS with adb or Xcode.
- Flutter — preserve widget keys, dispose controllers and use existing state providers. Run flutter analyze and flutter test <file>. Inspect rebuilds in DevTools.
- Check background/resume, deep links and loss of connectivity separately on supported platforms.
