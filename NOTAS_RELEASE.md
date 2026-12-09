# Co-op Event Battles 1.2.2

For **Total War: WARHAMMER III patch 9.0.6**. Mod build: `02f57806`.

## Changes

- Updated the native bridge's executable profile for the supported 9.0.6 build. The bridge still requires an exact executable match and disables itself if the executable differs.
- Retains the 1.2.1 scrollable army picker, unit previews below each general and taller selection buttons.
- Retains optional normal-battle reinforcements, attack/defense settings, enemy-size filters and distance-based gold costs from 1.2.0. Mission battles remain free, and normal-battle reinforcements remain off by default.
- Retains the 1.2.0 synchronization changes for three-player campaigns and the handling that avoids reinviting players who already have an army in the battle after a resync.

## Validation and known limitation

The supplied validation records cover **static and offline checks**. **This 9.0.6 update has not been tested in a live co-op campaign.** Mission battles, normal battles, three-player synchronization and resync recovery still need in-game verification. The picker visuals were previously checked in single-player for 1.2.1; the multiplayer changes introduced in 1.2.0 still require co-op testing.

**Gotrek & Felix unlock battle:** do not add an allied army. That map has no usable allied reinforcement entry point, so the army is listed as incoming but never enters the field.

## Updating

All players must use **1.2.2 / `02f57806`** and restart the game after updating. The Workshop pack includes the native DLL; it is extracted beside `Warhammer3.exe` and loaded when a multiplayer campaign starts. A separate DLL download is unnecessary.

## Files and verification

- `coop_event_battles.pack` — Workshop pack, including the encoded DLL. SHA-256: `3b67199acbd163914cda16646f452a38dcb35b8ff5c02c6a2492afe779dc13b7`.
- `ceb_native_bridge.dll` — standalone copy for inspection and hash comparison. SHA-256: `f8372920a66cfbdbaa98d1667b2ac5c96264ad8df3c5fe0a22371f901e533c7c`.
- `manifest.json` — version, content build ID and packaged-file metadata.
- `native_build.json` — source-input hash and compiled DLL hash.
- `SHA256SUMS.txt` — release artifact hashes.

Source and build instructions: [GitHub repository](https://github.com/Agus224/twwh3-coop-event-battles). For reports, attach `coop_event_battles_log.txt` and `coop_event_battles_native_log.txt` from every player's game folder to a [GitHub issue](https://github.com/Agus224/twwh3-coop-event-battles/issues).
