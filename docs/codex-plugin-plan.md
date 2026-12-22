# Codex plugin upgrade plan

This is the original plan for the plugin, which shipped in 1.2.0. It describes
the repository as it was before that release.

Package Aspose.PDF Cloud as an installable Codex plugin that bundles its agent
skill and launches the existing local MCP server. Start with a repo marketplace
for Codex desktop and verify Codex CLI support during the pilot. Treat the
plugin as an additive change after the existing `v1.1.0` tag.

The pilot uses the Codex compatibility manifests to keep the environment
allowlist and timeouts in the plugin configuration. The portable stdio schema
lacks these fields. See [the rollout TODO](../TODO.md) for verification status.

## What the repository already provides

| Area | Current implementation | Plugin impact |
| --- | --- | --- |
| PDF and storage operations | Domain modules expose the shared API through `operations.py`. | Reuse the existing operations and SDK client. |
| CLI and MCP | `cli.py` exposes both console aliases. `mcp_server.py` declares 15 tools and `mcp_adapter.py` formats responses. | Launch the same stdio server with `apdf mcp serve`. Preserve names, arguments, responses, and error codes. |
| Skill | The Python package ships the skill, references, and agent metadata under `src/aspose_pdf_cloud_mcp/resources/skills/`. | Bundle the same files in the plugin. The bundled skill's operation list currently omits the three attachment tools. |
| Installation | PyPI supplies the Python runtime package. Codex currently uses a manual MCP TOML entry and a separate skill installation command. | The plugin supplies MCP registration and skill discovery. Users install the Python package as a documented prerequisite for the pilot. |
| Credentials | `config.py` prefers environment variables and defaults to reading `.env` relative to the process working directory. | Verify what the Codex process passes through and where the server starts. Use environment-based setup for the plugin pilot. |
| Releases | Git tags drive the Python version through setuptools-scm. CI checks unit coverage and distributions. | Add plugin validation alongside these checks and keep the Python release workflow intact. |

## Implementation sequence

1. **Scaffold the Codex plugin.** Add `plugins/aspose-pdf-cloud/.codex-plugin/plugin.json`
   and `.mcp.json` for a stdio server named
   `aspose_pdf_cloud` with command `apdf` and arguments `mcp serve`. Add a
   repo-scoped `.agents/plugins/marketplace.json` with a local entry pointing
   to `./plugins/aspose-pdf-cloud`. Offer installation through the marketplace
   picker. [OpenAI packaging and marketplace guide](https://developers.openai.com/plugins/build/plugins) · [Portable MCP schema](https://agent-plugins.org/schemas/1.0.0/mcp.schema.json)

2. **Prove runtime startup and configuration.** Install the matching Python
   package from the checkout for development. Test launch with a clean Codex
   profile, including Windows desktop startup without a preactivated virtual
   environment. Verify executable lookup, handling of paths with spaces,
   environment forwarding for the two required Aspose credentials and three
   optional settings, the working directory, local input and output paths, and
   timeouts for long operations. The manual TOML example uses `env_vars` and
   explicit timeouts. Verify equivalent behavior using fields the plugin host
   supports. Document installation into an environment visible to Codex and
   how to restart the host after changing its environment. If bare `apdf`
   discovery is unreliable, select and test an explicit launcher before wider
   rollout. Keep credentials in the user environment and preserve sanitized
   diagnostics.

3. **Bundle the skill from one source.** Keep the existing Python resource
   directory canonical. Add a small sync script that copies it into
   `plugins/aspose-pdf-cloud/skills/aspose-pdf-cloud-mcp/`. Commit the generated
   copy so marketplace installs contain all references, and make CI detect
   drift. Update the source skill and applicable references with attachment
   workflows, plugin setup, and the existing CLI fallback. Preserve the
   standalone skill installer for Codex and Claude Code.

4. **Document install, migration, and removal.** Update `README.md`,
   `docs/mcp-config.md`, `docs/agent-skill.md`, and the bundled setup
   references. List Python and Aspose prerequisites, marketplace installation,
   and a first-run check. For users switching from manual Codex setup, explain
   how to disable the manual server and standalone skill if both copies appear,
   and how to restore that configuration after disabling the plugin. Record
   the feature under `Unreleased`.

5. **Validate and pilot.** Check manifest wiring, marketplace source
   resolution, required packaged files, and skill parity in CI. Run the
   existing CLI/MCP contract and distribution tests and the full non-live
   suite with the 75% coverage floor. In a clean Codex desktop install, confirm
   skill discovery and MCP initialization, list the 15 tools, and invoke
   `list_pdfa_versions` as a credential-free check. Exercise missing-runtime
   and missing-credentials behavior, verify overwrite protection in mocked
   tests, and check that disabling the plugin removes its tools and skill from
   a new session. Repeat discovery and startup in the supported Codex CLI.
   Run any real Aspose smoke test only with explicit authorization.

6. **Keep public distribution a separate decision.** A repo marketplace is
   sufficient for the initial rollout. If public directory distribution is
   requested, OpenAI's desktop-only stdio route requires partner allowlisting
   and packaging the server and its dependencies. A hosted plugin would need a
   remotely reachable MCP service, authentication, tenant isolation, and a
   design for file transfer where existing tools accept local paths.
   [Desktop-only submission requirements](https://developers.openai.com/plugins/deploy/desktop-only) · [Public submission guide](https://developers.openai.com/plugins/deploy/submission)

## Completion criteria

A clean Codex desktop install discovers the plugin and its bundled skill,
launches the supported Python package, and exposes the existing MCP contract.
An install from the marketplace needs no manual MCP registration. Missing
prerequisites have reproducible troubleshooting steps. Existing CLI, manual
MCP, and standalone skill paths pass their checks. Before release, record the
tested Codex clients and Python package versions and verify that marketplace
updates deliver the intended plugin revision. Follow `docs/publishing.md` for
the Python release and keep the existing tag history.
