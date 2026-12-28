# Niche pack: igaming

For accounts whose profile says `niche_pack: igaming` (B2B talk about the gambling industry: operators, payments,
licensing, compliance). Checkers read `pack.json`; agents read this file. Was Constitution C7 (moved here, D-27).

1. **B2B only, never consumer gambling.** No call to play, bet or deposit; no bonus or promo codes; no odds, tips or
   win promises; no casino or betting brand promotion. Blocked phrases and hashtag families: `pack.json`
   (`blocked_phrases`, `blocked_hashtag_regex`, `compliance`). A FAIL blocks the post.
2. **18+.** Content is for adults in the industry; when a post mentions casino, betting, gambling, sportsbook or
   wager, it carries one of the disclaimers ("18+", "industry discussion", "not gambling advice").
3. **Hooks name the industry topic** (operators, payments, licensing ...), never consumer play words
   (`hooks.topic_words_regex` / `hooks.consumer_words_regex`; script_check WARNs).
4. **Platform policies.** Meta and Google restrict gambling content and ads: no paid promotion of gambling, no
   targeting under 18, no links to gambling sites. LinkedIn and YouTube treat B2B industry talk as normal business
   content when rule 1 holds.
5. **Country law.** Gambling law differs by country; read `legal_notes` (for example `INDIA_LAW.md`) for each country
   in the account's `audience_regions`, and ask CUE (who asks the owner) when in doubt.
