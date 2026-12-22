# Live Test Instructions

The default test suite does not call Aspose Cloud.

```powershell
python -m pytest -q
```

Live tests are marked with `@pytest.mark.live` and are opt-in. They require:

- `ASPOSE_CLIENT_ID`
- `ASPOSE_CLIENT_SECRET`
- `ASPOSE_RUN_LIVE_TESTS=1`
- `ASPOSE_STORAGE_NAME`, if your account requires a named storage

In GitHub Actions, run the **Live Aspose.PDF Cloud tests** workflow manually.
Store `ASPOSE_CLIENT_ID` and `ASPOSE_CLIENT_SECRET` as secrets in the protected
`live-tests` environment. Optional Aspose settings may be stored there as
secrets with their matching environment-variable names.

Run live smoke tests:

```powershell
$env:ASPOSE_CLIENT_ID = "your-client-id"
$env:ASPOSE_CLIENT_SECRET = "your-client-secret"
$env:ASPOSE_STORAGE_NAME = "your-storage-name"
$env:ASPOSE_RUN_LIVE_TESTS = "1"
python -m pytest -q -m live
```

The live tests cover:

- storage listing, upload, and download
- merge, split, and conversion to PDF/A, Word, Excel, and PowerPoint
- text, table, image, and attachment extraction
- encrypting, decrypting, and changing passwords
- listing and filling form fields

They generate their own small PDFs and read the results back with pypdf, which
the `dev` extra installs. Each run makes many API calls, which may count against
your Aspose quota.

Every PDF test works in its own folder under `aspose-pdf-cloud-cli-live/` and
deletes it afterwards. If a folder can't be deleted, pytest shows a warning that
names it. Check that prefix in your Aspose storage after an interrupted run.

To run all tests including live tests:

```powershell
$env:ASPOSE_RUN_LIVE_TESTS = "1"
python -m pytest -q
```

Do not enable live tests in public pull requests unless the CI environment
is explicitly configured with safe credentials.
