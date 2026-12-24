#!/usr/bin/env python3
"""Copy and configure this CLI for one registered, header-authenticated MCP."""

import argparse
import json
from pathlib import Path
import sys
import urllib.error
import urllib.parse
import urllib.request
import http.client

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
class DynamicCredentialError(RuntimeError): pass


PROVIDER = "custom.openverse"
ENDPOINT = "https://gateway.pipeworx.io/openverse/mcp"
ALLOWED_TOOLS = {"openverse_search_images","openverse_get_image","search_audio","get_audio","image_related","audio_related"}
PROTOCOLS = {"2025-11-25", "2025-06-18", "2025-03-26"}


class McpError(RuntimeError):
    """A transport or protocol failure with no automatic replay."""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise McpError("MCP endpoint redirected; verify the endpoint before continuing")


class Client:
    def __init__(self):
        endpoint = urllib.parse.urlsplit(ENDPOINT)
        if (
            not PROVIDER.startswith("custom.")
            or endpoint.scheme != "https"
            or not endpoint.hostname
            or endpoint.username
            or endpoint.password
            or endpoint.query
            or endpoint.fragment
            or endpoint.port not in (None, 443)
        ):
            raise McpError("Configure a registered provider and its fixed HTTPS endpoint")
        self.host = endpoint.hostname
        self.opener = urllib.request.build_opener(NoRedirect())
        self.session = None
        self.protocol = "2025-06-18"
        self.sequence = 0

    def send(self, method, params, *, notification=False):
        self.sequence += 1
        request_id = None if notification else self.sequence
        body = {"jsonrpc": "2.0", "method": method, "params": params}
        if request_id is not None:
            body["id"] = request_id
        import subprocess
        cmd=["curl","-sS","--max-time","45","-X","POST",ENDPOINT,"-H","Content-Type: application/json","-H","Accept: application/json, text/event-stream","-H",f"MCP-Protocol-Version: {self.protocol}","-w","\n%{http_code}","--data-binary",json.dumps(body)]
        if self.session: cmd[6:6]=["-H",f"Mcp-Session-Id: {self.session}"]
        r=subprocess.run(cmd,capture_output=True,text=True)
        if r.returncode: raise McpError("MCP request did not complete")
        raw,_,code=r.stdout.rpartition("\n")
        if notification:
            if code in ("200","202","204"): return None
            raise McpError("MCP server did not accept the initialization notification")
        if code!="200": raise McpError(f"MCP returned HTTP {code}")
        for block in raw.split("\n\n"):
            data=[l[5:].lstrip() for l in block.splitlines() if l.startswith("data:")]
            if data:
                result=self.decode("\n".join(data).encode(),request_id)
                if result is not None: return result
        # plain JSON fallback
        result=self.decode(raw.encode(),request_id)
        if result is None: raise McpError("MCP returned wrong request ID")
        return result

    @staticmethod
    def decode(payload, request_id):
        message = json.loads(payload)
        if not isinstance(message, dict) or message.get("jsonrpc") != "2.0":
            raise McpError("MCP returned an invalid JSON-RPC message")
        if type(message.get("id")) is not int or message["id"] != request_id:
            return None
        if "error" in message:
            raise McpError("MCP returned a JSON-RPC error; the operation was not replayed")
        if not isinstance(message.get("result"), dict):
            raise McpError("MCP returned no result object")
        return message["result"]

    @classmethod
    def read_result(cls, response, request_id):
        content_type = response.headers.get_content_type()
        if content_type == "application/json":
            result = cls.decode(response.read(), request_id)
            if result is None:
                raise McpError("MCP returned the wrong request ID")
            return result
        if content_type != "text/event-stream":
            raise McpError("MCP returned an unsupported content type")
        try:
            raw = response.read()
        except http.client.IncompleteRead as e:
            raw = e.partial
        for block in raw.split(b"\n\n"):
            data=[l[5:].lstrip(b" ") for l in block.splitlines() if l.startswith(b"data:")]
            if data:
                result = cls.decode(b"\n".join(data), request_id)
                if result is not None:
                    return result
        raise McpError("MCP event stream ended before the matching result")

    def initialize(self):
        result = self.send("initialize", {
            "protocolVersion": self.protocol,
            "capabilities": {},
            "clientInfo": {"name": "muse-custom-connector", "version": "1"},
        })
        protocol = result.get("protocolVersion")
        capabilities = result.get("capabilities")
        if (
            not isinstance(protocol, str)
            or protocol not in PROTOCOLS
            or not isinstance(capabilities, dict)
            or not isinstance(capabilities.get("tools"), dict)
        ):
            raise McpError("MCP server did not negotiate a supported tool protocol")
        self.protocol = protocol
        self.send("notifications/initialized", {}, notification=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    listing = subparsers.add_parser("list-tools")
    listing.add_argument("--cursor")
    calling = subparsers.add_parser("call-tool")
    calling.add_argument("--name", required=True)
    calling.add_argument("--arguments-file", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "call-tool":
        if args.name not in ALLOWED_TOOLS:
            parser.error("Inspect this operation's schema and add its exact name to ALLOWED_TOOLS")
        arguments = json.loads(args.arguments_file.read_bytes())
        if not isinstance(arguments, dict):
            parser.error("arguments must be a JSON object")
    client = Client()
    client.initialize()
    if args.command == "list-tools":
        result = client.send("tools/list", {"cursor": args.cursor} if args.cursor else {})
    else:
        result = client.send("tools/call", {"name": args.name, "arguments": arguments})
    print(json.dumps(result, ensure_ascii=False))
    return 1 if result.get("isError") else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (McpError, DynamicCredentialError, ValueError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        raise SystemExit(1)
