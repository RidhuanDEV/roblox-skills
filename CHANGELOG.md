# Changelog

## Unreleased

### Added

- Four pilot skills for Game Design, Art Assets, Game Feel, and QA and LiveOps.
- Project-aware routing for the exact place, prior phase gates, and overlapping Studio and Rojo writer scopes.
- A read-only capability doctor for local applications and configured Codex MCP allowlists.
- Installer rehearsals in temporary profiles and a GitHub Actions matrix for Ubuntu, Windows, and macOS ARM64.

### Changed

- Roblox engineering now covers required and optional instances that replicate after their parent and applies the current power state after binding.
- QA guidance records the owner decision and reported playtest against the tested build and keeps device evidence explicit.
- Installers accept `GAMEDEV_PROFILE_ROOT` for isolated verification. See the [installation and rollback instructions](README.md#install).

### Verification

- Eight expansion-skill scenarios and two pilot regressions were scored locally. [Expansion evaluation](docs/F4D-EXPANSION-EVALUATION.md) · [Pilot regressions](docs/F9-PILOT-EVALUATION.md)
- Local Studio MCP source exchange and rollback and Blender MCP object rollback passed in disposable sandboxes. Native Studio Script Sync and live Rojo sync still await verification. [Integration evidence](docs/F5-TOOL-INTEGRATION.md)
