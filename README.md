# eBay Order Centre for Home Assistant

Monitor dispatch, printing and synchronisation from Home Assistant. You need an eBay Order Centre server with its version 1 integration API enabled and a token issued by that server.

## Install from Home Assistant Marketplace

1. Open **Settings ? Marketplace** and select **Add from link**.
2. Enter `https://github.com/evenwebb/ebay-order-centre-home-assistant`. Connect GitHub if prompted and choose **Integration** if Home Assistant asks for a type.
3. Open **eBay Order Centre** in Marketplace and select **Install**. Restart Home Assistant if prompted.
4. Go to **Settings → Devices & services → Add integration** and search for **eBay Order Centre**.
5. Enter your server address (for example, `http://order-centre.example:8765`) and the integration token. Enter the token without a `Bearer` prefix. Leave the account blank for the server default, or enter an account your server allows. Repeat setup to monitor another account.

Use a Tailscale address if both machines are on your tailnet. Standard LAN HTTP sends the token in clear text. Use HTTPS if your Order Centre server offers it.

Manage updates from the same Marketplace entry.

## Entities

For sales and payout sensors, open the integration entry under **Settings > Devices & services** and select **Reconfigure**. Enter the finance token from your Order Centre server. Submit an empty finance token to turn these sensors off. Use an encrypted connection for the finance token.

| Area | Entities |
| --- | --- |
| Dispatch | Orders awaiting dispatch, overdue, due today, due tomorrow and dispatched today |
| Order volume | Today, yesterday, current and previous 7-day and 30-day periods, orders in the local cache |
| Fulfilment | Printed, without a print record, with tracking, dispatched, cancelled or refunded |
| Post-order | Open cancellation requests, open item not received inquiries, buyer cancellations and refunds over 30 days |
| Sync | Last successful sync, next scheduled sync, sync stale, quiet hours, consecutive sync failures |
| Printing | Printer ready, print queue active |
| Attention | Orders eligible to print, unread buyer conversations, printer out of paper, Royal Mail posting-area disruption |
| Tracking | Collection, exceptions, deliveries today, Second Class Signed For delivery time, and Tracked 24 and 48 performance with sample counts |
| Royal Mail claims | Loss and late-delivery claims to review, days until the next loss claim deadline, late Special Delivery parcels over 90 days |
| Returns | Returns opened in the last 30 days and how many remain open |
| API health | Minutes since last successful sync and eBay API calls remaining |
| Finance | Sales today and over seven days, change versus the previous seven days, known-cost profit with order coverage, latest payout, and seller-paid return postage |

Dispatch and post-order counts cover the selected account. Order volume and fulfilment counts use the server dashboard?s reporting windows. Printer and sync status cover the server. The 30-day cancellation and refund sensors show unknown when the server lacks event coverage. Home Assistant requests the overview once per minute and reports the entities as unavailable if the server cannot be reached. You can find connection errors in **Settings → System → Logs**.

To replace a token or change the address, remove the integration entry and add it again.
