# Episode 06 — Manti Te'o and "Lennay Kekua". Naya Tuiasosopo (then known publicly as Ronaiah) is referred to by the name used at each time,
# with she/her for the present, as she identifies today. Diane O'Meara's photos are never shown.
# Sources: [DS] Deadspin, Burke & Dickey, Jan 16 2013 (as reported by NPR, ESPN, Fox Sports/AP, Poynter) · [ND] Notre Dame statement / Swarbrick
# [AP] AP Jan 30–Feb 1 2013 (Dr. Phil interview) · [CBS] CBS Jan 2013 · [NFL] NFL.com · [SI] SI · [NETFLIX] Untold: The Girlfriend Who Didn't Exist (2022)
# coverage: Salon, Daily Beast, Newsweek, Bustle, NY Post · [IBT] IBTimes · [NS] Nicki Swift (Merriam-Webster note)
from common import *

TITLE = "The Girlfriend Who Never Existed: The Manti Te'o Story"
B = 0
seg(B, "In the fall of twenty twelve, the most inspiring story in American sports was about a college linebacker and a girl who died.",
    CP("C_ND_NIGHT", mv="in"), p=0.4, m="pulse")
seg(B, "Manti Te'o was the heart of an undefeated Notre Dame team. In September, the story went, he lost his grandmother and his girlfriend within hours of each other. And he played on.",
    CP("C_MT_DSC1", mv="pl"), p=0.4)
seg(B, "TV networks told it. Newspapers told it. He finished second in the voting for the Heisman Trophy.",
    CP("C_NYCSM", mv="in"), p=0.4)
seg(B, "There was only one problem. The girlfriend never existed.",
    CARD("JANUARY 16, 2013", "She never existed.", None, "Deadspin, as reported by NPR and ESPN", "red"), p=1.0, m="silence")
seg(B, "No birth record. No death record. No funeral. The pictures belonged to a different woman who had never met him. And the voice on the phone belonged to someone he already knew.",
    CP("MT_NPR", mv="pl"), p=0.4, m="tension")
seg(B, "This is one of the strangest stories the internet ever produced. It made catfish a household word. It turned a college hero into a punchline overnight.",
    CP("MT_ESPN", mv="in"), p=0.4)
seg(B, "And for almost a decade, most people got it wrong.",
    CP("MT_SAL", mv="pl"), p=0.6)
seg(B, "Let's go back to Hawaii.",
    CARD("PART ONE", "The golden boy", None, None, "lime"), p=1.2, m="silence")

B = 1
seg(B, "Manti Te'o grew up in Laie, on the north shore of Oahu. A small town, a deeply religious family, and a lot of football.",
    CP("C_LAIE", mv="in", over="Laie, Hawaii", sub="Where Te'o grew up"), p=0.4, m="human")
seg(B, "He was one of the most sought-after high school recruits in the country. He chose Notre Dame, more than four thousand miles from home.",
    CP("C_LAIE_PT", mv="pl"), p=0.4)
seg(B, "By twenty twelve, his senior season, he was a star. A middle linebacker known for being everywhere on the field, and for being humble, polite and devout off it.",
    CP("C_MT_2010", mv="in"), p=0.4)
seg(B, "Notre Dame was having its best season in decades. Twelve wins, no losses. A spot in the national championship game against Alabama.",
    NUM("12–0", "Notre Dame's 2012 regular season", "AP · later vacated by NCAA sanctions", note="Later vacated for unrelated academic misconduct"), p=0.4)
seg(B, "His faith was a big part of his public image. He spoke openly about it. Teammates and coaches described him as a natural leader.",
    CP("C_MT_DSC2", mv="pl"), p=0.4)
seg(B, "And Te'o had a story that made people cry.",
    CP("C_ND_PANO", mv="pl"), p=0.6)
seg(B, "His girlfriend, the story went, was named Lennay Kekua. A Stanford student. Smart, beautiful, devoted to him.",
    CARD("THE STORY, 2012", "Lennay Kekua", "Described in 2012 coverage as a Stanford student", "Stanford Daily · Deadspin"), p=0.4)
seg(B, "Earlier that year, according to the story, she'd been badly hurt in a car accident. Then she was diagnosed with leukemia.",
    CP("MT_BR1", mv="in"), p=0.4)
seg(B, "In September twenty twelve, Te'o's grandmother, Annette Santiago, died. And within hours, he was told, Lennay died too.",
    TL("SEPTEMBER 2012", [("SAME DAY", "Grandmother dies"), ("HOURS LATER", "Told 'Lennay' died"), ("THAT WEEK", "He plays on")], 1, "AP · Deadspin, 2013"), p=0.4)
seg(B, "That week, he played anyway. And he played brilliantly. The way the story was told, he was playing for both of them.",
    CP("C_ND_2023", mv="pl"), p=0.4)
seg(B, "It's important to remember that part of this was real. His grandmother really did die that September. Whatever else was a lie, Te'o's grief for her was not.",
    CARD("WHAT WAS REAL", "His grandmother\nreally died.", None, None), p=0.6)
seg(B, "His father told the South Bend Tribune that the family had come to see Lennay as a future daughter-in-law. Sadly, he said, it wouldn't happen now.",
    PARA("OCT 2012", "Te'o's father: the family had seen her as a possible daughter-in-law.", "South Bend Tribune, as quoted by Bleacher Report"), p=0.4)
seg(B, "The national media ran with it. It was perfect. A grieving young man. A dead girlfriend. An unbeaten team. A Heisman campaign.",
    CP("C_MT_DSC2", mv="in"), p=0.4)
seg(B, "He finished second in the Heisman voting, behind Texas A and M's Johnny Manziel.",
    CP("C_NYCSM", mv="pl"), p=0.6)
seg(B, "There was just one thing that nobody in the national media checked. Whether Lennay Kekua had ever existed.",
    CARD("PART TWO", "The call", None, None, "red"), p=1.2, m="silence")

B = 2
seg(B, "Here's what Te'o, Notre Dame and later the person behind the hoax all said happened.",
    CP("MT_ABC7", mv="in"), p=0.4, m="tension")
seg(B, "Te'o had never met Lennay in person. Their whole relationship, over about two years, was phone calls, texts and messages online.",
    VS(("WHAT FANS BELIEVED", ["A girlfriend", "Met, dated, lost"]), ("WHAT IT ACTUALLY WAS", ["Calls · texts · DMs", "Never met in person"]), "AP, Jan 2013", hi="R"), p=0.4)
seg(B, "They talked on the phone for hours, sometimes late into the night. And there always seemed to be a reason they couldn't meet, or see each other on camera.",
    CP("MT_NS", mv="pl"), p=0.4)
seg(B, "On December sixth, twenty twelve, months after her supposed death, Te'o got a phone call. The voice on the line was the same voice he knew as Lennay's. And it said she was alive.",
    TL("THE UNRAVELING", [("SEP 2012", "'Lennay' dies"), ("DEC 6", "The call"), ("DEC 26", "He tells coaches"), ("JAN 16", "Deadspin")], 1, "Notre Dame · CBS · AP, Jan 2013"), p=0.4)
seg(B, "Te'o was stunned. Confused. He didn't know what was real anymore.",
    CP("MT_CBS3", mv="in"), p=0.4)
seg(B, "He was also weeks away from the biggest game of his life. And he made a decision that would haunt him. He kept quiet.",
    CP("C_ND_NIGHT", mv="pl"), p=0.4)
seg(B, "In interviews after the Heisman ceremony, he still talked about her. He later admitted he'd briefly lied, saying he'd been embarrassed and didn't know how to explain.",
    PARA("DEC 2012", "Te'o later admits he briefly lied about the girlfriend after the December call.", "CBS News, Jan 2013"), p=0.4)
seg(B, "Put yourself in his position for a second. You're twenty-one. You've told the whole country your girlfriend died. Now a voice you've talked to every night for two years says she didn't. Do you call a press conference? Before the national championship?",
    CP("C_MT_2010", mv="in"), p=0.5)
seg(B, "On December twenty-sixth, Te'o and his parents told Notre Dame's coaches. The university hired investigators.",
    TL("THE UNRAVELING", [("SEP 2012", "'Lennay' dies"), ("DEC 6", "The call"), ("DEC 26", "He tells coaches"), ("JAN 16", "Deadspin")], 2, "Notre Dame statement, Jan 16, 2013"), p=0.4)
seg(B, "On January seventh, twenty thirteen, Notre Dame played Alabama for the national title. It lost, badly. Forty-two to fourteen.",
    CP("C_BCS13", mv="in", over="Jan 2013", sub="BCS National Championship coverage"), p=0.4)
seg(B, "Nine days later, a sports website published the story that blew everything up.",
    CARD("PART THREE", "Deadspin", None, None, "red"), p=1.2, m="silence")

B = 3
seg(B, "On Wednesday, January sixteenth, twenty thirteen, at ten past four in the afternoon, Deadspin published a long investigation by two writers, Timothy Burke and Jack Dickey.",
    CP("MT_POY", mv="in", over="Jan 16, 2013 · 4:10 PM", sub="Deadspin publishes"), p=0.4, m="tension")
seg(B, "It said Lennay Kekua had never existed.",
    HEAD("Deadspin", "January 16, 2013", "Manti Te'o's Dead Girlfriend, The Most Heartbreaking And Inspirational Story Of The College Football Season, Is A Hoax", "Headline as widely reported, Jan 2013", hi_note=False), p=0.6)
seg(B, "Years later, the story would be described as one of the most important stories in the history of sports on the internet. Not because of football. Because a small website did the basic checking that big outlets had skipped.",
    CP("MT_BUS1", mv="pl"), p=0.4)
seg(B, "The reporters had looked for her everywhere. There was no record of her death. Her name wasn't in the Social Security death records, though Te'o's grandmother's was. Stanford had no record of her as a student.",
    LEDGER("WHAT DEADSPIN CHECKED", [("Death certificate", "none found", "Deadspin, via ESPN"), ("Social Security death index", "not listed", "Deadspin, via Bleacher Report"), ("Stanford records", "no record", "Deadspin, via Stanford Daily")], hi=None), p=0.4)
seg(B, "The photos of Lennay, they found, came from the social media accounts of a real woman in California. She had nothing to do with any of it.",
    CP("MT_GR", mv="pl"), p=0.4)
seg(B, "We're not going to show her photos. She was used without her knowledge, and she's been through enough.",
    CARD("A NOTE", "We won't show\nher photos.", "They were used without her knowledge", None), p=0.6)
seg(B, "Friends and relatives pointed the reporters to someone else. A twenty-two-year-old from California, known at the time as Ronaiah Tuiasosopo. A former high school football player, who had gone to school with the woman in the photos, and who knew Te'o.",
    CP("MT_ESPN", mv="in"), p=0.4)
seg(B, "Deadspin also reported something that would follow Te'o for years. A friend of Tuiasosopo's told them he was eighty percent sure Te'o was in on it, and that the girlfriend's death had been invented for publicity.",
    NUM("80%", "how sure one anonymous source said he was that Te'o was 'in on it'", "Deadspin, as reported by NPR", accent="red", note="This turned out to be wrong"), p=0.6)
seg(B, "Hold on to that number. It was wrong. But for a long time, a lot of people believed it.",
    CP("MT_NPR", mv="pl"), p=0.4)
seg(B, "That same evening, Notre Dame put out a statement. It said Te'o had been the victim of what appeared to be a hoax, by someone using the fictitious name Lennay Kekua.",
    PARA("JAN 16, 2013", "Notre Dame: Te'o was the victim of what appears to be a hoax by someone using the name Lennay Kekua.", "Notre Dame statement, Jan 16, 2013"), p=0.4)
seg(B, "Te'o released his own statement. He called it incredibly embarrassing to talk about, and said he'd developed an emotional relationship with a woman he met online, and that he'd been the victim of what was apparently someone's sick joke.",
    PARA("JAN 16, 2013", "Te'o: incredibly embarrassing; an emotional relationship with a woman he met online; a cruel hoax.", "Te'o statement, as widely reported (paraphrased)"), p=0.4)
seg(B, "The athletic director, Jack Swarbrick, held a press conference. He got emotional defending Te'o.",
    CP("MT_ABC7", mv="in"), p=0.4)
seg(B, "But the internet had already made up its mind.",
    CARD("PART FOUR", "The punchline", None, None, "red"), p=1.2, m="silence")

B = 4
seg(B, "Within hours, Manti Te'o went from the most admired player in college football to the biggest joke on the internet.",
    CP("MT_ST", mv="in"), p=0.4, m="tension")
seg(B, "Memes. Late-night jokes. Photoshops of him with imaginary girlfriends. People mocked him for being gullible. Others were convinced he'd made it all up for the Heisman.",
    CP("MT_AS", mv="pl"), p=0.4)
seg(B, "Either way, he lost. If he was in on it, he was a liar. If he wasn't, he was a fool.",
    VS(("THEORY ONE", ["A liar", "Invented her for fame"]), ("THEORY TWO", ["A fool", "Fell for a fake"]), "Public reaction, Jan 2013"), p=0.6)
seg(B, "There was a third possibility that almost nobody considered in those first days. That he was exactly what he said he was. A young man who trusted someone, and was lied to.",
    CP("MT_WFAE", mv="in"), p=0.5)
seg(B, "There were real questions. Te'o and his family had spoken about her as if they'd met. In earlier coverage, there were details that suggested in-person visits.",
    CP("MT_MAC", mv="in"), p=0.4)
seg(B, "Te'o explained that he'd let people assume they'd met, because he was embarrassed to admit the relationship was only online.",
    CP("MT_WT", mv="pl"), p=0.4)
seg(B, "He sat down with Katie Couric for a TV interview. She asked him directly about everything. Including whether he was gay. He laughed and said no.",
    CP("MT_FOXN", mv="in"), p=0.4)
seg(B, "He told Couric that Tuiasosopo had sent him a direct message on January sixteenth, the day Deadspin's story came out, confessing to being behind the hoax.",
    PARA("JAN 16, 2013", "Te'o says Tuiasosopo sent him a direct message confessing to the hoax.", "Te'o to Katie Couric, as reported by Fox News / AP"), p=0.6)
seg(B, "And then, two weeks after the story broke, the person behind Lennay spoke for the first time.",
    CARD("PART FIVE", "The confession", None, None, "lime"), p=1.2, m="silence")

B = 5
seg(B, "Ronaiah Tuiasosopo sat down with Dr. Phil McGraw. The interview was taped on January twenty-fourth and aired over two days, January thirty-first and February first, twenty thirteen.",
    TL("THE CONFESSION", [("JAN 24", "Interview taped"), ("JAN 30", "Previewed on Today"), ("JAN 31–FEB 1", "Airs in two parts")], 2, "AP, Jan 30–31, 2013"), p=0.4, m="human")
seg(B, "Tuiasosopo said Te'o had no involvement. He did not know anything.",
    CARD("TUIASOSOPO, 2013", "\"He had no\ninvolvement.\"", "Dr. Phil Show, Jan–Feb 2013", "CBS News", "lime"), p=0.4)
seg(B, "Tuiasosopo said he had created the Lennay character himself, years earlier. And he said he had been the voice on the phone. To prove it, he gave voice samples to McGraw and a producer.",
    CP("MT_HTH", mv="pl"), p=0.4)
seg(B, "Why do it? The answer surprised a lot of people. Tuiasosopo said he had fallen deeply, romantically in love with Te'o.",
    CP("MT_CBSPHIL", mv="in"), p=0.4)
seg(B, "He said all of his energy had gone into being Lennay.",
    CP("MT_CBS3", mv="pl"), p=0.4)
seg(B, "And the death? Tuiasosopo said he killed off the character on the day Te'o's grandmother died, after an argument, in which Te'o told Lennay he didn't need her.",
    PARA("JAN 31, 2013", "Tuiasosopo says he ended the Kekua character after an argument on the day Te'o's grandmother died.", "AP, Jan 31, 2013"), p=0.4)
seg(B, "So the tragedy that made Te'o a national hero was, in reality, a breakup. One side of it was fictional. The other side didn't know.",
    CARD("THE TRUTH", "Not a tragedy.\nA breakup.", None, None), p=0.6)
seg(B, "Tuiasosopo apologized. To Te'o, to Notre Dame, to his own family, and to everyone else affected.",
    CP("MT_FS2", mv="in"), p=0.4)
seg(B, "Te'o had been telling the truth about the part that mattered most. He hadn't been in on it. The eighty percent source was wrong.",
    NUM("0%", "Te'o's involvement, per the person who created the hoax", "AP · CBS, Jan–Feb 2013"), p=0.6)
seg(B, "But by then, the jokes were permanent. And the NFL draft was three months away.",
    CARD("PART SIX", "The draft", None, None, "lime"), p=1.2, m="silence")

B = 6
seg(B, "Before all this, Manti Te'o was widely expected to be a first-round pick.",
    CP("C_MT_JPG", mv="in"), p=0.4, m="tension")
seg(B, "Then came the hoax. And then a slow forty-yard dash at the scouting combine. Four point eight two seconds. Not disastrous, but not what teams wanted.",
    NUM("4.82 s", "his 40-yard dash at the NFL Combine", "Reported, Feb 2013"), p=0.4)
seg(B, "On draft night in April twenty thirteen, the first round came and went. No Te'o.",
    CP("MT_NBCSD", mv="pl"), p=0.4)
seg(B, "In the second round, the San Diego Chargers took him. Thirty-eighth overall. The crowd at Radio City Music Hall roared.",
    NUM("#38", "overall · 2nd round · San Diego Chargers", "NFL.com · NBC San Diego, Apr 2013"), p=0.4)
seg(B, "NBC San Diego put it neatly. He'd gone from being interviewed by NFL general managers to being interviewed by Katie Couric. And now he was coming to San Diego.",
    CP("C_MT_NAVY", mv="in", over="Aug 2013", sub="With the Chargers · U.S. Navy photo"), p=0.4)
seg(B, "He played four seasons for the Chargers. Then three with the New Orleans Saints. Then a final stint with the Chicago Bears.",
    TL("NFL CAREER", [("2013–16", "Chargers"), ("2017–19", "Saints"), ("2020–21", "Bears")], None, "NFL.com · SI · On3"), p=0.4)
seg(B, "Eight seasons in all. Three hundred and seven tackles. A solid, respectable career. Not the superstar career people had imagined in twenty twelve.",
    NUM("307", "career tackles in 8 NFL seasons", "Deseret News · Bleacher Report"), p=0.4)
seg(B, "In the Netflix documentary years later, Te'o described his first three years in San Diego as a kind of contrast to the kid he'd been at Notre Dame. He was carrying the joke into every locker room.",
    CP("MT_NW", mv="pl"), p=0.4)
seg(B, "Every road game, there were fans with signs. Every interview, the same questions.",
    CP("MT_SAINTS", mv="in"), p=0.6)
seg(B, "And in the background, the word catfish was becoming part of the language.",
    CARD("PART SEVEN", "Catfish", None, None, "lime"), p=1.2, m="silence")

B = 7
seg(B, "Catfishing, pretending to be someone else online to start a relationship, already had a name in twenty thirteen, thanks to a documentary and a TV series.",
    CP("MT_NS", mv="in"), p=0.4, m="tension")
seg(B, "But the Te'o story took it mainstream. For a lot of people, it was the first time they'd heard the word.",
    CP("MT_BR2", mv="pl"), p=0.4)
seg(B, "In twenty fourteen, the Merriam-Webster dictionary added catfish in that sense.",
    PARA("2014", "Merriam-Webster adds \"catfish\" for an online impostor.", "Nicki Swift, citing Merriam-Webster"), p=0.4)
seg(B, "And what made it work is still how most of these scams work. Real photos stolen from a real person. A voice on the phone. An excuse every time a video call is supposed to happen. Car accident. Hospital. Bad connection.",
    LEDGER("HOW IT WORKED", [("Photos", "stolen", "From a real woman's accounts"), ("Voice", "the hoaxer", "Per the Dr. Phil interview"), ("Video calls", "always excused", "Accident · illness")], hi=2), p=0.4)
seg(B, "If you take one practical thing from this story, it's that one. If someone you've never met keeps finding reasons not to show their face on camera, that's not bad luck. That's a pattern.",
    CARD("THE RED FLAG", "No video call,\never.", None, None, "red"), p=0.6)
seg(B, "Te'o also wasn't the first person Tuiasosopo had done this to. Deadspin reported that Lennay had been created years earlier, and that at least one other man had an online relationship with her.",
    CP("MT_YH", mv="pl"), p=0.6)
seg(B, "According to the documentary coverage, the same persona had first reached out to one of Te'o's cousins, before connecting with Manti himself.",
    PARA("2022", "Coverage of Untold: the Lennay persona first contacted Te'o's cousin, Shiloah.", "Salon, Aug 26, 2022"), p=0.4)
seg(B, "One source told Deadspin the character had been created as early as two thousand eight. Which means Lennay Kekua existed, as a fiction, for about four years before the world heard her name.",
    NUM("2008", "when one source said the 'Lennay' persona was created", "Deadspin, as reported by Yahoo, Jan 2013"), p=0.4)
seg(B, "For nine years, that's more or less where the story stayed. Then, in twenty twenty-two, Netflix revisited it. And both people at the center of it spoke.",
    CARD("PART EIGHT", "Untold", None, None, "lime"), p=1.2, m="silence")

B = 8
seg(B, "In August twenty twenty-two, Netflix released a two-part documentary called Untold: The Girlfriend Who Didn't Exist, directed by Ryan Duffy and Tony Vainuku.",
    HEAD("Netflix", "August 2022", "Untold: The Girlfriend Who Didn't Exist", "Two-part documentary · dir. Ryan Duffy & Tony Vainuku", hi_note=False), p=0.4, m="human")
seg(B, "Te'o told his side at length, for the first time in years. So did the person behind Lennay, who now goes by Naya Tuiasosopo and lives as a transgender woman.",
    CP("MT_BUS2", mv="in"), p=0.4)
seg(B, "Naya explained that, at the time, she hadn't understood her own identity. Lennay, she said, was a way of being the person she felt she really was.",
    CP("MT_SAL", mv="pl"), p=0.4)
seg(B, "That doesn't excuse what happened to Te'o, or to the woman whose photos were taken. The documentary doesn't pretend it does. But it changed how many viewers saw the story.",
    CP("MT_DB", mv="in"), p=0.4)
seg(B, "At the start of each episode, the film carries a note. At the time of filming, it says, the subjects weren't aware that Tuiasosopo identifies as a transgender woman.",
    PARA("2022", "Untold opens with a note about Naya Tuiasosopo's identity, unknown to subjects at filming.", "Newsweek, Aug 2022"), p=0.4)
seg(B, "The Daily Beast summed up the documentary's argument. Te'o, it said, had been turned from a hero into a figure of ridicule, when he really deserved pity and compassion.",
    PARA("AUG 2022", "Review: the film argues Te'o deserved compassion, not ridicule.", "The Daily Beast, Aug 2022"), p=0.4)
seg(B, "After the documentary came out, the reaction online flipped. Many people who'd mocked him in twenty thirteen said they were sorry. Te'o thanked fans on Instagram for the outpouring of support.",
    CP("MT_STY", mv="pl"), p=0.4)
seg(B, "In the film, he talked about why he'd decided to keep showing up, even through the jokes. He said he'd take all of it so he could be an inspiration to the one who needs him to be.",
    CARD("MANTI TE'O, 2022", "\"An inspiration to the\none who needs me to be.\"", "Untold: The Girlfriend Who Didn't Exist", "Newsweek, Aug 2022", "lime"), p=0.6)
seg(B, "So where is everyone now?",
    CARD("PART NINE", "Now", None, None, "lime"), p=1.2, m="silence")

B = 9
seg(B, "Manti Te'o retired from football after his time with the Bears.",
    CP("MT_BRR", mv="in"), p=0.4, m="human")
seg(B, "He married Jovi Nicole in twenty twenty. They've had a daughter.",
    CP("MT_IBT", mv="pl"), p=0.4)
seg(B, "In twenty twenty-four, he joined NFL Network as an analyst, appearing on Good Morning Football. The guy who became a national joke on television now talks about football on television for a living.",
    CP("MT_DES", mv="in", over="2024", sub="Joins NFL Network"), p=0.4)
seg(B, "Naya Tuiasosopo has spoken publicly about her transition and about the harm she caused. Diane O'Meara, whose photos were used, has said she was mortified to find her face at the center of a national scandal she had nothing to do with.",
    CP("MT_CS", mv="pl"), p=0.4)
seg(B, "And Lennay Kekua, the most famous girlfriend in college football history, remains what she always was. A name, some stolen pictures, and a voice on the phone.",
    CARD("LENNAY KEKUA", "A name.\nA voice.\nNobody.", None, None), p=0.8)
seg(B, "So what should we take from this?",
    CARD("PART TEN", "Who got it wrong", None, None, "lime"), p=1.2, m="silence")

B = 10
seg(B, "It's tempting to make this a story about one gullible football player. But think about who else believed in Lennay Kekua.",
    CP("C_ND_PANO", mv="in"), p=0.4, m="tension")
seg(B, "Sports reporters with entire newsrooms behind them. TV networks with research departments. A university with one of the most powerful athletic programs in the country. Millions of fans.",
    LEDGER("WHO BELIEVED IT", [("National sports media", "yes", "2012 coverage"), ("Notre Dame fans", "yes", "2012 season"), ("Heisman voters", "moved by it", "Runner-up, 2012")], hi=0), p=0.4)
seg(B, "Not one of them checked for a death certificate. Two writers at a sports blog did. And it took them a few days.",
    CP("MT_POY", mv="pl"), p=0.4)
seg(B, "This is not a criticism of fans. Fans aren't supposed to fact-check. But news organizations are. And the incentives all pointed the same way. A tragic, inspiring story got clicks and ratings. A boring question like, can we confirm she existed, got nothing.",
    CP("MT_DAL", mv="in"), p=0.4)
seg(B, "The story was too good to check. That's the real lesson. When a story makes us feel something powerful, we stop asking the boring questions. Where's the record? Who else has met her?",
    CARD("THE LESSON", "Too good\nto check.", None, None, "red"), p=0.6)
seg(B, "And then, when it turned out to be fake, the internet did the same thing in reverse. It decided Te'o must be a liar, because that made a better story than the truth. A twenty-one-year-old who fell for someone who never existed, and was too embarrassed to say so.",
    CP("MT_ST2", mv="in"), p=0.4)
seg(B, "It took nine years and a documentary for most people to see him as what he actually was. Not a villain. Not a fool. A victim of a very elaborate lie.",
    CP("MT_NW", mv="pl"), p=0.6)
seg(B, "If someone you've only met online keeps avoiding a video call, tell us. Would you have figured it out sooner than Manti did? Let us know in the comments.",
    CARD("YOUR TURN", "Would you have\nfigured it out?", "Tell us in the comments", None, "lime"), p=3.0, m="end")

BLOCKS = {0: "Cold open", 1: "The golden boy", 2: "The call", 3: "Deadspin", 4: "The punchline", 5: "The confession", 6: "The draft",
          7: "Catfish", 8: "Untold", 9: "Now", 10: "Who got it wrong"}
THUMBS = [dict(name="thumb_a", photo="C_MT_2010", words="HIS GIRLFRIEND\nNEVER\nEXISTED", accent="red"),
          dict(name="thumb_b", photo="C_MT_DSC1", words="THE FAKE\nGIRLFRIEND", accent="lime"),
          dict(name="thumb_c", photo="C_ND_NIGHT", words="TOO GOOD\nTO CHECK", accent="red")]
ND = ["C_MT_2010", "C_MT_DSC1", "C_MT_DSC2", "C_MT_JPG", "C_ND_NIGHT", "C_ND_PANO", "C_ND_2023", "C_BK_2012", "C_NYCSM"]
HOAX = ["MT_NPR", "MT_ESPN", "MT_FOXS", "MT_ABC7", "MT_WT", "MT_WFAE", "MT_ST", "MT_MAC", "MT_BR1", "MT_BR2", "MT_DAL", "MT_SD", "MT_POY", "MT_NBCS"]
PHIL = ["MT_CBSPHIL", "MT_WT2", "MT_FS2", "MT_ESPN2", "MT_FOXN", "MT_ST2", "MT_CBS3", "MT_HTH"]
NFL = ["MT_NBCSD", "C_MT_NAVY", "MT_SAINTS", "MT_SI", "MT_ON3", "MT_BRR", "MT_DES", "MT_IBT"]
DOC = ["MT_SAL", "MT_DB", "MT_BUS1", "MT_BUS2", "MT_CS", "MT_NW", "MT_STY", "MT_NS", "MT_GR", "MT_AS", "MT_YH", "MT_YH2"]
RULES = [
    (("Dr. Phil", "McGraw", "confess", "voice samples", "in love", "apologiz"), PHIL),
    (("Netflix", "Untold", "documentary", "Naya", "transgender"), DOC),
    (("draft", "Chargers", "Saints", "Bears", "NFL", "combine", "tackles", "retired"), NFL),
    (("Deadspin", "Swarbrick", "statement", "eighty percent", "death certificate"), HOAX),
    (("Laie", "Hawaii", "Oahu"), ["C_LAIE", "C_LAIE_PT", "C_MT_HOF"]),
    (("Heisman",), ["C_NYCSM", "C_MT_DSC1", "C_MT_2010"]),
    (("Alabama", "championship"), ["C_BCS13", "C_ND_NIGHT"]),
]
BLOCK_POOL = {0: ND[:6] + HOAX[:3], 1: ND + ["C_LAIE", "C_LAIE_PT", "C_MT_HOF"], 2: HOAX[:6] + ND[:4], 3: HOAX, 4: HOAX[4:] + DOC[-4:],
              5: PHIL, 6: NFL + ND[:3], 7: DOC[7:] + HOAX[8:], 8: DOC, 9: NFL[-4:] + DOC[:4], 10: ND[4:] + HOAX[:5] + DOC[:3]}
PLACE = {}
finalize(RULES, BLOCK_POOL, PLACE)
