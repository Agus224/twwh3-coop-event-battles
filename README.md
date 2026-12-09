# Co-op Event Battles — Total War: WARHAMMER III

[Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3824814352) · [Source code](https://github.com/Agus224/twwh3-coop-event-battles) · [Releases](https://github.com/Agus224/twwh3-coop-event-battles/releases)

**Version 1.2.2 · Game patch 9.0.6 · Mod build `02f57806`**

In co-op campaigns, an ally can bring their **real army** into a mission or event battle: lord, heroes, items and skills included. Each player controls their own army, and the game applies casualties and experience. In mission battles, the reinforcing army returns to its original campaign position afterwards.

Normal campaign battles are also supported as an optional setting, including attacks, defenses and settlement battles. Each player chooses when to offer their armies as reinforcements from the mod's campaign settings button:

- Normal battles are off by default; mission battles remain enabled.
- Allow reinforcements for an ally's attacks, defenses, or both.
- Optionally require at least 5, 10, 15 or 20 enemy units.
- Choose free, low, normal or high teleport cost. Gold cost depends on distance and applies only to normal battles; mission battles are free. Unaffordable armies are disabled in the picker.

The army picker has a scrollable list, unit previews below each general and taller selection buttons. Players can choose an army or decline, then use the game's pre-battle and results screens together. Mission battle autoresolve requires [Autoresolve Quest Battles](https://steamcommunity.com/sharedfiles/filedetails/?id=3837016491).

## Version 1.2.2 and testing status

This release updates the native bridge for the exact supported **9.0.6 executable**, while retaining the 1.2.1 picker and the 1.2.0 normal-battle settings, optional costs, three-player synchronization changes and resync handling.

Validation records supplied with this release cover static and offline checks. **Live co-op testing on 9.0.6 is still pending.** These checks do not establish that mission battles, normal battles, three-player synchronization or post-resync behavior work in a live campaign. The 1.2.1 picker was previously checked in single-player; the multiplayer changes introduced in 1.2.0 still require co-op testing.

**Known limitation:** do not reinforce the Gotrek & Felix unlock battle. Its map has no usable entry point for the allied army: the army appears as incoming reinforcements but never enters the battlefield.

## Installation and exact game-build requirement

Subscribe through the Workshop and enable the mod. Every player must use **version 1.2.2, build `02f57806`**, and restart the game after updating. The mod is intended for co-op campaigns and is inactive in ordinary single-player play.

The Workshop pack includes **`ceb_native_bridge.dll`** as an encoded Lua payload. On multiplayer campaign load, the script checks the payload version, writes or updates the DLL beside `Warhammer3.exe`, verifies the extracted bytes, and loads it with `package.loadlib`. No separate DLL installation is needed.

The DLL checks the exact executable SHA-256, PE image size and timestamp, and the function signatures recorded in [`native_bridge/native_profile.json`](native_bridge/native_profile.json). A game patch label alone is insufficient: an executable mismatch disables the native bridge. The profile in this release is the authoritative executable identity.

## What the native component does

Mission battle participants are created by internal game functions that campaign scripts cannot call directly. The bridge validates the selected army and calls those functions to add an allied participant, refresh the pending battle, open the ally's pre-battle and results screens, and rebuild the player chooser list.

The source uses the game's own functions rather than installing hooks or patching executable instructions. Memory access is guarded with `VirtualQuery` checks and structured exception handling. The native component does not inject into other processes or use network APIs. Its exported entry points are `luaopen_ceb_native_bridge`, `ceb_bridge_abi_version` and `ceb_bridge_host_supported`.

## Verify the release files

SHA-256 for version 1.2.2:

- `ceb_native_bridge.dll`: `f8372920a66cfbdbaa98d1667b2ac5c96264ad8df3c5fe0a22371f901e533c7c`
- `coop_event_battles.pack`: `3b67199acbd163914cda16646f452a38dcb35b8ff5c02c6a2492afe779dc13b7`

After loading a co-op campaign, compare the extracted DLL with the published hash:

```powershell
Get-FileHash "C:\Program Files (x86)\Steam\steamapps\common\Total War WARHAMMER III\ceb_native_bridge.dll" -Algorithm SHA256
```

The release's `native_build.json` records the compiled DLL hash and its source-input hash. `manifest.json` records the mod version, content build ID and pack hash. The repository includes the native and Lua source so the component can be inspected and rebuilt. Reproducing identical DLL bytes also requires the matching MSVC toolchain.

## Build from source

Requirements: Windows, Visual Studio 2022 Build Tools with C++, Python 3 with `pefile` and `lupa`, Node.js, and the supported game installation. Set `WH3_GAME_DIR` if the game is installed outside the default Steam location.

The full Creative Assembly blocker layout is not included in this source repository. Extract `ui/campaign ui/mp_pending_action_blocking_msg.twui.xml` from your own game's `data/ui3.pack`, for example with [RPFM](https://github.com/Frodo45127/rpfm), save the copy under `ui_src/`, and apply the mod's two-condition patch:

```bat
python tools\patch_blocker_layout.py ui_src\mp_pending_action_blocking_msg.twui.xml
cd native_bridge
compilar_y_validar.cmd
```

The root `coop_event_battles.lua` is the generator input template; the distributed campaign script is `native_bridge/campaign_bridge.lua`. The generator removes the template's legacy unit-loan implementation and substitutes the native implementation.

The build generates the Lua companion, compiles the DLL, runs the simulated-engine core tests, validates the binary against the supported executable, checks Lua and battle logic, builds the pack, and verifies the embedded DLL. Outputs are under `native_bridge/dist/`. Keep the playing installation on the Workshop; a local build does not need to be copied into `data`.

## Bug reports

Open a [GitHub issue](https://github.com/Agus224/twwh3-coop-event-battles/issues) and attach **`coop_event_battles_log.txt`** and **`coop_event_battles_native_log.txt`** from the game folder on **every player's PC**. Include the game patch, mod version/build ID, battle type, number of players and what happened. These logs are capped and reused between sessions.

## Rights

Unofficial mod, not affiliated with Creative Assembly or SEGA.

**All rights reserved.** You may play the mod and review the code. Modification, reuploading, code reuse or sale requires the author's permission.
