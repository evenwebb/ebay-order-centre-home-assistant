"""Read the Order Centre overview API."""
import asyncio

from aiohttp import ClientError, ClientTimeout
from yarl import URL

DOMAIN = "ebay_order_centre"
PATH = "/api/integrations/v1/overview"


class InvalidToken(Exception):
    """The server rejected the integration token."""


class AccountUnavailable(Exception):
    """The selected account is outside the token scope or disabled."""


class ConnectionFailed(Exception):
    """The server did not return a usable overview."""


def endpoint(address, account=None):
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
    url = url.with_path(PATH)
    return url.with_query(account=account) if account else url


async def fetch_overview(session, url, token, *, details=False, finance=False):
    """Fetch a version 1 overview with one GET."""
    groups = ["tracking", "claims", "returns", "attention", "usage"] if details else []
    if finance:
        groups.append("finance")
    request_url = url.update_query(include=",".join(groups)) if groups else url
    try:
        async with session.get(
            request_url, headers={"Authorization": f"Bearer {token}"},
            timeout=ClientTimeout(total=10), allow_redirects=False,
        ) as response:
            if response.status == 400 and details and not finance:
                await response.read()
                return await fetch_overview(session, url, token)
            if response.status == 401 or (response.status == 403 and finance):
                raise InvalidToken
            if response.status in (403, 503) and url.query.get("account"):
                raise AccountUnavailable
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
    if finance and not isinstance(data.get("finance"), dict):
        raise ConnectionFailed("Finance data unavailable")
    account = url.query.get("account")
    if account and data["account"].casefold() != account.casefold():
        raise AccountUnavailable
    return data
