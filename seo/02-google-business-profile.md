# Google Business Profile: setup kit

Only you can create and verify the profile: Google sends the verification to you by phone, video or post. It takes about 20 minutes to fill in, then verification takes a few days.

## Steps
1. Go to **business.google.com**, sign in with the Google account you want to own the profile (use the studio Gmail), and choose **Add business**.
2. Paste the details below **exactly**, so the name, address and phone (NAP) match the website.
3. Choose **"I deliver goods and services to my customers"** and **also** show the address, because you have a studio clients can visit. If clients don't visit, hide the address and list service areas only.
4. Verify (usually a short video of the location and the signboard or work setup).
5. After verification:
   - Copy the profile link and paste it into `data/site.json` → `business.gbpUrl`.
   - Copy the **"Ask for reviews"** link and paste it into `business.reviewUrl`.
   - Run `python tools/build.py` and push. The footer and schema then link to Google.

## Paste-ready fields

**Business name:** DS Creative Studio
(Use only the real name. Adding keywords such as "Video Editing Chennai" to the name breaks Google's rules and can get the profile suspended.)

**Primary category:** Video editing service
**Additional categories:** Video production service · Wedding videographer (only if you film weddings) · Advertising agency (for product ads) · Graphic designer

**Address:** GLN Residency, Chromepet, Chennai, Tamil Nadu 600044
**Service areas:** Chromepet, Tambaram, Pallavaram, Pammal, Selaiyur, Chennai, Tamil Nadu
**Phone:** +91 63834 50233
**Website:** https://suryasrs652.github.io/ds-creative-studio/
**Appointment link:** https://wa.me/916383450233
**Hours:** set your real hours (for example Mon–Sat 10:00–20:00). Then add them to `business.openingHours` in `data/site.json` as `Mo-Sa 10:00-20:00`.

**Description (744 characters):**
> DS Creative Studio is a video editing and production studio in Chromepet, Chennai. We create cinematic wedding invitation and save-the-date videos, anniversary films, kids birthday invitations and entry videos, birthday surprise videos for her and him, Tamil lyric and music videos, heartfelt tribute and memorial videos, and Amazon product videos and AI-powered product ads for brands and online sellers. Every video is scripted, edited and colour graded with care, in Tamil, English or Hindi, and delivered in WhatsApp, Instagram Reels, YouTube Shorts and widescreen formats. Order on WhatsApp: share the occasion, date and photos, and we reply with an idea, timeline and quote. Design with purpose.

**Services (add each one with a one-line description):**
Wedding invitation video · Save-the-date video · Anniversary video · Kids birthday video · Birthday invitation video · Birthday video for her · Birthday video for him · Tamil lyric video · Music video editing · Tribute and memorial video · Amazon product video · AI product ad · Instagram Reels editing

**Products (optional, use thumbnails from `assets/films/`):** one product per service, each linking to its service page.

**Attributes:** Online appointments · Onsite services (only if true) · Language: Tamil, English, Hindi

## Photos to upload (minimum 10)
- Logo (`assets/icon-512.png`) and cover image (`assets/og-image.jpg`)
- 8+ work thumbnails from `assets/films/`
- 2–3 real photos of the workspace or you at work (Google trusts real photos most)
- Add 1–2 new photos every week

## Weekly Google posts (copy and adapt)
1. **New work:** "A Garden of Forever 🌸 — a cinematic wedding teaser for a Chennai couple. Want your own invitation video? WhatsApp +91 63834 50233." → button: *Learn more* → wedding service page.
2. **Offer:** "Book your wedding invitation video 30 days before the date and get a free WhatsApp status version." Only post offers you really honour.
3. **Guide:** "What to send for a wedding invitation video — our checklist" → link to the guide.
4. **Seasonal:** Diwali, Pongal, Valentine's Day, Mother's Day, the wedding season (Thai and Aavani months).

## Q&A (post these yourself, then answer them)
- *Do you make Tamil wedding invitation videos?* Yes — in Tamil, English or both, ready for WhatsApp.
- *Can I order without visiting?* Yes, everything can be done on WhatsApp.
- *How fast can you deliver a birthday video?* Usually within a few days; tell us the date when you first message us and we will plan around it.
- *Do you make videos from photos only?* Yes, photos, clips or AI-generated scenes.
