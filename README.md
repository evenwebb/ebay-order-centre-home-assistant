# eBay Order Centre for Home Assistant

Monitor dispatch, printing and synchronisation from Home Assistant. You need an eBay Order Centre server with its version 1 integration API enabled and a token issued by that server.

## Install with HACS

1. In HACS, open the menu and select **Custom repositories**.
2. Add `https://github.com/evenwebb/ebay-order-centre-home-assistant` and choose **Integration**.
3. Download **eBay Order Centre**. Restart Home Assistant if prompted.
4. Go to **Settings → Devices & services → Add integration** and search for **eBay Order Centre**.
5. Enter your server address (for example, `http://order-centre.example:8765`) and the integration token. Enter the token without a `Bearer` prefix.

Use a Tailscale address if both machines are on your tailnet. Standard LAN HTTP sends the token in clear text. Use HTTPS if your Order Centre server offers it.

## Entities

| Area | Entities |
| --- | --- |
| Dispatch | Orders awaiting dispatch, orders overdue |
| Sync | Last successful sync, next scheduled sync, sync stale, quiet hours |
| Printing | Printer ready, print queue active |

Dispatch counts cover the account selected on the Order Centre server. Printer and sync status cover the server. Home Assistant makes one request per minute and reports the entities as unavailable if the server cannot be reached. You can find connection errors in **Settings → System → Logs**.

To replace a token or change the address, remove the integration entry and add it again.
