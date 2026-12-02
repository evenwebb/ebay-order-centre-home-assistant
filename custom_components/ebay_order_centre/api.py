"""Read the Order Centre overview API."""
import asyncio

from aiohttp import ClientError, ClientTimeout
from yarl import URL

DOMAIN = "ebay_order_centre"
PATH = "/api/integrations/v1/overview"


class InvalidToken(Exception):
    """The server rejected the integration token."""


class ConnectionFailed(Exception):
    """The server did not return a usable overview."""


def endpoint(address):
    """Accept an app address or the full overview URL."""
    url = URL(address.strip())
    if (
        url.scheme not in ("http", "https")
        or not url.host
        or url.user is not None
        or url.query_string
        or url.fragment
        or url.path not in ("/", PATH, PATH + "/")
    ):
        raise ValueError("Enter the Order Centre address")
    return url.with_path(PATH)


async def fetch_overview(session, url, token):
    """Fetch a version 1 overview with one GET."""
    try:
        async with session.get(
            url, headers={"Authorization": f"Bearer {token}"},
            timeout=ClientTimeout(total=10), allow_redirects=False,
        ) as response:
            if response.status == 401:
                raise InvalidToken
            if response.status != 200:
                raise ConnectionFailed(f"HTTP {response.status}")
            data = await response.json()
    except (ClientError, ValueError, TimeoutError, asyncio.TimeoutError) as exc:
        raise ConnectionFailed("Unable to read the overview") from exc
    if (
        not isinstance(data, dict)
        or data.get("version") != 1
        or not isinstance(data.get("account"), str)
        or not data["account"].strip()
        or any(not isinstance(data.get(key), dict) for key in ("dispatch", "sync", "printer"))
    ):
        raise ConnectionFailed("Unexpected overview format")
    return data
