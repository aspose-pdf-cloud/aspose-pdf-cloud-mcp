"""Password and form field tools, run through the real SDK against a local server."""

import asyncio
import json
import logging
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

import pytest
from mcp import Client
from typer.testing import CliRunner

from aspose_pdf_cloud_mcp import _operation_core, cli, mcp_server
from aspose_pdf_cloud_mcp.config import AsposeConfig
from aspose_pdf_cloud_mcp.errors import sanitize_message

runner = CliRunner()

# Base64 of these values contains "+", "/", and "=", which need URL encoding.
USER = " usér>>? "
OWNER = "owner~~~pass?"
NEW_USER = "new-user-pass"
NEW_OWNER = "new-owner-pass"
ENCODED = {
    USER: "IHVzw6lyPj4/IA==",
    OWNER: "b3duZXJ+fn5wYXNzPw==",
    NEW_USER: "bmV3LXVzZXItcGFzcw==",
    NEW_OWNER: "bmV3LW93bmVyLXBhc3M=",
}
FIELDS = [
    {"Name": "Full Name", "Type": "Text", "Values": [""]},
    {"Name": "Agree", "Type": "Boolean", "Values": ["false"]},
    {
        "Name": "Colors",
        "Type": "List",
        "SelectedItems": [1],
        "Values": ["red", "green", "blue"],
    },
    {"Name": "Size", "Type": "List", "Values": ["Small", "Large"]},
    {"Name": "Shade", "Type": "List", "Values": ["light", "dark"]},
]
TYPED_FIELDS = {
    "radiobutton": {"FullName": "Size", "PageIndex": 1, "Selected": -1},
    "combobox": {
        "FullName": "Shade",
        "PageIndex": 1,
        "Selected": -1,
        "Editable": False,
        "SpellCheck": True,
    },
    "listbox": {"FullName": "Colors", "PageIndex": 1, "SelectedItems": [1]},
}


def assert_no_passwords(text):
    for plain, encoded in ENCODED.items():
        assert plain.strip() not in text
        assert encoded.rstrip("=") not in text
        assert encoded.replace("/", "%2F").replace("+", "%2B").rstrip("=") not in text


def use_base_url(monkeypatch, url):
    config = AsposeConfig("mock-id", "mock-secret", base_url=url, self_host=True)
    monkeypatch.setattr(_operation_core, "load_config", lambda: config)


@pytest.fixture
def cloud(monkeypatch):
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def respond(self):
            url = urlsplit(self.path)
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            requests.append(
                {
                    "call": f"{self.command} {url.path}",
                    "query": {k: v[0] for k, v in parse_qs(url.query).items()},
                    "body": json.loads(body) if body else None,
                }
            )
            payload = {"Code": 200, "Status": "OK"}
            if url.path.endswith("/fields"):
                payload["Fields"] = {"List": FIELDS}
            kind, _, field_name = url.path.partition("/fields/")[2].partition("/")
            if kind and field_name:
                payload["Field"] = TYPED_FIELDS[kind]
            elif kind:
                payload["Fields"] = {"List": [TYPED_FIELDS[kind]]}
            data = json.dumps(payload).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        do_GET = do_POST = do_PUT = respond

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    use_base_url(monkeypatch, f"http://127.0.0.1:{server.server_port}/v3.0")
    yield requests
    server.shutdown()
    server.server_close()
    thread.join()


def call_mcp(tool, arguments):
    async def call():
        async with Client(mcp_server.mcp) as client:
            return await client.call_tool(tool, arguments)

    return asyncio.run(call())


PASSWORD_CASES = [
    (
        "encrypt_pdf",
        ["encrypt", "a.pdf"],
        {"user_password": USER, "owner_password": OWNER},
        {"APDF_USER_PASSWORD": USER, "APDF_OWNER_PASSWORD": OWNER},
        "POST /v3.0/pdf/a.pdf/encrypt",
        {
            "userPassword": ENCODED[USER],
            "ownerPassword": ENCODED[OWNER],
            "cryptoAlgorithm": "AESx256",
        },
    ),
    (
        "decrypt_pdf",
        ["decrypt", "a.pdf"],
        {"password": USER},
        {"APDF_PASSWORD": USER},
        "POST /v3.0/pdf/a.pdf/decrypt",
        {"password": ENCODED[USER]},
    ),
    (
        "change_pdf_password",
        ["change-password", "a.pdf"],
        {
            "owner_password": OWNER,
            "new_user_password": NEW_USER,
            "new_owner_password": NEW_OWNER,
        },
        {
            "APDF_OWNER_PASSWORD": OWNER,
            "APDF_NEW_USER_PASSWORD": NEW_USER,
            "APDF_NEW_OWNER_PASSWORD": NEW_OWNER,
        },
        "POST /v3.0/pdf/a.pdf/changepassword",
        {
            "ownerPassword": ENCODED[OWNER],
            "newUserPassword": ENCODED[NEW_USER],
            "newOwnerPassword": ENCODED[NEW_OWNER],
        },
    ),
]


@pytest.mark.parametrize("tool,command,arguments,env,call,query", PASSWORD_CASES)
def test_password_tools_send_encoded_values_and_never_echo_them(
    cloud, caplog, tool, command, arguments, env, call, query
):
    caplog.set_level(logging.DEBUG)
    location = {"folder": "docs", "storage": "store"}
    cli_result = runner.invoke(
        cli.app,
        ["pdf", *command, "--folder", "docs", "--storage", "store", "--json"],
        env=env,
    )
    mcp_result = call_mcp(tool, {"name": "a.pdf", **arguments, **location})

    assert cli_result.exit_code == 0, cli_result.output
    assert mcp_result.structured_content["ok"] is True, mcp_result
    assert json.loads(cli_result.stdout) == mcp_result.structured_content["data"]
    expected = {"call": call, "query": {**query, **location}}
    assert [{k: r[k] for k in expected} for r in cloud] == [expected, expected]
    assert_no_passwords(cli_result.output + str(mcp_result) + caplog.text)


@pytest.mark.parametrize("tool,command,arguments,env,call,query", PASSWORD_CASES)
def test_failed_connections_do_not_log_passwords(
    monkeypatch, caplog, tool, command, arguments, env, call, query
):
    use_base_url(monkeypatch, "http://127.0.0.1:1/v3.0")

    cli_result = runner.invoke(cli.app, ["pdf", *command], env=env)
    mcp_result = call_mcp(tool, {"name": "a.pdf", **arguments})

    assert cli_result.exit_code == 1
    assert mcp_result.structured_content["error"]["code"] == "api_error"
    assert "Retrying" in caplog.text
    assert_no_passwords(cli_result.output + str(mcp_result) + caplog.text)


def test_invalid_mcp_arguments_do_not_echo_passwords(caplog):
    caplog.set_level(logging.DEBUG)
    result = call_mcp("encrypt_pdf", {"name": "a.pdf", "user_password": OWNER})

    assert result.is_error
    assert_no_passwords(str(result) + caplog.text)


def test_password_arguments_are_marked_secret_in_the_mcp_schema():
    async def schemas():
        async with Client(mcp_server.mcp) as client:
            listed = await client.list_tools()
            return {tool.name: tool.input_schema for tool in listed.tools}

    tools = asyncio.run(schemas())
    for tool in ("encrypt_pdf", "decrypt_pdf", "change_pdf_password"):
        for name, schema in tools[tool]["properties"].items():
            assert (schema.get("format") == "password") == ("password" in name)


def test_cli_prompts_without_echo_and_keeps_stdout_json(cloud):
    result = runner.invoke(
        cli.app,
        ["pdf", "encrypt", "a.pdf", "--json"],
        input=f"{NEW_USER}\n{NEW_USER}\n{NEW_OWNER}\n{NEW_OWNER}\n",
    )

    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)["algorithm"] == "AESx256"
    assert cloud[0]["query"]["userPassword"] == ENCODED[NEW_USER]
    assert_no_passwords(result.output)


@pytest.mark.parametrize(
    "arguments",
    [
        {"user_password": ""},
        {"owner_password": "a\x00b"},
        {"algorithm": "ROT13"},
        {"name": "a.txt"},
    ],
)
def test_encrypt_rejects_invalid_input_before_loading_credentials(
    monkeypatch, arguments
):
    monkeypatch.setattr(
        _operation_core, "load_config", lambda: pytest.fail("credentials were loaded")
    )
    valid = {"name": "a.pdf", "user_password": "u", "owner_password": "o"}
    response = mcp_server.encrypt_pdf(**{**valid, **arguments})
    assert response["error"]["code"] == "validation_error"


def test_sanitize_message_redacts_password_shapes():
    text = sanitize_message(
        "/encrypt?userPassword=first&x=1 new_owner_password: second "
        "{'user_password': 'third value'}"
    )
    assert not any(word in text for word in ("first", "second", "third", "value"))
    assert "&x=1" in text


def test_list_form_fields_cli_and_mcp_match(cloud):
    cli_result = runner.invoke(cli.app, ["pdf", "list-fields", "a.pdf"])
    mcp_result = call_mcp("list_form_fields", {"name": "a.pdf"})

    assert cli_result.exit_code == 0, cli_result.output
    data = json.loads(cli_result.stdout)
    assert data == mcp_result.structured_content["data"]
    assert data["fields"][2] == {
        "name": "Colors",
        "type": "List",
        "values": ["red", "green", "blue"],
        "selected_items": [1],
    }


def test_fill_form_fields_cli_and_mcp_send_the_same_update(cloud):
    options = ["Full Name=A=B", "Agree=true", "Colors=red", "Colors=green"]
    cli_result = runner.invoke(
        cli.app,
        ["pdf", "fill-fields", "a.pdf", "--json"]
        + [part for option in options for part in ("--field", option)],
    )
    mcp_result = call_mcp(
        "fill_form_fields",
        {
            "name": "a.pdf",
            "values": {"Full Name": "A=B", "Agree": True, "Colors": ["red", "green"]},
        },
    )

    assert cli_result.exit_code == 0, cli_result.output
    assert json.loads(cli_result.stdout) == mcp_result.structured_content["data"]
    updates = [r for r in cloud if r["call"] == "PUT /v3.0/pdf/a.pdf/fields"]
    assert len(updates) == 2
    for update in updates:
        assert update["body"] == {
            "List": [
                {"Name": "Full Name", "Type": "Text", "Values": ["A=B"]},
                {"Name": "Agree", "Type": "Boolean", "Values": ["true"]},
                {
                    "Name": "Colors",
                    "Type": "List",
                    "Values": ["red", "green", "blue"],
                    "SelectedItems": [1, 2],
                },
            ]
        }


@pytest.mark.parametrize(
    "values",
    [
        {},
        {"Missing": "x"},
        {"Agree": "maybe"},
        {"Colors": "purple"},
        {"Colors": []},
        {"Full Name": ["a", "b"]},
        {"Full Name": "ok", "Missing": "x"},
        {"Size": ["Small", "Large"]},
        {"Shade": ["light", "dark"]},
    ],
)
def test_fill_form_fields_rejects_bad_values_without_writing(cloud, values):
    response = mcp_server.fill_form_fields("a.pdf", values)
    assert response["error"]["code"] == "validation_error"
    assert not [r for r in cloud if r["call"].startswith("PUT")]


@pytest.mark.parametrize(
    "values,path,expected",
    [
        ({"Size": "Large"}, "radiobutton/Size", {"Selected": 2}),
        ({"Shade": "light"}, "combobox/Shade", {"Selected": 1}),
        ({"Colors": ["red", "blue"]}, "listbox/Colors", {"SelectedItems": [1, 3]}),
    ],
)
def test_selections_the_generic_update_cannot_store_use_typed_endpoints(
    cloud, values, path, expected
):
    response = mcp_server.fill_form_fields("a.pdf", {"Full Name": "x", **values})

    assert response["ok"] is True, response
    puts = {r["call"]: r["body"] for r in cloud if r["call"].startswith("PUT")}
    typed = puts.pop(f"PUT /v3.0/pdf/a.pdf/fields/{path}")
    assert {key: typed[key] for key in expected} == expected
    assert "SpellCheck" not in typed
    # The other field still goes through the generic update.
    (generic,) = puts.values()
    assert [field["Name"] for field in generic["List"]] == ["Full Name"]


def test_fill_fields_cli_requires_name_and_value():
    result = runner.invoke(cli.app, ["pdf", "fill-fields", "a.pdf", "--field", "Name"])
    assert result.exit_code == 2
