# DS Creative Studio — SEO plan

What is already built into the site, and what you need to do outside it.
Everything on the site is generated from **`data/site.json`** by **`python tools/build.py`** — edit the JSON, run the script, upload the folder.

---

## ⚠ Do these 3 things first

| # | Task | Where |
|---|------|-------|
| 1 | Replace the placeholder domain `https://www.dscreativestudio.in` with your real domain, then rebuild | `data/site.json` → `business.url` |
| 2 | Add your studio address, city, PIN code, map coordinates, opening hours and price range, then rebuild | `data/site.json` → `business.address`, `geo`, `openingHours`, `priceRange` |
| 3 | Fix the **Agent Nisha** video on YouTube: it currently says "sign in to confirm your age", so it won't play when it's embedded and Google can't index it. In YouTube Studio set *Audience → Made for kids* or remove the age restriction. Then put the video's real length into `films[].dur` | YouTube Studio |

---

## 1. Image SEO ✅ built
- Descriptive file names: `assets/films/sandhiya-suhaas-wedding-invitation.jpg` instead of a video ID.
- Written alt text for every thumbnail that describes the subject and service (`films[].alt`).
- `width`/`height` on every image (no layout shift), `loading="lazy"` and `decoding="async"`.
- Image sitemap entries for every thumbnail (inside `sitemap.xml`).
- 1200×630 Open Graph share image (`assets/og-image.jpg`), favicon, Apple touch icon and 192/512 app icons.
- **You:** use descriptive file names for any new photo you add, and compress it under 200 KB (e.g. squoosh.app → WebP).

## 2. Video SEO ✅ built
- A **separate watch page for every video** (`/work/<slug>/`) with the video as the main content, its title as the H1, a description, length, format and date. This is what lets Google show your *own* site in video results, not only YouTube.
- `VideoObject` schema on each watch page (name, description, thumbnail, uploadDate, duration, embedUrl).
- Video sitemap (`<video:video>` tags in `sitemap.xml`).
- `og:video` tags so links shared on social apps show a playable preview.
- **You (on YouTube):**
  - Put your website link in the first line of every video description, e.g. *"Order your own video → https://yourdomain/services/kids-birthday-video/"*.
  - Make one playlist per service ("Wedding invitation videos", "Kids birthday videos" …).
  - Use clear titles that people search for, e.g. *"Wedding Invitation Video | Sandhiya & Suhaas | Cinematic E-Invite"*.
  - Upload custom thumbnails and add chapters and captions (subtitles) — captions are text Google can index.
  - Fill in the channel's *About*: the website link, phone number and email.

## 3. Content SEO ✅ built
- 7 service landing pages, each aimed at a search phrase people actually type:
  `amazon product video`, `wedding invitation video`, `kids birthday video`, `birthday video for her / him`, `lyric video`, `tribute / memorial video`.
  Each one has an intro, a "what's included" list, examples and its own FAQs.
- 15 video pages with unique descriptions.
- **You:** add 1–2 new pieces a month. Easiest wins:
  - Every new client video → add it to `films` in `site.json` (with the client's permission) → rebuild.
  - Short guides, e.g. *"What to send us for a wedding invitation video"*, *"10 kids birthday video theme ideas"*, *"Tribute video music ideas in Hindi and Tamil"*.

## 4. On-page SEO ✅ built
- Unique `<title>` (under about 65 characters) and meta description on every page.
- One H1 per page; H2/H3 headings in order; the brand name sits inside the home page H1.
- Clean URLs (`/services/wedding-invitation-video/`) and breadcrumbs (visible on the page and as schema).
- Internal links: home → services → videos → related videos; service links in the footer.
- Canonical tags, `hreflang` (en-IN), Open Graph and Twitter cards, and a skip-to-content link.

## 5. Technical SEO ✅ built
- Static HTML — all text is in the page source, so crawlers don't need to run JavaScript to read it.
- `robots.txt` (blocks `/tools/` and `/data/`, points to the sitemap) and `sitemap.xml` covering pages, images and videos.
- A `404.html` page, a `site.webmanifest`, and `max-image-preview:large` in the robots meta.
- The 3D scene only runs while the hero is on screen. Scripts are deferred or loaded as modules, fonts use `display=swap`, and images are lazy-loaded.
- **You, after going live:**
  1. Host on Netlify, Vercel or Cloudflare Pages with HTTPS, and pick either `www` or the bare domain (redirect the other).
  2. Add the site to **Google Search Console** and **Bing Webmaster Tools** → submit `https://yourdomain/sitemap.xml`.
  3. Test pages with Google's **Rich Results Test** and **PageSpeed Insights**.
  4. Set your host to serve `404.html` for missing pages.

## 6. AEO — Answer Engine Optimisation ✅ built
- An FAQ section on the home page and on every service page, marked up with `FAQPage` schema.
- Answers are short and lead with the direct answer, so they can be lifted into featured snippets and voice answers.
- Questions match real searches: "What is a tribute video?", "Can a wedding invitation video be shared on WhatsApp?", "What is a birthday entry video?"
- **You:** when clients keep asking the same question on WhatsApp, add it to `faqs` in `site.json`.

## 7. GEO — Generative Engine Optimisation (ChatGPT, Gemini, Perplexity, Claude) ✅ built
- **`/llms.txt`** — a plain-text summary of the studio: key facts, services, portfolio and FAQ, with links.
- `robots.txt` explicitly allows GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, Google-Extended, Applebot-Extended and Bingbot.
- A clear entity definition ("DS Creative Studio is a video editing and production studio that …"), written the same way everywhere (site, schema, llms.txt).
- `Organization` schema with `sameAs` (YouTube) and `knowsAbout`.
- **You:** AI tools trust brands that other sites mention. The off-page and local steps below are what feed them. Use exactly the same name, phone and description everywhere.

---

## 8. Local SEO — your to-do list
1. **Google Business Profile** (most important) — business.google.com
   - Name: *DS Creative Studio*. Category: **Video editing service**; extra categories: *Video production service*, *Wedding videographer* (only if you shoot weddings).
   - If you have no shop clients visit, choose *service-area business* and list the cities you serve.
   - Add the phone, website, opening hours, every service with a description, 20+ photos/thumbnails and your logo.
   - Post weekly (a new video or offer) and upload short clips under *Videos*.
2. **Keep your name, address and phone (NAP) exactly the same everywhere:** `DS Creative Studio · +91 63834 50233 · spilanth78@gmail.com`.
3. **Reviews:** after each delivery, send happy clients your Google review link on WhatsApp. Reply to every review. Aim for 20+ reviews. (Don't put reviews on the website until they're real.)
4. **Local directories** (free listings): Justdial, Sulekha, IndiaMART, Bing Places, Apple Business Connect, Facebook Page, Instagram Business. For weddings: WedMeGood, WeddingWire India, ShaadiSaga.
5. After you add the address to `site.json`, rebuild — the schema, footer and llms.txt update automatically. Add a Google Maps embed only if clients visit you in person.

## 9. Off-page SEO — your to-do list
- **Social profiles** linking to the site (each one: add the URL to `business.sameAs` in `site.json` and rebuild): Instagram, Facebook, LinkedIn, Pinterest (great for wedding and birthday ideas), Behance (product ads).
- **Reels / Shorts with the website in the bio** — post every new video in vertical format.
- **Backlinks:**
  - Ask the singers, families and brands you work with to credit and link "Video by DS Creative Studio".
  - Contribute "video idea" articles to wedding and parenting blogs.
  - Get listed in "best video editors in <your city>" posts.
  - Answer questions on Quora and Reddit about birthday, wedding and tribute videos, linking to the relevant FAQ page.
- **Partnerships:** event planners, photographers, cake shops, banquet halls and Amazon-seller agencies — swap referral links.
- **Avoid:** buying links, link farms, and copying other studios' text.

## 10. Measure (monthly)
| What | Where | Goal |
|------|-------|------|
| Impressions and clicks per page | Google Search Console | growing month on month |
| Search phrases you appear for | Search Console → Queries | service phrases in the top 10 |
| Google Business calls and direction requests | Business Profile → Performance | growing |
| WhatsApp enquiries that mention the website | Ask "how did you find us?" | — |
| Core Web Vitals | PageSpeed Insights | all green |
