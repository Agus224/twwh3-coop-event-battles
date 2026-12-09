# Native compatibility update: 1.2.2 / game 9.0.6

Target: Windows Steam build **27229048**, executable SHA-256
`1cc5f0d28af854586e1c66322954bab63b3ce08c3c3cf4121772cbe5a23c4b1e`.

Reference: saved 9.0.5 build 26403568, executable SHA-256
`d2a8a58288bf8bd86768f21ff6be036cebb1916f9c312999c60afc1abe13789f`.

## Scope

- Relocated the 18 native signature entries in `generate_profile.py`; regenerated the exact executable profile and header.
- Updated the adapter's campaign UI global, battle-results listener vtable and handler guards. All three remain checked before native calls are enabled.
- Kept the SHA-256, PE metadata, entry-signature and UI-layout checks. Unsupported executables remain rejected.
- Added `test_profile.py` to check the exact executable, all 18 entry signatures, RIP-relative global resolution and the listener's actual function pointer. The build runs these checks before DLL validation.
- Bumped the immutable release number from 1.2.1 to 1.2.2. No changes to gameplay, network protocol, army selection, settings, costs or battle results handling.

## Static comparison

Each direct native entry's containing function matched the reference instruction sequence after masking relative call/jump destinations and RIP-relative displacements. The instruction operands used for structure fields were preserved. The campaign UI store is an instruction inside its containing function, not its entry point; its intra-function offset was retained.

The release allocator wrapper had two equivalent normalized matches. The selected wrapper is corroborated by the existing engine call sites; both candidates call the same underlying release function and read the same callback slot.

An independent disassembly review also checked internal branch topology: 216 internal relative branches across the profiled functions and results handler retained their instruction-relative destinations. The ten bound Lua exports retained their normalized instruction sequences and internal branches. In particular, `lua_pushnumber` still reads a float argument from `xmm1`, and `lua_tonumber` still returns a float in `xmm0`.

The new campaign UI global is RVA `0x3f69f70`; the listener vtable is RVA `0x3a393b8`, with its second pointer referring to handler RVA `0x1d17f98`. These relationships were checked against the PE file, independently of the adapter definitions.

The installed 9.0.6 multiplayer blocker layout, after applying the mod's two existing conditions, is byte-identical to the previous mod layout. The battle library regression checks were run against the library extracted from the current 9.0.6 `data_script.pack`. Game files and extracted game libraries are not included in the source upload.

## Verification and limits

- 451 simulated native-core checks, zero failures.
- 53 Lua 5.1 companion tests, zero failures/errors.
- 13 DLL validation checks, including rejection outside the game and of a null Lua state.
- Four full executable-profile checks, passing after initially failing against the old profile.
- Three battle-library regressions against the current game library, passing.
- Embedded DLL extraction is byte-identical; unchanged files are not rewritten and mismatched payload versions are rejected.
- Release guards reject changed packaged content with an existing version and reject a stale native binary after a source change.
- A fresh rebuild from the GitHub upload archive, using locally supplied game-owned layout/library inputs, reproduced the exact DLL and pack bytes with the same toolchain.

These are offline checks. They do not establish live campaign loading, player control, reinforcement entry, casualties/XP or three-player synchronization on 9.0.6. Live co-op verification remains pending. The Gotrek & Felix unlock battle limitation remains.

This update was prepared without replacing the installed DLL, adding a playing copy in `data`, editing saves, publishing Workshop content or pushing to GitHub.
