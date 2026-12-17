"""Read a resource from a local path or a URL, with optional authentication.

Supported authentication: none, HTTP Basic (username + password), bearer token,
and API key (sent as a header or as a query parameter).

Credentials are used for the request only. They are never written to the
database or to disk; the database records the authentication TYPE alone.
"""

import base64
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from isnady import __version__

USER_AGENT = f"isnady/{__version__} (+https://github.com/bayramkotan/isnady)"
TIMEOUT_SECONDS = 60


class ResourceError(Exception):
    """A resource could not be read. The message is meant for the user."""


@dataclass
class Auth:
    kind: str = "none"            # none | basic | bearer | apikey
    username: str | None = None
    password: str | None = None
    token: str | None = None
    key_name: str | None = None   # header or query parameter name for an API key
    key_in: str = "header"        # header | query

    def describe(self) -> str:
        if self.kind == "apikey":
            return f"apikey ({self.key_in}: {self.key_name})"
        return self.kind


NO_AUTH = Auth()


def is_url(location: str) -> bool:
    return urllib.parse.urlparse(location).scheme in ("http", "https")


def _build_request(url: str, auth: Auth) -> urllib.request.Request:
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json, */*"}
    if auth.kind == "basic":
        if auth.username is None or auth.password is None:
            raise ResourceError("Basic authentication needs both a username and a password.")
        pair = f"{auth.username}:{auth.password}".encode("utf-8")
        headers["Authorization"] = "Basic " + base64.b64encode(pair).decode("ascii")
    elif auth.kind == "bearer":
        if not auth.token:
            raise ResourceError("Bearer authentication needs a token.")
        headers["Authorization"] = f"Bearer {auth.token}"
    elif auth.kind == "apikey":
        if not auth.token or not auth.key_name:
            raise ResourceError("API key authentication needs a key and the header/parameter name to send it in.")
        if auth.key_in == "query":
            parts = urllib.parse.urlparse(url)
            query = urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
            query.append((auth.key_name, auth.token))
            url = urllib.parse.urlunparse(parts._replace(query=urllib.parse.urlencode(query)))
        else:
            headers[auth.key_name] = auth.token
    elif auth.kind != "none":
        raise ResourceError(f"Unknown authentication type: {auth.kind}")
    return urllib.request.Request(url, headers=headers)


# ------------------------------------------------------------------ downloads ahead of time
# Importing many books: the next books' files are downloaded while the current one is written (core.imports.run_many).
# They used to come one after the other, each waiting for the last: the downloads alone took about 35 s of the
# full isnady-data, now they overlap with the work.
_AHEAD: dict = {}                   # url → Future of its bytes
_POOL = None


def prefetch(url: str, then=None) -> None:
    """Start downloading a public URL now; read_bytes(url) takes it when it is asked for. then(bytes) runs in the
    download thread when it is done (to start the files it names)."""
    global _POOL
    if not is_url(url) or url in _AHEAD:
        return
    if _POOL is None:
        from concurrent.futures import ThreadPoolExecutor

        _POOL = ThreadPoolExecutor(max_workers=6, thread_name_prefix="isnady-download")

    def job() -> bytes:
        data = _download(url, NO_AUTH, None)
        if then is not None:
            try:
                then(data)
            except Exception:  # noqa: BLE001 — a guess about the next files; the import reads them itself anyway
                pass
        return data

    _AHEAD[url] = _POOL.submit(job)


def forget_prefetched() -> None:
    """Drop the downloads nobody asked for (an import that stopped early)."""
    for future in _AHEAD.values():
        future.cancel()
    _AHEAD.clear()


_OWNERS = ("kotan-tech", "bayramkotan")


def mirrors(location: str) -> list[str]:
    """The same isnady-data file on each place it is kept: the place asked for first, then the others in their order —
    Kotan Tech's copy on GitHub, bayramkotan's, isnady.net last (2026-12-17: "dosya sunucunu birincil olanı kotan-tech
    github yap. Çünkü isnady.net üzerinde yoğun trafik oluyor"). Any other location comes back alone."""
    for host in ("https://raw.githubusercontent.com/", "https://github.com/"):
        for owner in _OWNERS:
            head = f"{host}{owner}/isnady-data/"
            if location.startswith(head):
                rest = location[len(head):]
                found = [location] + [f"{host}{o}/isnady-data/{rest}" for o in _OWNERS if o != owner]
                if rest.startswith("releases/download/") and rest.count("/") >= 3:
                    name = rest.rsplit("/", 1)[1]
                    found.append(f"https://isnady.net/data/{'packs/' if name.startswith('pack-') else ''}{name}")
                return found
    head = "https://isnady.net/data/"
    if location.startswith(head):
        name = location[len(head):]
        if name.startswith("isnady-db-") and name.endswith(".zip"):
            tag = "db-" + name[len("isnady-db-"):-len(".zip")]
            return [location] + [f"https://github.com/{o}/isnady-data/releases/download/{tag}/{name}" for o in _OWNERS]
        if not name.startswith("packs/"):
            # isnady.net chosen in Data sources: isnady.net first, then GitHub's copies (isnady.net keeps the ready
            # database and the packs; a raw file or the catalog it lacks comes from GitHub)
            return [location] + [f"https://raw.githubusercontent.com/{o}/isnady-data/main/{name}" for o in _OWNERS]
    return [location]


def _download(location: str, auth: Auth, timeout: float | None) -> bytes:
    """Each copy of the file in turn (`mirrors`), the first that answers; the last one's error otherwise."""
    if auth.kind != "none":
        return _download_one(location, auth, timeout)
    error: ResourceError | None = None
    for each in mirrors(location):
        try:
            return _download_one(each, auth, timeout)
        except ResourceError as exc:
            error = exc
    assert error is not None
    raise error


def _download_one(location: str, auth: Auth, timeout: float | None) -> bytes:
    request = _build_request(location, auth)
    try:
        with urllib.request.urlopen(request, timeout=timeout or TIMEOUT_SECONDS) as response:
            return response.read()
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403):
            raise ResourceError(
                f"Access denied ({exc.code}) for {location}. "
                "The resource may need authentication, or the credentials were rejected."
            ) from exc
        if exc.code == 404:
            raise ResourceError(f"Not found (404): {location}") from exc
        raise ResourceError(f"HTTP {exc.code} while reading {location}") from exc
    except urllib.error.URLError as exc:
        raise ResourceError(f"Could not reach {location}: {exc.reason}") from exc
    except TimeoutError as exc:
        raise ResourceError(f"Timed out after {timeout or TIMEOUT_SECONDS}s: {location}") from exc


def read_bytes(location: str, auth: Auth = NO_AUTH, timeout: float | None = None) -> bytes:
    """Return the raw bytes of a local file or a URL."""
    if is_url(location) and auth.kind == "none" and location in _AHEAD:
        future = _AHEAD.pop(location)
        try:
            return future.result()
        except Exception:  # noqa: BLE001 — downloaded again below, which says what went wrong
            pass
    if is_url(location):
        return _download(location, auth, timeout)
    path = Path(location).expanduser()
    if location.startswith("file://"):
        path = Path(urllib.request.url2pathname(urllib.parse.urlparse(location).path))
    if not path.exists():
        raise ResourceError(f"File not found: {path}")
    if path.is_dir():
        raise ResourceError(f"Expected a file but got a folder: {path}")
    return path.read_bytes()


def resolve(base: str, relative: str) -> str:
    """Resolve a link found inside a resource against the resource's own location."""
    if is_url(relative) or Path(relative).is_absolute():
        return relative
    if is_url(base):
        return urllib.parse.urljoin(base, relative)
    return str(Path(base).expanduser().parent / relative)


def save_to(location: str, target: Path, progress=None, timeout: float | None = None) -> int:
    """A large file (the ready database) written to disk as it comes, not held in memory: a URL or a local file.
    progress(done, total) after every MiB (total 0 when the server does not say). Returns the bytes written. A copy of
    isnady-data that does not answer, or stops, hands over to the next (`mirrors`)."""
    if not is_url(location):
        return _save_one(location, target, progress, timeout)
    error: ResourceError | None = None
    for each in mirrors(location):
        try:
            return _save_one(each, target, progress, timeout)
        except ResourceError as exc:
            error = exc
    assert error is not None
    raise error


def _save_one(location: str, target: Path, progress=None, timeout: float | None = None) -> int:
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    chunk = 1 << 20
    done = 0
    if is_url(location):
        try:
            response = urllib.request.urlopen(_build_request(location, NO_AUTH), timeout=timeout or TIMEOUT_SECONDS)
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                raise ResourceError(f"Not found (404): {location}") from exc
            raise ResourceError(f"HTTP {exc.code} while reading {location}") from exc
        except urllib.error.URLError as exc:
            raise ResourceError(f"Could not reach {location}: {exc.reason}") from exc
        except TimeoutError as exc:
            raise ResourceError(f"Timed out after {timeout or TIMEOUT_SECONDS}s: {location}") from exc
        total = int(response.headers.get("Content-Length") or 0)
        source = response
    else:
        path = Path(location).expanduser()
        if location.startswith("file://"):
            path = Path(urllib.request.url2pathname(urllib.parse.urlparse(location).path))
        if not path.is_file():
            raise ResourceError(f"File not found: {path}")
        total = path.stat().st_size
        source = open(path, "rb")
    try:
        with source, open(target, "wb") as out:
            while True:
                try:
                    block = source.read(chunk)
                except (OSError, TimeoutError) as exc:
                    raise ResourceError(f"Could not reach {location}: {exc}") from exc
                if not block:
                    break
                out.write(block)
                done += len(block)
                if progress:
                    progress(done, total)
    except ResourceError:
        target.unlink(missing_ok=True)
        raise
    return done
