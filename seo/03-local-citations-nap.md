# NAP consistency and local citations

## The one true NAP: copy it exactly, every time
```
DS Creative Studio
GLN Residency, Chromepet, Chennai, Tamil Nadu 600044, India
+91 63834 50233
spilanth78@gmail.com
https://suryasrs652.github.io/ds-creative-studio/
```
Rules:
- Same spelling everywhere. Don't use "DS Studios", "D.S. Creative" or the 044 landline format.
- Same phone format: +91 63834 50233.
- Same website URL, with the trailing slash.
- If you move or change the phone number, update `data/site.json` first, then every listing below.

The website already shows this NAP in the footer, in the contact section, on `/about/` and on every local page, and it sits in `LocalBusiness` schema on every page.

## Citation list (create in this order)
Mark each one ✅ when it's live. Use the same description from `02-google-business-profile.md` (shorten it where needed).

| # | Site | Type | Notes |
|---|---|---|---|
| 1 | Google Business Profile | Core | See the setup kit |
| 2 | Bing Places for Business (bingplaces.com) | Core | Can import straight from Google Business Profile |
| 3 | Apple Business Connect (businessconnect.apple.com) | Core | Apple Maps and Siri |
| 4 | Justdial | India directory | Category: Video Editing Services |
| 5 | Sulekha | India directory | Category: Video Editing / Wedding Invitation |
| 6 | IndiaMART | B2B | For product video and product ad services |
| 7 | WedMeGood (vendor sign-up) | Wedding niche | Wedding invitation and teaser portfolio |
| 8 | WeddingWire India | Wedding niche | |
| 9 | ShaadiSaga | Wedding niche | |
| 10 | Facebook Page | Social citation | Category: Video Editing Service; add the address |
| 11 | Instagram Business | Social | Contact button with address and WhatsApp |
| 12 | LinkedIn Company Page | Social / entity | Adds trust for brand clients |
| 13 | YouTube channel → About | Social / entity | Add the website, email and location "Chennai, India" |
| 14 | Pinterest Business | Social / images | Pin thumbnails that link to the work pages |
| 15 | Behance | Portfolio | Upload the product ad projects |
| 16 | Foursquare / Swarm for Business | Data aggregator | Feeds many apps' map data |

After each listing goes live, add its profile URL to `business.sameAs` in `data/site.json`. This joins your brand together as one entity for Google and AI tools.

## Local landing pages already on the site
- `/video-editing-chromepet/`: the main local page (home base)
- `/video-editing-tambaram/`
- `/video-editing-pallavaram/`
- `/video-editing-chennai/`

Each has its own content, NAP details, areas served, popular services, local FAQs with schema, and directions. To add an area (for example Medavakkam), copy an entry in `data/locations.json`, write **new** text for it (never copy another area's text), and rebuild.
