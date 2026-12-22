# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Encrypt and decrypt PDFs and change their passwords through the CLI and MCP
  server. The CLI reads passwords from hidden prompts or environment variables.
- List and fill PDF form fields through the CLI and MCP server.

### Security

- Redact PDF passwords from error messages and from the request URLs that
  urllib3 logs when it retries a connection.

## [1.3.0] - 2026-12-20

### Added

- Convert PDFs in Aspose storage to Word (DOCX), Excel (XLSX), or PowerPoint
  (PPTX) through the CLI and MCP server.

## [1.2.0] - 2026-12-15

### Added

- Repo-local Codex plugin for Aspose PDF Cloud with the bundled skill and the
  existing stdio MCP server.

### Fixed

- Preserve optional fields in the MCP response schema so the stdio server
  accepts both success and error envelopes.

## [1.1.0] - 2026-10-09

### Added

- List PDF embedded attachments and extract one or all to local files through
  equivalent CLI commands and MCP tools, with atomic writes and overwrite protection.
- Setuptools build configuration, Git-based versions, development dependencies,
  MIT license, and explicit bundled skill and typing data in distributions.
- GitHub CI for unit coverage, distribution validation, and installed wheel smoke tests.
- Tag-triggered PyPI trusted publishing, manual TestPyPI publishing, and a
  separate opt-in live-test workflow.
- Publishing setup and release instructions for maintainers.

### Changed

- Suppress SDK authentication stdout diagnostics to preserve CLI JSON and MCP stdio.
- Upgrade the server to the MCP Python SDK 2.x `MCPServer` API.
- Advertise the generated SCM package version in the MCP server identity.

## [1.0.0] - 2026-08-03

### Added

- MCP (Model Context Protocol) server for AI-powered PDF operations
- Agent skill installer for bundled `aspose-pdf-cloud-mcp` integration
- Support for extracting images from PDF pages with page range filtering
- Support for extracting tables as JSON with page range filtering
- Support for PDF/A version and type selection in conversion
- Comprehensive live smoke tests for Aspose Cloud operations
- Documentation for MCP configuration and agent integration
- Storage file download with local path support
- Storage folder listing and traversal
- PDF text extraction command
- PDF image listing command
- PDF merge operation with folder merge support
- PDF split operation with custom page range selection
- PDF to PDF/A conversion with version/type selection
- Configuration system with environment variable support
- Project documentation and examples
