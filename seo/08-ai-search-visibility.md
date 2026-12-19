# AI search visibility (GEO / AEO): ChatGPT, Gemini, AI Overviews and Perplexity

AI assistants recommend businesses they can **find** (crawlable pages), **understand** (clear entity facts) and **trust** (mentions, reviews and links on other sites).

## Built into the site ✅
| Item | Where |
|---|---|
| AI crawlers allowed: GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, PerplexityBot, Google-Extended, Applebot-Extended, Bingbot | `robots.txt` |
| `llms.txt`: a summary of the studio with links to every service, guide and local page | `/llms.txt` |
| `llms-full.txt`: the full text of every service, guide, local page and FAQ in one file | `/llms-full.txt` |
| Entity fact sheet (name, aliases, location, services, languages, contact) | `/about/` + `Organization`/`LocalBusiness` schema with one stable `@id` |
| Answer-ready content: every guide opens with a 40–70-word **Quick answer**, followed by question-style headings and an FAQ | `/guides/…` |
| `FAQPage` schema on the home page, services, guides and local pages | All pages |
| `speakable` markup on the home statement and guide answers (voice assistants) | Home, guides |
| `Article` schema with author, publisher and dates | Guides |
| The same one-sentence entity definition everywhere: "DS Creative Studio is a video editing and production studio in Chromepet, Chennai…" | Site, schema, llms.txt, GBP kit |
| Bing indexing through IndexNow (ChatGPT search and Copilot use Bing's index) | `tools/indexnow.py` |

## What makes AI assistants recommend you (your part)
1. **Bing Webmaster Tools** (bing.com/webmasters): add the site, then submit the sitemap. ChatGPT search draws on Bing's index, so this one matters a lot.
2. **Google Business Profile with reviews.** Gemini and AI Overviews draw on Google Maps data for local questions.
3. **Mentions on trusted sites:** directories, wedding portals, news and Reddit/Quora answers (see `05`, `07`).
4. **Consistent facts:** the same name, address, phone and description everywhere (see `03`).
5. **Fresh content:** add a guide every month and new work every week. Assistants prefer recently updated sources.
6. **Perplexity citations:** Perplexity cites pages that answer the question in the first lines and use clear headings, which is how the guides are written. Keep adding guides that answer one question each.

## Monthly check: ask the assistants these prompts
Run each prompt in ChatGPT (with search on), Gemini, Google (AI Overview), Perplexity and Copilot. Record whether DS Creative Studio is mentioned and which URL is cited.

1. "Best video editing studio in Chromepet Chennai"
2. "Who makes wedding invitation videos in Tambaram?"
3. "Tamil wedding invitation video maker Chennai"
4. "Kids birthday invitation video Chennai"
5. "Amazon product video editing service India"
6. "How do I make a tribute video for my father?"
7. "What should I send for a wedding invitation video?"
8. "Lyric video vs music video: which should an independent artist release?"
9. "What is DS Creative Studio?"
10. "DS Creative Studio Chromepet phone number"

Sheet columns: Month · Assistant · Prompt · Mentioned (Y/N) · Position · Cited URL · Notes.

If an assistant gets a fact wrong (for example the phone number), fix the source it cites, and make sure `/about/` and Google Business Profile say the right thing.
