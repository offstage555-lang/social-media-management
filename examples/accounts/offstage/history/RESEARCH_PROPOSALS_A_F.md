# Research proposals (Parts A-F) and their status

Copy of the owner's approval list (Claude Doc, 19-20 Dec 2026). On 24 Dec 2026 the owner said to teach all of it to the Instagram team; Instagram items are applied in `03_Instagram/rules/` and skills. Items marked for a lawyer or the owner's decision stay out until he decides. Other platforms use this list when their teams are built.


## Kaise approve karna hai

Har badlav ka ek ID hai (jaise IG-C ya G4). Chat mein likh dijiye: **“sab approve”**, ya **“sab approve, IG-J aur G10 nahi”**, ya kisi ID par yahin comment kijiye. Jo approve hoga sirf wahi repo mein jayega, tests ke saath. Baaki kuch nahi badlega.

Kuch cheezein sirf aapke faisle ki hain (Part C). Woh research ka nateeja nahi, aapki marzi hain.

**Research kitni hui (19 Dec 2026):**

| Platform | Agents | Videos poore padhe (transcript) | Titles scan | Likhe hue source |
| --- | --- | --- | --- | --- |
| YouTube | 4 | lagbhag 96 | 800+ | 19 YouTube Help pages + data studies |
| Facebook | 3 | lagbhag 60 | 540+ | 73 (zyadatar Meta ke apne pages) |
| Instagram (naya) | 2 | 44 | 330+ | 23 |
| LinkedIn | 3 | lagbhag 68 (360+ titles scan, 53 likhe source: LinkedIn Help, Legal, API docs + data studies) | - | - |
| GitHub + Claude skills | 2 | - | 69 repos/skills check | READMEs, licenses |

Saboot ka darja: **Official** = platform ka apna source, **Creator-tested** = creator ke apne numbers, **Opinion** = sirf raay. Opinion wali cheezein niyam nahi, test banti hain.

## Part A: Instagram skills mein badlav (IG-A se IG-L)

Nayi research se 43 sujhaav aaye, jinhe 12 packages mein joda hai. Sabse zaroori: **IG-D (iGaming safety)**, **IG-C (reel ki length)** aur **IG-E (Trial Reels)**, kyunki inme hamare abhi ke niyam galat ya kamzor nikle.

| ID | Badlav | Kyun (saboot) | Darja | Files |
| --- | --- | --- | --- | --- |
| IG-A | Hook se pehle format aur angle chunna; hook ka formula (context line, phir “but” line, phir ulta mod); text hook 3-7 bold shabd, padhne layak der tak screen par; pehle frame ki 5-point checklist; send reason script se pehle | Brock Johnson, Kallaway, heyDominik, Build Your Tribe (2026); Mosseri: sends non-followers ki reach ke liye sabse zaroori | Creator-tested + Official (sends) | ig-22, ig-03, PLAYBOOK §2 |
| IG-B | Retention: 5 aur 10 second par kitne log ruke, yeh naapna; reel ki length ke hisaab se watch-time target; skip rate apne median se judge karna (fixed 50% nahi); retention graph se dobara katne ka “do plateau” niyam | heyDominik (saikdon accounts ka data), Jamie Brindle (90 din mein 4.19 crore views) | Creator-tested | ig-11, ig-22, ig-10, metrics\_calc |
| IG-C | **Reel ki length:** default 30-60 s (target 45-60 s); achhi kahani ho to 60-90 s; 90-180 s sirf test ke roop mein, retention pass hone par. Abhi script spec mein 20-45 s likha hai, jo galat hai | Socialinsider 97.7 lakh reels (Jan-Jun 2026): 45-60 s sabse zyada engagement; Metricool; hamari apni facts file F14 | Creator-tested, bade data par | ig-22, PLATFORM\_FACTS F14 |
| IG-D | **iGaming safety:** pehle 5 second mein B2B shabd bolna aur dikhana (operators, payments, licensing); frame mein casino ka saamaan, chips, slot ya betting app nahi; hook mein “bet, jackpot, odds” nahi; acronym pehli baar poora. Checker in shabdon ko pakdega | Instagram bole gaye shabd, screen ka text aur frame ki cheezein padhkar audience chunta hai (heyDominik case, Mosseri ke bayan se mel khaata) | Creator-tested + Official se mel | PLAYBOOK §9, ig-22, ig-27, checker |
| IG-E | **Trial Reels:** har version mein hook dobara record karna ya pehla shot badalna; sirf text badalna ya video mirror karna ab nahi chalega; 3 jaanch: skip rate, end tak retention, phir shares. “Din mein 5 trial reels” wala niyam hatana | Mosseri (Nov 2026): ek hi reel ke trials par sakhti | Official | PLAYBOOK §5, ig-22 |
| IG-F | Podcast clip ka dhaancha (sawaal, sabse achha jawab, guest ki ek line ka nateeja); har 3-6 s par angle ya zoom badalna; 9:16 mein chehra upar ke hisse mein; captions ka style; recording aur export settings; jagah aur setting badalte rehna | 9 viral interview clips ki study, Jamie Brindle, Build Your Tribe | Creator-tested + Opinion | ig-22, clip-finder, editor brief |
| IG-G | Carousel: teen alag-alag hook, slide 2 doosra cover, faltu slides kaatna; hafte mein 2 carousel ka test | Kai creators + Metricool | Creator-tested | ig-22, ig-23 |
| IG-H | Caption line 1 aur CTA ka tareeka; dikhaye gaye logon aur companies ko tag karna, publish ke baad bhi Collab jodna; profile SEO (Instagram, Google, AI search) | Instagram Help + creators | Official + Creator-tested | ig-26, ig-27, ig-05 |
| IG-I | Taazgi: aadhe se zyada recommended content ek din se kam purana; timing ka 2 hafte ka test (Europe/UK + LatAm + North America); zyada volume Trial Reels se, main grid se nahi; ek niche par tike rehna | Meta Q2 2026, Mosseri | Official | ig-28, ig-19, PLAYBOOK |
| IG-J | Comment-to-DM ko “top tier” se hatakar “risk ke saath, sahi setup” banana; broadcast channel 500-1,000 followers ke baad | Mosseri ise “hack” kehte hain | Official | PLAYBOOK §7, ig-31 |
| IG-K | Stories: kya views maarta hai, kya daalna hai; Instagram ka naya lamba video feature (90 min tak, clips ke saath, 26 Oct 2026 se test) poore episodes ke liye | Instagram (2026) | Official | ig-25, ig-19 |
| IG-L | Platform facts update (22 tathya), account settings ki ek baar wali checklist, Insights ke naye rates, AI label ke design tools par asar; “reels ko series mein jodna” hataya gaya (28 Oct 2026) | Instagram Help, Meta | Official | PLATFORM\_FACTS, ig-07, DEPLOY |

**Pakka nahi, isliye sirf test:** “text flashing” par penalty (sirf ek creator ne kaha); 90-180 s reels ka faayda; speakers ke beech 1 second ka thehraav.

Har sujhaav ka poora saboot aur exact naya niyam research files mein hai (IG1\_craft.md, IG2\_growth\_distribution.md).

## Part B: GitHub aur Claude skills se kya jodna hai (G1-G12)

Kisi ka code seedha copy nahi hoga. Hum unke **tareeke aur niyam** apni files mein apne shabdon mein likhenge, source aur license ka naam ke saath. Sirf MIT, Apache-2.0 aur BSD license wale. Koi bhi script lagaane se pehle uska code padhkar security check hoga.

| ID | Kya jodenge | Kahan se (license) | Kis kaam aayega | Risk |
| --- | --- | --- | --- | --- |
| G1 | Install script ko kai files wali skills (folder) copy karna sikhana. Baaki sab ke liye zaroori | Anthropic skills ka format | Achhi skills apne references ke saath chal sakein | Kam |
| G2 | Script checker mein: 4 s se lamba beat, 3 s ke baad khatam hota hook, loop line nahi, screen ke safe zone se bahar text | Jakeschincariol instagram-agent-skill (MIT) | IG-22 scripts | Safe-zone ke pixel Meta ki guidance se check karne honge |
| G3 | Shared “brand review”: OFFSTAGE ki aawaz (hum kya hain, kya nahi), shabdon ki list, har platform ka tone, galti ki gambhirta, legal aur iGaming flags | Anthropic marketing plugin, brand-review (Apache-2.0) | Har post aapke paas aane se pehle | Kam |
| G4 | “AI jaisa likha” pakadne ke niyam (nakli contrast, khud poochkar khud jawab, har line alag, emoji bullets, dash ki bharmaar); checker mein seedhe wale | humanizer + social skill (MIT) | Scripts, captions, replies | Kam |
| G5 | Engagement ke sahi formula: saves aur shares per 1,000 reach (jode hue counts se), same format aur same umar ki posts se hi tulna, winner bolne se pehle kam se kam sample | marketingskills (MIT) | Analyst, growth report | Kam |
| G6 | Outlier research: har post ko us account ke apne median se bhaag dena; top patterns ek “swipe file” mein, jo hook aur script agents padhein | outlier skills (MIT) | Competitor research; YouTube aur LinkedIn mein bhi | Kam |
| G7 | Clip scoring: 5 cheezon par score (hook, akela samajh aaye, bhaav, value, nateeja); clip ka shuru aur ant shabd ya vakya ke khatam hone par | claude-shorts (MIT) | Clip finder (sabhi platforms) | Kam. Bahar ka koi model nahi, apna Whisper |
| G8 | Carousel ke 5 dhaanche (value stack, problem-saboot, list, ulti baat, step-by-step) | social skill (MIT) | IG carousel, baad mein LinkedIn documents | Kam |
| G9 | Cover aur thumbnail checker: text ka contrast, safe zone, sahi size, file size, asli frame (AI image nahi) | design skills (MIT) | IG covers, YouTube thumbnails | Kam |
| G10 | skill-creator se har nayi skill ke 3 test; ek guard jo kisi bhi agent ko publisher seedha chalane se roke | Anthropic (Apache-2.0, pehle se uplabdh) | Har platform | Guard laptop ki Claude settings mein jayega, aapki haan chahiye |
| G11 | Har publisher mein safety: default preview, sirf approval ke baad bhejna, sirf tay websites, token kabhi log mein nahi, har kaam ka audit log | 2 Instagram MCP servers (MIT) | Instagram, YouTube, Facebook, LinkedIn publishers | Kam |
| G12 | Naye platform teams ke liye: YouTube ke official code samples ke hisaab se apna upload aur analytics code; analytix ka dhaancha; openshorts ka clip pipeline design; facebook-mcp-server ki metrics list; LinkedIn ka official client pattern; YouTube SEO jobs ka batwara | Google, BSD/MIT repos | 04\_YouTube, 05\_Facebook, 06\_LinkedIn | LinkedIn ke liye API permission chahiye |

**Nahi lenge:** scraping tools (ScrapeCreators, Apify wale hisse), password se login karne wale (instagrapi, linkedin-api), LinkedIn browser bots (account ban ka khatra), unofficial transcript downloaders (youtube-transcript-api, yt-dlp), blotato (AGPL), bina license wale repos (remotion skills bhi), aur bahar audio bhejne wale video tools.

## Part C: Aapke faisle

Yeh research se tay nahi hote, aapki marzi aur aapka risk hai. Har ek par meri salah likhi hai.

| ID | Faisla | Meri salah | Kyun |
| --- | --- | --- | --- |
| C1 | **India ke Online Gaming Act par lawyer ki raay**, launch se pehle | Haan, zaroor | Act 1 May 2026 se laagu hai aur real-money games ke promotion par rok lagata hai, creators par bhi. B2B industry talk is daayre se bahar hai ya nahi, yeh sirf lawyer bata sakta hai |
| C2 | **YouTube par ek test episode**, jisme operators ke naam khabar ke roop mein hon, taaki pata chale woh 18+ hota hai ya nahi | Haan, pehle 1-2 episode | 18+ video bina login walon ko nahi dikhta aur thumbnail test band ho jaata hai. YouTube ke niyam saaf nahi kehte ki B2B news par yeh laagu hai |
| C3 | Comment mein keyword likhne par **auto-DM se link** (Instagram aur Facebook) | Sirf ek approved template, aur jab followers badhein tab. Shuru mein nahi | Mosseri ise “hack” kehte hain, aur Meta ki policy saaf nahi kehti ki yeh engagement bait hai ya nahi. Facebook par links ki seema ki wajah se yeh hi ek rasta hai |
| C4 | Naye followers ko **welcome DM** (Instagram) | Abhi nahi | Spam jaisa lag sakta hai; 500+ followers ke baad dekhenge |
| C5 | **Facebook par aapki personal profile** (Professional Mode) se bhi post, Page ke saath | Haan, hafte mein 2-3 | Kai creators ne paaya ki profile ki reach Page se kaafi zyada hai. Post aapki profile se jayegi, isliye har post par aapki haan |
| C6 | Facebook **Meta One** plan ($49-$499 mahina), links ki seema hatane ke liye | Nahi | Faisla D-05: koi kharcha nahi. Links Instagram, Events aur Groups se |
| C7 | Facebook par **chhota boost** test karna ki gambling ad maana jaata hai ya nahi | Nahi | Kharcha + gambling ads ke liye Meta ki likhit permission chahiye |
| C8 | YouTube **guests ko Collaborator** banana (jinka channel hai) | Haan, har guest | YouTube ki apni study: pehle hafte 25-30% zyada views. Guest ki haan pehle se (faisla D-10) |

## Part D: Main Manager aur YouTube, Facebook, LinkedIn teams ka plan

Har platform ka apna manager apni team ko IG Manager ki tarah poori tarah khud chalayega, aur sirf CUE (Main Manager) ko report karega. Aap sirf CUE se baat karoge.

### Dhaancha

```
Aap (record + approve)
  CUE, Main Manager (01_Main_Manager): ek report, ek calendar, saare platforms
    IG Manager  (03_Instagram)  ->  apni team, 33 jobs
    YT Manager  (04_YouTube)    ->  apni team
    FB Manager  (05_Facebook)   ->  apni team
    LI Manager  (06_LinkedIn)   ->  apni team
  Common teams (02_Common_Teams): video editing, design, shared research, shared code
```

**Har platform manager khud karega** (IG Manager jaisa): kaam ka schedule aur batwara, priority 1-6, har output ki quality check, galti se lesson, errors aur loops, har hafte upskill, naye account ka audit, apna workflow aur milestones. Khud na suljhe to CUE ko.

**CUE karega:** aapse ek hi report (Ho gaya / Karna hai / Kaise hoga / Dikkat / Agli video), ek episode ko saare platforms par baantna, platforms ke beech takraav suljhana, aur Claude usage ki seema sab platforms mein baantna.

### Har platform alag kyun (research se)

| Cheez | Instagram | YouTube | Facebook | LinkedIn |
| --- | --- | --- | --- | --- |
| Reach kya tay karta hai | Sends, watch time, likes per reach; taazgi | Viewer ki santushti, watch time, title+thumbnail; har viewer ki ranking alag | AI topic padhkar recommend karta hai; watch time, poora dekhna, shares (WhatsApp) | Pehle ghante ki baatcheet, padhne ka time, insaan ki profile |
| Sabse achha format | Reels 30-60 s, carousel | Poora episode + 6-15 min clips + Shorts | Reels, text posts (B2B ke liye) | PDF carousel, image, vertical clip |
| Kaun aage | Brand account | Channel | Page + aapki profile | Aapki profile (Page sirf 1.6% tak) |
| Caption / SEO | Line 1 mein keyword + hook | Title max 100 (target 60), description ki pehli line, chapters | Pehli 125 characters; Meta AI search | Pehli 140 characters ka hook, 900-2,200 characters |
| Hashtags | 0-2 | 2-3, sirf description mein | 0-3 | 0, max 3 |
| Mention / tag | Collab + tag | @ sirf description mein; guest Collaborator | Sirf Pages tag (App Review ke baad) | 1-3 asli log/companies; Collaborative Post (5 tak) |
| Links | Bio | Description, pinned comment | Mahine mein \~2 (seema) | Link card post ki akeli image na ho |
| Bada risk | Casino words/frame | Gambling policy: 18+, strike | Copy content, links | AI jaisa likha, engagement bait |

### Team aur jobs

Har platform ke liye IG jaisa hi: ek roster.json se saari job specs (Owner box + 15 sections), 5 common files aur tests. Lean agents (Option 2): manager, researcher, writer, analyst, community, auditor, aur platform ka khaas role (YouTube: packaging aur thumbnail; LinkedIn: founder ghostwriter).

### Posting ki asliyat (API)

- **YouTube:** official Data API se upload, publish time, thumbnail, chapters. Har din ki quota seema hai.
- **Facebook:** Page par Graph API se posts aur Reels (API se din mein 30 Reels, 3-90 s).
- **LinkedIn:** aapki apni profile par official “Share on LinkedIn” API se post ho sakta hai (koi bhi le sakta hai). Company Page par post aur uske numbers ke liye Community Management API chahiye, jo sirf registered company ko milti hai (business email + verified Page). API se schedule nahi hota, isliye runner khud time par bhejega. LinkedIn ki Help Center browser automation, bots aur AI agents ko website par kuch bhi karne se mana karti hai: hamare agents sirf research, draft aur analysis karenge, post aur comment sirf official API se. LinkedIn par gambling ke kisi bhi ad ki ijazat nahi, isliye sirf organic.
- Har jagah wahi niyam: aapki haan ke baad hi, exact version, emergency pause.

### Kram (har step par aapki haan)

1. **Shared core aur CUE:** runner, queue, approval, checker, builder aur sheet ko `02_Common_Teams` mein nikalna; CUE ko `01_Main_Manager` mein banana (sabka ek report).
2. **YouTube team:** plan, phir 3 sample jobs (aapki haan), phir baaki, dry-run.
3. **Facebook team:** wahi kram.
4. **LinkedIn team:** wahi kram.
5. Approved Part A aur B ke badlav Instagram mein, tests ke saath.

### Aapke sawaal (Part D)

| ID | Sawaal |
| --- | --- |
| D1 | YouTube channel pehle se hai? Kis naam se? |
| D2 | LinkedIn par kiski profile aage rahegi (aapki ya kisi aur ki)? |
| D3 | Episode ka link kahan jayega (website, YouTube, Spotify)? |
| D4 | Guest ko tag karne, Collab aur quote card ki permission kaun lega? (Instagram jaisa CUE aapse) |
| D5 | Facebook Page pehle se hai? |

D6 ka sawaal bhi: **kya OFFSTAGE ek registered company hai** (business email aur verified LinkedIn Page ke saath)? Isi se tay hoga ki Company Page ki API mil sakti hai ya nahi.

## Part E: Re-check ke nateeje

Pichhli research ki 28 kachchi baatein official sources se check hui: 12 pakki, 9 thodi alag, 5 ka official source nahi mila, 2 galat. Neeche sirf woh hain jo hamare niyam badalti hain ya pakki hokar zaroori hain.

| # | Baat | Nateeja | Hamare niyam mein kya likhein |
| --- | --- | --- | --- |
| E1 | YouTube API se upload ka kharcha 1,600 units, yaani din mein lagbhag 5 upload | Galat | Ab upload ka alag hissa hai: 1 unit, din mein 100 upload (Google quota page, 3 Dec 2026) |
| E2 | Instagram post/reel mein clickable link (Meta Verified test, lagbhag 10 mahine) | Galat | Link ke liye paid Meta One plan chahiye: mahine mein 8, 16 ya 24 link |
| E3 | Facebook par muft mein mahine ke 2 bahari link | Thodi alag | Paid plans mein post, reel aur comment teeno ke link gine jaate hain. Muft 2 wali baat sirf app notices se aati hai. Gambling-industry Page shayad yeh plan khareed hi na sake |
| E4 | Instagram reel export lagbhag 30 Mbps | Thodi alag | API se 25 Mbps se upar nahi jaata. API wale reels 20-24 Mbps par export hon |
| E5 | Trial Reels 200 followers se (professional account) | Pakki | Jaisa hai |
| E6 | YouTube kamai (YPP) 1 Feb 2027 se: 8,000 watch hours ya 2 crore Shorts views | Pakki | Jaisa hai |
| E7 | India Online Gaming Act 1 May 2026 se lagu | Pakki | Kisi bhi media mein khel ka prachaar: 2 saal tak jail ya ₹50 lakh jurmana. News ya B2B ki koi chhoot nahi. Har iGaming post compliance check se guzre |
| E8 | LinkedIn API ke niyam | Pakki | Jaisa hai: personal profile Share API se, Company Page ke liye registered company |
| E9 | Buffer API naye users ke liye, aur kahan post kar sakta hai | Pakki | Instagram, Facebook Pages, LinkedIn profile aur Page, YouTube: chaaron par Buffer se schedule hoga. **Superseded by D-20 (2026-12-23): scheduling goes through self-hosted Postiz, not Buffer.** |
| E10 | Awaaz ka level -14 LUFS | Thodi alag | Video ke liye -14 kaam ka number hai. Spotify -14 aur Apple -16 chhapte hain, YouTube aur Meta kuch nahi chhapte |

Poori 28 line ki table aur sources: research folder ki `V_verification.md` file. 10 baatein abhi bhi khuli hain, jaise LinkedIn ke mahine ke invite credits (250 ya lagbhag 50).

## Part F: Round 2 ke naye sujhaav

Round 2 mein 7 agents ne 196 naye video padhe (pichhle round ka koi nahi) aur 1 agent ne upar wala re-check kiya. Approve karne ke liye number likhiye, jaise “F1, F3 approve”. Zyaadatar saboot creators ki raay hai; jahan official source hai wahan likha hai. OFFSTAGE ka audience international hai (Europe/UK, LatAm, North America), India nahi: research aur plan usi hisaab se hain. India ke kanoon wali baatein sirf kanooni suraksha ke liye rakhi hain.

| # | Platform | Sujhaav | Saboot |
| --- | --- | --- | --- |
| F1 | Sab | Pakka niyam: kisi video ka bataya tool, extension ya form hamare accounts ko kabhi nahi chhuega (ek “monetization invite” video account hack ka tareeka sikha raha tha) | Suraksha |
| F2 | Sab | AI se bani har cheez par label; guest ki asli jaisi AI image kabhi nahi (Instagram 2 Dec 2026 se aisi image recommendations se bahar) | News + India IT Rules |
| F3 | Sab | Recording se pehle run sheet mein 3-5 clip moments; bhatka jawab ho to guest se 45 second mein dobara | Creator-tested |
| F4 | Sab | Release kram: din 1 Shorts/Reels, lagbhag din 7 lambe clips (comments aur “most replayed” se chune), bio link seedha naye episode par | Creator-tested |
| F5 | Sab | Captions ko iGaming naamon ki list se milao; auto 9:16 crop mein bolne wala frame mein hai, yeh check | Creator-tested |
| F6 | Sab | Har agent kaam saunpte waqt likhe: kya chahiye, kya check kiya, kis par shak; AI ki dohraayi galti ka sudhaar skill mein jaaye | Creator-tested |
| F7 | Sab | 2 tayyar episode hamesha bank mein; seasons mein plan | Creator-tested |
| F8 | Sab | 30 hook patterns ka hook bank (B2B iGaming) writer ki skill mein | Research |
| F9 | Sab | B2B video ki shuruaat: pehle 8 second khareedar ki dikkat, phir kise nuksaan aur kitna, phir wada aur brand | Creator-tested |
| F10 | Sab | Cold open har episode mein zaroori nahi; kamzor teaser ho to na lagao (pichhla niyam badlega) | Creator-tested |
| F11 | YouTube | Sirf apni recording ke clips; doosron ke content ke clips nahi (Oct 2026 update) | Creator reports |
| F12 | YouTube | Ek episode se 2-3 Shorts (pichhle 4-6 ki jagah); Shorts ko viewed rate, APV, engaged views aur naye subscribers se naapo; har Short apne 6-15 min clip se linked | 2 data studies |
| F13 | YouTube | Sawaal wale title kam; “Inside X”, “nobody talks about”, “After N years” jaise pattern zyada (pichhla iGaming Real Talk model badlega) | vidIQ study |
| F14 | YouTube | CTR har traffic source ka alag padho; chhote channel par A/B test ki jagah kai videos se seekho; achhe watch time par kam impressions wale purane video ka title/thumbnail badlo | Creator-tested |
| F15 | YouTube | Sponsored episode: branded content label, 18+; India mein block (India audience chahiye bhi nahi, aur Act ka khatra; vakeel ki raay ke baad) | YouTube Help |
| F16 | YouTube | Explainer format (ek saaf sawaal samjhao) ko numbered episode se zyada jagah | Case studies |
| F17 | YouTube | Teen naye skills: clip chunna, Short edit, Shorts report | Proposal |
| F18 | Instagram | Google Search Console mein Instagram account jodna (aapka kaam) | Google |
| F19 | Instagram | Profile: client wins highlight pehle, 3 pinned post (kaam, kahani, saboot), ek link | Creator-tested |
| F20 | Instagram | Best moment ke 2-3 version Trial Reels mein test, jeetne wala post; series ka naam aur “kiske liye” line | Creator-tested |
| F21 | Instagram | Saara content English mein, international audience ke liye; posting time target deshon ke hisaab se | Proposal |
| F22 | Facebook | Facebook ka maqsad brand aur leads, kamai nahi (US ke bahar payout bahut kam) | Creator data |
| F23 | Facebook | Sirf top 5-10% posts dobara, 30 din ke gap par; react karne walon ko Page invite; keyword comment par DM link | Creator-tested |
| F24 | Facebook | B2B leads: 3-5 min expert video par $5 roz, 25% dekhne walon ko aage videos (aapki haan ke bina koi kharcha nahi) | Case study |
| F25 | LinkedIn | Collaborative Post: guest invite se pehle exact text approve kare; guest post mein OFFSTAGE Page ka tag | Creator-tested |
| F26 | LinkedIn | Har post mein asli kahani, apna data ya asli photo; writer aapki awaaz ka doc rakhe, koi number banaya nahi jaayega | Creator-tested |
| F27 | LinkedIn | iGaming news par 24-48 ghante mein post, hafte mein zyada se zyada 2; har do hafte newsletter | Creator-tested |
| F28 | LinkedIn | LatAm ke liye kuch posts Portuguese/Spanish; ICE, SiGMA, SBC se pehle contacts garam karo | Creator-tested |
| F29 | LinkedIn | Link wali post ki reach par ek test (abhi pichhla niyam hi) | Proposal |

**Vakeel se pehle check:** guest ki post ko paise se boost karna, doosron ke clipping accounts, aur iGaming sponsor ke saath India mein koi bhi promotion.

**Nahi lenge:** connection request ya DM apne aap bhejna, engage karne walon ki list nikalna, cold DM ke liye kai accounts, aur Claude ko har kaam bina pooche approve karne ki chhoot.
