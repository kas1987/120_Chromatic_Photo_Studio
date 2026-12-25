# -*- coding: utf-8 -*-
"""PerfectLab's own userdata write API.

The stock ComfyUI userdata routes are read-only on some installations
(this machine's 0.11.1 build answers 405 to POST and DELETE on
/api/userdata/{file} while the code on disk registers them -- whatever
the cause, the panel's custom libraries could never persist). PerfectLab
ships its own read/write/delete endpoints scoped to the same user
directory, built on the UserManager's own path validation, so the
panel's writes work on any build.

Registered under /perfectlab/userdata (and /api/perfectlab/userdata via
the automatic /api prefix mirror).
"""

import os
import tempfile

from aiohttp import web

_LOOPBACK = {"127.0.0.1", "::1", "::ffff:127.0.0.1", "localhost"}


def is_loopback_remote(remote):
    return str(remote or "").strip().lower() in _LOOPBACK


def compose_http(remote, body):
    """The preview decision the route serves. Loopback only.

    Returns (status, payload). A loopback body gets the same first
    prompt string compose() returns to the node."""
    if not is_loopback_remote(remote):
        return 403, {"error": "loopback only"}
    if not isinstance(body, dict):
        return 400, {"error": "json object required"}
    from .perfectlab_studio import compose

    node_data = body.get("node_data")
    if node_data is None:
        node_data = "{}"
    result = compose(
        node_data,
        mode=body.get("mode") or "session",
        seed=body.get("seed") or 0,
        variations=body.get("variations") or 1,
    )
    return 200, {
        "text": result["text"],
        "prompts": result["prompts"],
        "issues": result.get("issues", []),
    }


def add_routes(routes, user_manager):
    def resolve(request, f, create_dir=False):
        """user-scoped path, or None when the name escapes it. The stock
        validator raises on cross-drive absolute names (Windows) and on
        unknown multi-user ids -- both read as a plain rejection here."""
        try:
            return user_manager.get_request_user_filepath(
                request, f, create_dir=create_dir
            )
        except (ValueError, KeyError, OSError):
            return None

    @routes.get("/perfectlab/userdata")
    async def read_userdata(request):
        if not is_loopback_remote(request.remote):
            return web.Response(status=403, text="loopback only")
        f = request.query.get("file", "")
        if not f:
            return web.Response(status=400, text="file query parameter required")
        path = resolve(request, f)
        if not path or not os.path.exists(path):
            return web.Response(status=404, text="not found")
        return web.FileResponse(path)

    @routes.post("/perfectlab/userdata")
    async def write_userdata(request):
        if not is_loopback_remote(request.remote):
            return web.Response(status=403, text="loopback only")
        f = request.query.get("file", "")
        if not f:
            return web.Response(status=400, text="file query parameter required")
        path = resolve(request, f, create_dir=True)
        if not path:
            return web.Response(status=403, text="path rejected")
        body = await request.read()
        tmp = None
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            fd, tmp = tempfile.mkstemp(
                dir=os.path.dirname(path), prefix=".pl-", suffix=".tmp"
            )
            with os.fdopen(fd, "wb") as fh:
                fh.write(body)
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp, path)
            tmp = None
        except OSError:
            if tmp:
                try:
                    os.remove(tmp)
                except OSError:
                    pass
            return web.Response(status=400, text="invalid filename")
        return web.json_response(f)

    @routes.post("/perfectlab/compose")
    async def post_compose(request):
        try:
            body = await request.json()
        except Exception:
            body = None
        status, payload = compose_http(request.remote, body)
        return web.json_response(payload, status=status)

    @routes.delete("/perfectlab/userdata")
    async def delete_userdata(request):
        if not is_loopback_remote(request.remote):
            return web.Response(status=403, text="loopback only")
        f = request.query.get("file", "")
        if not f:
            return web.Response(status=400, text="file query parameter required")
        path = resolve(request, f)
        if path and os.path.exists(path):
            try:
                os.remove(path)
            except OSError:
                return web.Response(status=400, text="could not remove")
        return web.json_response(f)