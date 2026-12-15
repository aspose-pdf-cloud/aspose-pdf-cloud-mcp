# Codex plugin rollout

See [the upgrade plan](docs/codex-plugin-plan.md).

- [x] Add the plugin manifests and repo marketplace.
- [x] Bundle the skill and enforce parity with the Python package.
- [x] Document installation, migration, troubleshooting, and removal.
- [x] Run manifest, MCP smoke, Python test, and distribution checks.
- [x] Confirm marketplace installation, skill discovery, tool calls, and
  uninstall in isolated Windows Codex CLI and app server 0.167.0 with Python
  3.14.6 and the `1.1.1.dev3+gaf67638ea.d20261211` development wheel.
- [x] Verify a local marketplace reinstall refreshes the cached plugin files.
- [ ] Verify the Plugins Directory picker and launch environment in a clean
  Codex desktop profile. Record the desktop build and confirm credential
  forwarding, missing-executable diagnostics, and restart behavior.

The non-live suite passed with 107 tests and 86% coverage. Wheel and source
distribution checks passed. Full-repo Ruff and mypy still report existing
issues. Dependency auditing stopped when pip could not provision its audit
environment.

Public submission and live Aspose tests require separate authorization.
