# DS Creative Studio: SEO master checklist

Live site: https://suryasrs652.github.io/ds-creative-studio/
Every page is generated from `data/site.json`, `data/guides.json` and `data/locations.json` by `python tools/build.py`. Edit the data, rebuild, then push.
✅ = built into the site · 📝 = ready-to-use kit in `seo/` (you carry it out) · 👤 = needs your account or sign-in

## On-page SEO
| Item | Status | What's done |
|---|---|---|
| Keyword research | ✅ 📝 | Keyword map with one primary keyword per page, intent and priority, plus Tamil and Hindi variants → `seo/01-keyword-research.md` |
| Title tag optimisation | ✅ | Unique title on all 37 pages, primary keyword first, 20–65 characters (checked automatically) |
| Meta descriptions | ✅ | Unique description on every page, 70–165 characters, with a call to action or phone number |
| Header tags (H1, H2, H3) | ✅ | Exactly one H1 per page; H2 sections; H3 for cards and FAQ questions |
| Keyword placement | ✅ | Primary keyword in the title, H1, first paragraph, URL, alt text and internal anchor text |
| Image alt text | ✅ | Every image has alt text (decorative images use empty alt); descriptive file names; WebP + JPG |
| Internal linking | ✅ | Nav (Work, Services, Guides, About, Contact); footer links to every service and local page; services ↔ guides ↔ videos ↔ local pages; breadcrumbs |
| URL structure | ✅ | Short keyword URLs: `/services/wedding-invitation-video/`, `/guides/…/`, `/video-editing-chromepet/`, `/about/` |

## Off-page SEO
| Item | Status | Kit |
|---|---|---|
| Backlink building | 📝 | 3-tier plan, partner request message and a tracking sheet → `seo/05-backlinks-digital-pr.md` |
| Digital PR | 📝 | 4 story angles, a list of outlets and a ready press release → `seo/05` |
| Guest posting | 📝 | Search operators, pitch email, 6 topics and a finished sample article → `seo/06-guest-posting.md` |
| Brand mentions | 📝 | Credit line, tagging, Google Alerts, unlinked mentions → `seo/07` |
| Social signals | ✅ 📝 | Share buttons and rich previews on the site; profile list, bio, posting rhythm and captions → `seo/07` |

## Technical SEO
| Item | Status | What's done |
|---|---|---|
| Site speed (Core Web Vitals) | ✅ | Static HTML; WebP thumbnails; lazy-loaded images with width and height (no layout shift); deferred scripts; the 3D scene runs only while on screen; font `display=swap`; preconnect and dns-prefetch. Check in PageSpeed Insights |
| Mobile-friendliness | ✅ | Responsive at 375px and up, no sideways scrolling, large tap targets, mobile menu |
| XML sitemap & robots.txt | ✅ | `sitemap.xml` with pages, images and videos (36 URLs); `robots.txt` with the sitemap and AI bots allowed; `/seo/`, `/tools/` and `/data/` blocked |
| Canonical URLs | ✅ | Self-referencing canonical, plus hreflang en-IN and x-default, on every page |
| Schema markup | ✅ | ProfessionalService/LocalBusiness (address, geo, map, area served), WebSite, WebPage, AboutPage, CollectionPage, Service, Article, FAQPage, VideoObject, BreadcrumbList, ItemList, Speakable |
| Crawling & indexing | ✅ 👤 | Static crawlable HTML, 404 page, IndexNow key and `tools/indexnow.py` (Bing). **You:** add the site to Google Search Console and Bing Webmaster Tools, paste the verification codes into `business.gscVerification` / `bingVerification`, rebuild, then submit `sitemap.xml` |
| HTTPS security | ✅ | GitHub Pages enforces HTTPS (confirmed on); referrer policy meta; all embeds use https |

## Local SEO
| Item | Status | What's done |
|---|---|---|
| Google Business Profile | 📝 👤 | Paste-ready name, categories, 744-character description, services, posts and Q&A → `seo/02`. Only you can verify it |
| Local citations | 📝 | 16 directories in priority order → `seo/03-local-citations-nap.md` |
| NAP consistency | ✅ | One NAP block in the footer, contact section, `/about/`, local pages and schema on every page |
| Reviews management | 📝 | Request messages in English and Tamil, reminder, reply templates for every star rating → `seo/04-reviews.md` |
| Local landing pages | ✅ | Chromepet, Tambaram, Pallavaram and Chennai, each with its own content, areas served, local FAQs and schema |
| Geo signals | ✅ | `geo.region` IN-TN, `geo.position`, `LocalBusiness` geo and `hasMap` |

## AI search (GEO / AEO)
| Item | Status | What's done |
|---|---|---|
| Recommended by AI assistants | ✅ 📝 | Entity page, `llms.txt`, `llms-full.txt`, consistent facts; monthly prompt check → `seo/08` |
| ChatGPT visibility | ✅ 👤 | GPTBot and OAI-SearchBot allowed; Bing indexing via IndexNow. **You:** Bing Webmaster Tools |
| Gemini & AI Overviews | ✅ 👤 | Google-Extended allowed; FAQ, Article and Speakable schema; **you:** Google Business Profile and reviews |
| Perplexity citations | ✅ | PerplexityBot allowed; answer-first guides with clear headings |
| Answer-ready content | ✅ | 7 guides, each opening with a "Quick answer", plus 40+ FAQs with schema |
| Entity & brand signals | ✅ 📝 | `/about/` fact sheet, one `@id` for the business, `sameAs` (add every new profile URL) |

## Your next actions, in order
1. 👤 **Google Business Profile**: follow `seo/02`. Then paste the profile link into `business.gbpUrl` and the review link into `business.reviewUrl`.
2. 👤 **Google Search Console** (search.google.com/search-console): add a URL-prefix property `https://suryasrs652.github.io/ds-creative-studio/`. Choose *HTML tag*, and paste only the `content="…"` value into `business.gscVerification`. Rebuild, push, click Verify, then submit `sitemap.xml`.
3. 👤 **Bing Webmaster Tools**: import from Search Console (one click), or use the `msvalidate.01` code in `business.bingVerification`. Submit the sitemap.
4. Set **opening hours** and **price range** in `data/site.json` if you want them shown.
5. Replace the approximate map point in `business.geo` with your exact pin (Google Maps → long-press → copy the coordinates).
6. Work through the citations (`seo/03`), then ask every client for a review (`seo/04`).
7. Every month: add one guide to `data/guides.json`, add new work to `films`, and run the AI prompt check (`seo/08`).

## The Agent Nisha video
YouTube still requires sign-in to watch it (it's age-restricted), so Google can't index it. In YouTube Studio, set the audience to *Made for kids* or remove the restriction, then add the real length to `films[].dur`.

## Custom domain (recommended)
A domain such as `dscreativestudio.in` builds a stronger brand than a `github.io` address. Point it at GitHub Pages, change `business.url`, rebuild, and update every profile.
