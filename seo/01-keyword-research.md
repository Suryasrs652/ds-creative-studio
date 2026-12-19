# Keyword research and keyword map

Market: India (English, with Tamil and Hindi variants). Location focus: Chromepet → Tambaram → Pallavaram → Chennai → India.
Volumes are not included: the keyword tool connected to this project had no credits left. The keywords are grouped by **search intent** and **business value**, and each group is assigned to **one page**, so pages don't compete with each other. Check volumes free in Google Keyword Planner (Google Ads → Tools → Keyword Planner → "Get search volume", location India / Chennai) and in Search Console → Performance once the site has data.

Priority: **A** = money keyword (someone ready to order), **B** = research keyword (feeds guides and AI answers), **C** = brand or local support.

## Keyword map: one primary keyword per page

| Page | Primary keyword | Secondary keywords | Intent | Priority |
|---|---|---|---|---|
| Home `/` | video editing studio in Chennai | video editing services Chennai, video editor Chennai, cinematic video editing, DS Creative Studio | Commercial / brand | A |
| `/video-editing-chromepet/` | video editing studio Chromepet | video editing near me (Chromepet), video studio Chromepet, birthday video Chromepet | Local | A |
| `/video-editing-tambaram/` | video editing Tambaram | birthday video Tambaram, wedding invitation video Tambaram, video editor Selaiyur | Local | A |
| `/video-editing-pallavaram/` | video editing Pallavaram | video editing Pammal, product video Pallavaram | Local | A |
| `/video-editing-chennai/` | video editing services Chennai | Tamil wedding invitation video Chennai, birthday video maker Chennai | Local | A |
| `/services/amazon-product-video/` | Amazon product video | product ad video, product video editing, product showcase video, AI product video, AI video ads, Amazon listing video | Transactional | A |
| `/services/wedding-invitation-video/` | wedding invitation video | digital wedding invitation video, marriage invitation video, save the date video, engagement invitation video, wedding teaser, anniversary video, e-invite video | Transactional | A |
| `/services/kids-birthday-video/` | kids birthday video | birthday invitation video, 1st birthday invitation video, birthday entry video, kids birthday video maker | Transactional | A |
| `/services/birthday-video-for-her/` | birthday video for wife | birthday video for her, girlfriend, mom; birthday surprise video | Transactional | A |
| `/services/birthday-video-for-him/` | birthday video for husband | birthday video for him, boyfriend, dad; birthday wishes video | Transactional | A |
| `/services/lyric-music-video/` | Tamil lyric video | lyric video maker, lyric video, music video editing | Transactional | A |
| `/services/tribute-memorial-video/` | tribute video | memorial video, death anniversary video, shraddhanjali video, condolence video, in loving memory video | Transactional | A |
| `/guides/wedding-invitation-video-checklist/` | what to send for wedding invitation video | wedding invitation video details, how long wedding invitation video | Informational | B |
| `/guides/kids-birthday-video-theme-ideas/` | kids birthday video theme ideas | 1st birthday video ideas, birthday invitation video ideas | Informational | B |
| `/guides/amazon-product-video-guide/` | how to make Amazon product video | Amazon product video length, product video ideas | Informational | B |
| `/guides/how-to-make-a-tribute-video/` | how to make a tribute video | memorial video ideas, how many photos for tribute video | Informational | B |
| `/guides/birthday-video-ideas-for-wife-husband/` | birthday video ideas for wife | birthday video ideas for husband, surprise birthday video ideas | Informational | B |
| `/guides/lyric-video-vs-music-video/` | lyric video vs music video | what is a lyric video | Informational | B |
| `/guides/custom-video-cost-factors/` | video editing price | wedding invitation video price, birthday video cost | Commercial research | B |
| `/about/` | DS Creative Studio | DS Studio, DS_CREATIVE_STUDIO, video studio Chromepet | Brand / entity | C |

## Tamil and Hindi variants (use in YouTube titles, captions and Instagram)
- கல்யாண அழைப்பிதழ் வீடியோ (wedding invitation video)
- பிறந்தநாள் வீடியோ (birthday video)
- அஞ்சலி வீடியோ (tribute video)
- तस्वीरों से श्रद्धांजलि वीडियो (tribute video from photos)
- जन्मदिन वीडियो (birthday video)

## Where each keyword is placed on the site
- **Title tag:** the primary keyword comes first, then "| DS Studio" or "| DS Creative Studio" (under 65 characters).
- **H1:** the primary keyword in natural language.
- **First 100 words:** the primary keyword appears in the lead or intro.
- **H2/H3:** secondary keywords as section headings and FAQ questions.
- **URL:** the primary keyword in the slug (`/services/wedding-invitation-video/`).
- **Image alt text and file names:** the service keyword plus a description of the scene.
- **Internal links:** anchor text uses the target page's keyword (for example "Wedding & Anniversary videos in Tambaram").

## Next keywords to target (new guides or pages)
1. "60th birthday video for parents" (shashtiabdapurthi video)
2. "baby shower invitation video" (valaikaapu / seemantham invitation)
3. "housewarming invitation video" (griha pravesam)
4. "puberty ceremony invitation video" (manjal neerattu vizha)
5. "corporate event video editing Chennai"
6. "Instagram Reels editing services"

Each needs its own page or guide. Add it as a guide in `data/guides.json`, or as a new service in `data/site.json`, then run `python tools/build.py`.
