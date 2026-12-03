# eBay Order Centre for Home Assistant

<img src="custom_components/ebay_order_centre/brand/icon.png" width="80" height="80" alt="Order Centre parcel and checklist icon">

Monitor dispatch, printing, parcel tracking, buyer messages and sales from Home Assistant. You need an eBay Order Centre server with its version 1 integration API enabled and a token issued by that server. The bundled icon displays on Home Assistant 2026.3 and later.

## Install from Home Assistant Marketplace

1. Open **Settings ? Marketplace** and select **Add from link**.
2. Enter `https://github.com/evenwebb/ebay-order-centre-home-assistant`. Connect GitHub if prompted and choose **Integration** if Home Assistant asks for a type.
3. Open **eBay Order Centre** in Marketplace and select **Install**. Restart Home Assistant if prompted.
4. Go to **Settings → Devices & services → Add integration** and search for **eBay Order Centre**.
5. Enter your server address (for example, `http://order-centre.example:8765`) and the integration token. Enter the token without a `Bearer` prefix. Leave the account blank for the server default, or enter an account your server allows. Repeat setup to monitor another account.

Use a Tailscale address if both machines are on your tailnet. Standard LAN HTTP sends the token in clear text. Use HTTPS if your Order Centre server offers it.

Manage updates from the same Marketplace entry.

## Entities

For sales and payout sensors, open the integration entry under **Settings > Devices & services** and select **Reconfigure**. Enter the finance token from your Order Centre server. Select **Disable finance sensors** to remove the token. Use an encrypted connection for the finance token.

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

Additional sensors cover in-transit, out-for-delivery and pending parcels, lifetime tracking and returns to sender, delivery timing, first-attempt success, marked claims and daily API usage. With finance enabled, the Order Centre also supplies 30-day sales and available and held funds. Missing values show as unknown.

If the optional finance request fails, the integration falls back to the standard overview so operational sensors can continue updating. Finance data comes from the Order Centre. The integration uses its overview tokens.

Timestamp sensors use UTC internally. For London display, set the Home Assistant timezone to `Europe/London`. Date-based figures such as orders today already use the Order Centre's London business day.

The buyer-message sensors show saved incoming messages today and over the last 7 and 30 London calendar days, plus conversations currently unread from buyers. Accounts with messaging disabled show unknown. These sensors use the standard overview token.

## Change the connection

Open **Settings → Devices & services**, find the integration entry and choose **Reconfigure**. You can change the address or replace either token while keeping the same entities. Use **Show shared server sensors** on one account per server if both old entries already display those sensors. New entries hide shared sensors when an existing account on the same server shows them.

Download diagnostics from the integration entry to check the last successful request and section availability. The diagnostic file omits credentials, account names and addresses.

## Dashboard template

Copy [Business dashboard](examples/business-dashboard.yaml) into the raw editor of a new dashboard. Replace the `example_` entity IDs with the IDs from your entity list. Duplicate the account cards for a second account and keep one system card. If you enabled finance, add [Sales and cash](examples/finance-card.yaml) as a manual card.
