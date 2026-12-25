# -*- coding: utf-8 -*-
"""The node and the preview route share one compose()."""
import asyncio
import json
import os
import tempfile
from pathlib import Path

from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer
from PerfectLab.perfectlab_studio import PerfectLabStudio, compose
from PerfectLab.server_routes import add_routes, compose_http, is_loopback_remote

CLOSE = {
    "_v": 2,
    "shot": {},
    "session": {"count": 1},
    "persona": {"fields": {"gender": "a young woman"}},
    "camera": {"framings": {"mode": "pin", "pin": 1}},
}


def test_close_crop_compose_includes_the_placement_line():
    result = compose(CLOSE, mode="single shot", seed=0, variations=1)
    assert "close to the camera" in result["text"]
    node = PerfectLabStudio()
    prompts = node.process(json.dumps(CLOSE), "single shot", 0, 1)[0]
    assert prompts[0] == result["text"]


def test_route_returns_the_same_string():
    assert is_loopback_remote("127.0.0.1")
    assert is_loopback_remote("::1")
    assert is_loopback_remote("::ffff:127.0.0.1")
    assert is_loopback_remote("localhost")
    assert not is_loopback_remote("10.1.1.1")
    status, payload = compose_http("10.1.1.1", CLOSE)
    assert status == 403
    body = {"node_data": CLOSE, "mode": "session", "seed": 0, "variations": 1}
    status, payload = compose_http("127.0.0.1", body)
    assert status == 200
    assert payload["text"] == compose(CLOSE, mode="session", seed=0, variations=1)["text"]
    assert "close to the camera" in payload["text"]
    assert compose_http("127.0.0.1", ["nope"])[0] == 400


def test_userdata_write_replaces_the_whole_file():
    class Manager:
        def __init__(self, root):
            self.root = root

        def get_request_user_filepath(self, request, name, create_dir=False):
            if ".." in name.replace("\\", "/"):
                raise ValueError(name)
            path = os.path.join(self.root, name.replace("/", os.sep))
            if create_dir:
                os.makedirs(os.path.dirname(path), exist_ok=True)
            return path

    async def run(root):
        routes = web.RouteTableDef()
        add_routes(routes, Manager(root))
        app = web.Application()
        app.add_routes(routes)
        async with TestClient(TestServer(app)) as client:
            resp = await client.post("/perfectlab/userdata?file=perfectlab_wildcards/mood.txt",
                                     data=b"sunny\n")
            assert resp.status == 200
            written = os.path.join(root, "perfectlab_wildcards", "mood.txt")
            leftover = [name for name in os.listdir(os.path.dirname(written))
                        if name.startswith(".pl-")]
            return written, leftover

    with tempfile.TemporaryDirectory() as root:
        written, leftover = asyncio.run(run(root))
        assert leftover == []
        with open(written, "rb") as fh:
            assert fh.read() == b"sunny\n"


def test_userdata_allows_ipv6_loopback():
    class Manager:
        def __init__(self, root):
            self.root = root

        def get_request_user_filepath(self, request, name, create_dir=False):
            path = os.path.join(self.root, name.replace("/", os.sep))
            if create_dir:
                os.makedirs(os.path.dirname(path), exist_ok=True)
            return path

    class FakeRequest:
        def __init__(self, remote):
            self.remote = remote
            self.query = {"file": "perfectlab_wildcards/mood.txt"}
            self.headers = {}

        async def read(self):
            return b"ok"

    async def run(root):
        routes = web.RouteTableDef()
        add_routes(routes, Manager(root))
        app = web.Application()
        app.add_routes(routes)
        handlers = {
            (route.method, route.resource.canonical): route.handler
            for route in app.router.routes()
        }
        post = await handlers[("POST", "/perfectlab/userdata")](FakeRequest("::1"))
        assert post.status == 200
        got = await handlers[("GET", "/perfectlab/userdata")](FakeRequest("::1"))
        assert got.status == 200
        deleted = await handlers[("DELETE", "/perfectlab/userdata")](FakeRequest("::1"))
        assert deleted.status == 200

    with tempfile.TemporaryDirectory() as root:
        asyncio.run(run(root))


def test_userdata_rejects_non_loopback_despite_spoofed_forwarded_for():
    class Manager:
        def get_request_user_filepath(self, request, name, create_dir=False):
            raise AssertionError("spoofed X-Forwarded-For must not resolve a path")

    class FakeRequest:
        def __init__(self, remote):
            self.remote = remote
            self.query = {"file": "perfectlab_wildcards/mood.txt"}
            self.headers = {"X-Forwarded-For": "127.0.0.1"}

        async def read(self):
            return b"nope"

    async def run():
        routes = web.RouteTableDef()
        add_routes(routes, Manager())
        app = web.Application()
        app.add_routes(routes)
        handlers = {
            (route.method, route.resource.canonical): route.handler
            for route in app.router.routes()
        }
        for method in ("GET", "POST", "DELETE"):
            resp = await handlers[(method, "/perfectlab/userdata")](FakeRequest("10.1.1.1"))
            assert resp.status == 403, method

    asyncio.run(run())


def test_userdata_routes_reject_non_loopback():
    class Manager:
        def get_request_user_filepath(self, request, name, create_dir=False):
            raise AssertionError("non-loopback userdata must not resolve a path")

    class FakeRequest:
        def __init__(self, remote):
            self.remote = remote
            self.query = {"file": "perfectlab_wildcards/mood.txt"}

        async def read(self):
            return b"nope"

    async def run():
        routes = web.RouteTableDef()
        add_routes(routes, Manager())
        app = web.Application()
        app.add_routes(routes)
        handlers = {
            (route.method, route.resource.canonical): route.handler
            for route in app.router.routes()
        }
        for method in ("GET", "POST", "DELETE"):
            resp = await handlers[(method, "/perfectlab/userdata")](FakeRequest("10.1.1.1"))
            assert resp.status == 403, method
            resp_none = await handlers[(method, "/perfectlab/userdata")](FakeRequest(None))
            assert resp_none.status == 403, method

    asyncio.run(run())


def test_new_session_defaults_to_krea2_and_keeps_saved_z_image():
    panel = Path(__file__).resolve().parents[1] / "web" / "perfectlab_studio_panel.js"
    text = panel.read_text(encoding="utf-8")
    assert 'model_profile: "krea2"' in text
    assert 'token_limit: "Krea 2 · 512"' in text
    assert 's.session.model_profile || "krea2"' in text
    assert '{ id: "z_image", label: "Z-Image / Turbo"' in text
    assert 'model_profile: "z_image"' not in text
