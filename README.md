# Patio Lead Radar: Atlanta demo for restaurantpatiofurniture.com

Turns public records into qualified leads for a commercial outdoor-furniture seller. Each lead is a venue that filed something
showing it is about to open, expand or change hands: a liquor license, a build-out permit, a kitchen plan review, a fire-occupancy
inspection, a new business license, or a local-press "coming soon" story. Leads are scored, mapped and paired with an outreach draft.

## Fixed 30-day snapshot

This repo holds a **fixed snapshot of 133 leads filed from Nov 7 to Dec 7, 2026**. It is not refreshed, either automatically
or manually. The scripts that fetched the public records are not included, and there is no scheduled job.

| File | Contents |
|---|---|
| `dashboard/index.html` | The dashboard (single page, no build step). |
| `dashboard/leads.json` | The snapshot the dashboard loads. |
| `data/leads.json`, `data/leads.csv` | The same snapshot; the CSV is ready for a CRM import. |
| `pipeline/mask_for_pages.py`, `pipeline/encrypt_site.js` | Package the snapshot for the password-protected Pages site. They read local files only. |

To view it locally, serve the `dashboard` folder with any static web server:

```bash
python3 -m http.server 8765 --directory dashboard
```

## Sources in the snapshot

| Source | Leads |
|---|---|
| City of Atlanta Accela Citizen Access (alcohol and business licenses, fire inspections, commercial permits) | 80 |
| DeKalb County building-permit applications (ArcGIS), with DeKalb address points | 30 |
| Local food press: AJC Food & Dining, What Now Atlanta | 23 |

Addresses were placed on the map with the US Census geocoder.

## Scoring (see the dashboard's "How a lead is scored" section)

- **Stage of opening**: liquor license 32, build-out permit 30, press "coming soon" 30, new owner 26, kitchen FOG review 26, fire occupancy 24, business license 22, zoning 22, signage 18, fire/life-safety 16, trade-only 10, just opened 14.
- **Outdoor signal +22**: patio, rooftop, terrace, courtyard, sidewalk café, pool bar, open-air, etc.
- Venue type, square footage, declared value, recency, direct contact on file, owner vs agent, related filings.
- Discounts: national chains, license renewals and agent changes, developer shells without tenants, closed records.
- Tiers: Hot 72+, Warm 52–71, Nurture under 52.

## Notes

- Contacts are copied from public applications and are often the architect, contractor or permit expediter. The dashboard labels each one's role.
- Order estimates are sizing for the first call, not quotes.
- Before sending outreach at volume, check CAN-SPAM requirements (physical address, opt-out) and each portal's terms of use.

## Demo site (GitHub Pages)

The Pages site (`gh-pages` branch) serves a password-protected copy with full contacts:

```bash
python3 -I pipeline/mask_for_pages.py --no-mask           # site/ with full contacts (omit --no-mask to mask emails and phones)
SITE_PASSWORD='...' node pipeline/encrypt_site.js         # encrypts site/leads.enc.json from site/leads.json
```

Then publish the contents of `site/` to the `gh-pages` branch. The data is AES-256-GCM encrypted with a PBKDF2 key, and the
page decrypts it in the browser after the password is entered. The password is never stored in the repo.
