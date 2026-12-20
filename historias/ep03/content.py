# Episode 03 — Karen Klein, the bus monitor. The four students were minors and are never named or shown.
# Sources: [AP] AP 2012–2013 (via CBS, CS Monitor, Press Herald, Fox) · [ABC] ABC News / GMA Jun 27, Jun 29, Jul 28 2012
# [NBC] NBC News Jun 29 & Jul 2012 · [NPR] NPR Jun 29 2012 · [CTV] CTV Toronto Jul 2012 · [HUFF] HuffPost Jun 2012
# [IGG] Indiegogo campaign page (closed) · [KYM] Know Your Meme (upload title/date) · [NYS] NY Senate, Sen. Robach Jun 25 2012
from common import *

TITLE = "The Bus Monitor Who Got $700,000 From Strangers"
B = 0
seg(B, "Ten minutes of cruelty on a school bus.",
    CP("KK_CBS1", mv="in", over="10 MINUTES", sub="Greece, New York · June 2012"), p=0.2, m="pulse")
seg(B, "Thirty-two thousand strangers who answered it.",
    DOTS(2, 32251, "BACKERS|One dot per backer · Indiegogo campaign page"), p=0.2)
seg(B, "And one woman who refused to take revenge.",
    CP("KK_CSM1", mv="in", over="Karen Klein", sub="Boston, June 28, 2012"), p=0.5)
seg(B, "The video is about ten minutes long. For almost all of it, a sixty-eight-year-old woman sits near the back of a school bus and tries not to react.",
    CP("KK_CBS1", mv="in"), p=0.4, m="pulse")
seg(B, "The kids around her are seventh graders. Twelve and thirteen years old. They make fun of her weight. Her hearing aid. Her hair. They poke at her. They ask where she lives.",
    CP("KK_NPR", mv="pl"), p=0.4)
seg(B, "She doesn't yell. At one point she just says, calmly, that if you don't have something nice to say, you shouldn't say anything at all.",
    CP("KK_GMA3", mv="in"), p=0.4)
seg(B, "It doesn't work. And near the end, she cries.",
    CARD("JUNE 2012", "Ten minutes.", "A cellphone video filmed by a student on the bus", "AP · NBC News, Jun 2012"), p=0.8)
seg(B, "Her name was Karen Klein. Her job paid about fifteen thousand five hundred dollars a year.",
    NUM("$15,506", "her yearly pay as a bus monitor", "Indiegogo campaign page, via NBC News"), p=0.4)
seg(B, "One month after that video went online, a stranger in another country handed her a check for more than seven hundred thousand dollars.",
    CLIP("KK_V_B1", "News coverage, 2012", "$703,833"), p=0.4)
seg(B, "This is a story about the worst ten minutes of someone's working life, and about what happened when the internet saw it.",
    CP("KK_CTV1", mv="pl"), p=0.4)
seg(B, "But it's also about what Karen Klein did next. Because when people tell this story, they usually skip the part where she asked everyone to leave the kids alone.",
    CP("KK_CSM4", mv="in"), p=0.6)
seg(B, "Let's start with the bus.",
    CARD("PART ONE", "The bus", None, None, "lime"), p=1.2, m="silence")

B = 1
seg(B, "Greece, New York, is a suburb of Rochester, on the southern shore of Lake Ontario. Quiet streets, big school district, lots of yellow buses.",
    CP("C_GR_POND", mv="in"), p=0.4, m="human")
seg(B, "Karen Huff Klein had lived in the same house there for decades. She was a grandmother of eight.",
    CP("KK_DUR", mv="pl"), p=0.4)
seg(B, "She'd spent twenty years driving school buses for the Greece Central School District. Then, for the last three, she worked as a bus monitor. The adult who rides along to keep kids safe and the bus calm.",
    TL("KAREN KLEIN · WORK", [("20 YEARS", "School bus driver"), ("3 YEARS", "Bus monitor"), ("JUNE 2012", "The video")], 1, "AP · Wikipedia, 2012"), p=0.4)
seg(B, "It is not a glamorous job. You sit in the back. You get ignored, mostly. You're not a teacher and you're not the driver, and kids know it.",
    CP("C_GR_CHURCH", mv="in"), p=0.4)
seg(B, "A bus monitor can't send anyone to the principal on the spot. Can't stop the bus. Can't really do much except write things down, report them, and hope the system follows up.",
    CP("KK_SBF", mv="pl"), p=0.4)
seg(B, "Which means the authority is mostly symbolic. And twelve year olds are very, very good at figuring out which adults have real power and which ones don't.",
    CARD("THE JOB", "Responsibility.\nLittle authority.", None, None), p=0.5)
seg(B, "The pay matched. The fundraising page that came later listed her salary at fifteen thousand, five hundred and six dollars a year.",
    NUM("$15,506", "per year", "Indiegogo campaign page"), p=0.4)
seg(B, "Klein said later that some of the boys on that route had been mean to her before. Once, she said, one of them knocked her hearing aid out.",
    PARA("2012", "Klein says the boys had been mean before; once her hearing aid was knocked out.", "As reported, 2012"), p=0.4)
seg(B, "But on the bus home from Athena Middle School, on one of the last days of the school year in June twenty twelve, it went much further than it ever had.",
    CP("KK_WTVR", mv="pl"), p=0.6)
seg(B, "And a student filmed it.",
    CARD("PART TWO", "The video", None, None, "red"), p=1.2, m="silence")

B = 2
seg(B, "It wasn't the first clip. The students had filmed a series of videos at the back of the same bus, number seven eighty four. The one that went viral was the one aimed squarely at Klein.",
    PARA("JUNE 2012", "Several clips were filmed at the back of Bus #784; the viral one targeted Klein directly.", "Wikipedia, \"Bus monitor bullying video\""), p=0.4)
seg(B, "We're not going to show you the video, and we're not going to repeat most of what was said in it. You don't need the details to understand it.",
    CARD("A NOTE", "We won't replay it.", "The students were minors. They are not named or shown here.", None), p=0.6, m="tension")
seg(B, "Four boys, all seventh graders, took turns. They insulted her weight. They mocked her hearing aid and her hair. They swore at her. Some of them demanded her address, and said they'd come to her house.",
    CP("KK_CBS4", mv="in"), p=0.4)
seg(B, "Through most of it, Klein barely responds. Sometimes she tells them to stop. Mostly she looks away, out the window, waiting for the ride to end.",
    CP("KK_HUFF", mv="pl"), p=0.4)
seg(B, "Later, on national TV, an anchor asked her the question a lot of viewers had. Why did she just sit there and take it?",
    CP("KK_STN", mv="in"), p=0.4)
seg(B, "Her answer, months later, was that she was glad now that she hadn't reacted differently. Because of what happened afterward.",
    PARA("OCT 2012", "Asked why she took the abuse, Klein says she is glad now it happened the way it did.", "STN, on Klein's Today show interview"), p=0.4)
seg(B, "There's a practical reason, too. A bus monitor who loses her temper with a student is the one who ends up in trouble. Ignoring it was, in a sense, doing her job by the book.",
    CP("KK_HUFF2", mv="pl"), p=0.4)
seg(B, "Then one of them said something that landed harder than anything else. He told her she didn't have a family, because they'd all killed themselves to get away from her.",
    CP("KK_AJC", mv="in"), p=0.4)
seg(B, "He couldn't have known. Karen Klein's oldest son had died by suicide more than ten years earlier.",
    CARD("WHAT HE DIDN'T KNOW", "Her oldest son\ndied by suicide.", "More than a decade earlier", "AP, Jun 2013"), p=1.0)
seg(B, "That's the moment people remember. That's when she cried.",
    CP("KK_GMA1", mv="pl"), p=0.4)
seg(B, "And the boys kept going. They asked her why there was water running down her face.",
    CP("KK_CBS1", mv="in"), p=0.6)
seg(B, "The video ended up on YouTube on June nineteenth, twenty twelve, under the title, Making The Bus Monitor Cry.",
    PARA("JUN 19, 2012", "Video uploaded to YouTube as \"Making The Bus Monitor Cry.\"", "Know Your Meme · Wikipedia"), p=0.4)
seg(B, "Whoever posted it seemed to think it was funny. That was a misreading of the internet so complete that it almost deserves its own documentary.",
    CP("KK_DT", mv="pl"), p=0.4)
seg(B, "Within days, the video had been viewed more than a million times. ABC News put it at over two million. It was reposted so often that nobody could really count anymore.",
    NUM("2,000,000+", "views within days", "ABC News, Jun 29, 2012"), p=0.4)
seg(B, "And almost nobody watching thought it was funny.",
    CARD("THE REACTION", "Nobody laughed.", None, None), p=0.8)
seg(B, "Part of it was the contrast. The boys were loud, crude and pleased with themselves. She was quiet, polite, and plainly trying to get through her shift.",
    CP("KK_GMA3", mv="in"), p=0.4)
seg(B, "Part of it was recognition. Everyone has had a job where they had to take it. Everyone has a grandmother, or a mother, or a neighbor who looks a bit like Karen Klein.",
    CP("KK_CBS1", mv="pl"), p=0.4)
seg(B, "And part of it was helplessness. You can't reach through a screen and stop a bus. So people looked for something they could do instead.",
    CARD("THE IMPULSE", "You can't stop the bus.\nSo what can you do?", None, None), p=0.6)
seg(B, "The same day the video went up, a Reddit user posted a question in one of the site's biggest forums. Could they find a way to brighten Karen's day?",
    PARA("JUN 19, 2012", "Reddit user asks: can we find a way to brighten Karen's day?", "r/AskReddit, as documented by Know Your Meme"), p=0.4)
seg(B, "People started calling her. Sending letters. Writing to the school district. And a twenty five year old in Toronto decided to try something a little bigger.",
    CP("KK_CTV2", mv="in"), p=0.6)
seg(B, "His name was Max Sidorov.",
    CARD("PART THREE", "Five thousand dollars", None, None, "lime"), p=1.2, m="silence")

B = 3
seg(B, "Max Sidorov was a nutritionist, an immigrant from Ukraine living in Toronto. He'd never met Karen Klein.",
    CP("KK_CTV1", mv="in"), p=0.4, m="human")
seg(B, "He said later that he'd been bullied once too, and that after watching the video, he felt he had to do something. He told ABC that nobody should have to go through that, ever.",
    PARA("JUN 2012", "Sidorov: he was bullied once; nobody should have to go through that.", "ABC News, Jun 27, 2012"), p=0.4)
seg(B, "So he opened a page on Indiegogo, a crowdfunding website. The title was, Lets Give Karen, The Bus Monitor, H Klein A Vacation.",
    HEAD("Indiegogo", "June 2012", "Lets Give Karen - The bus monitor - H Klein A Vacation!", "Campaign title as it appeared on the page"), p=0.4)
seg(B, "The goal was five thousand dollars. Enough, he figured, for a nice trip somewhere.",
    NUM("$5,000", "the original goal", "Indiegogo campaign page"), p=0.4)
seg(B, "In the first twenty-four hours, it raised more than a hundred and twenty-five thousand.",
    NUM("$125,000+", "in the first 24 hours", "HuffPost, Jun 2012"), p=0.4)
seg(B, "People gave from every state in the country, and from more than eighty other countries. Most of the money came in that first week.",
    VS(("UNITED STATES", ["All 50 states", "Donors"]), ("ABROAD", ["84+ countries", "Donors"]), "IBTimes · AFP, Jul 2012"), p=0.4)
seg(B, "Many of the donations were tiny. Five dollars. Ten. Twenty. People left messages saying they were sorry. Saying their own mother or grandmother had a job like hers. Saying they'd been bullied too.",
    CP("KK_INQ", mv="pl"), p=0.4)
seg(B, "By the end, more than thirty-two thousand people had given.",
    DOTS(1, 32251, "BACKERS|One dot per backer · Indiegogo campaign page · arranged in rows, not in order of giving"), p=0.8)
seg(B, "",
    DOTS(2, 32251, "BACKERS|One dot per backer · Indiegogo campaign page · arranged in rows, not in order of giving"), p=3.0)
seg(B, "Each dot is one person who saw a stranger being hurt and decided that wasn't going to be the last word.",
    DOTS(2, 32251, "BACKERS|One dot per backer · Indiegogo campaign page · arranged in rows, not in order of giving"), p=0.6)
seg(B, "For comparison, that's more people than live in many American towns. All of them choosing, separately, to put money toward the same woman's vacation.",
    CP("KK_CTV1", mv="pl"), p=0.4)
seg(B, "Meanwhile, in Greece, the community was organizing too.",
    CP("C_GR_PARADE", mv="in"), p=0.6)
seg(B, "On Friday, June twenty-second, more than a hundred people turned up at a rally in her support. A New York state senator, Joseph Robach, spoke.",
    PARA("JUN 22, 2012", "Rally for Karen Klein in Greece; State Sen. Joseph Robach speaks; 100+ residents attend.", "NY Senate, Sen. Robach, Jun 25, 2012"), p=0.4)
seg(B, "On June twenty-sixth, Max Sidorov drove from Toronto to Greece and knocked on her door.",
    CP("KK_GMA1", mv="pl", over="Jun 26, 2012", sub="Sidorov visits Klein at home"), p=0.4)
seg(B, "By then, the fund had passed six hundred and fifty thousand dollars. Klein met him in her home. Her reaction, to ABC, was short. Nice guy, she said. Nice guy. I'm very appreciative.",
    CP("KK_HUFF", mv="in"), p=0.6)
seg(B, "Sidorov told reporters he hoped something bigger could grow out of what happened to her. He'd set out to buy a vacation. He'd ended up starting a national conversation about bullying.",
    CP("KK_CTV2", mv="pl"), p=0.4)
seg(B, "Back at the school district, there was still the question of the boys.",
    CARD("PART FOUR", "The boys", None, None, "lime"), p=1.2, m="silence")

B = 4
seg(B, "Once the video spread, the anger online turned toward the four students, and fast.",
    CP("KK_CBS3", mv="in"), p=0.4, m="tension")
seg(B, "Strangers went after the boys and their families. One father told CNN's Anderson Cooper his son was pretty depressed, and shocked by the reaction.",
    CP("KK_DT", mv="pl"), p=0.4)
seg(B, "This is where Karen Klein did something that surprised a lot of people.",
    CARD("WHAT SHE DID", "She asked people\nto stop.", None, None, "lime"), p=0.6)
seg(B, "Police in Greece said she didn't want the boys to face criminal charges. She told the Associated Press she wanted people to leave them alone.",
    PARA("JUN 2012", "Police: Klein does not want criminal charges. She asks the public to leave the boys alone.", "AP, via CBS News"), p=0.4)
seg(B, "She also said she didn't want them expelled. Her family asked publicly for the hate to stop.",
    CP("KK_HUFF2", mv="in"), p=0.4)
seg(B, "Apologies came through the police. Two of the boys, and the father of a third, gave statements saying they were sorry. Eventually, all four sent written apologies.",
    TL("JUNE 2012", [("JUN 19", "Video posted"), ("JUN 21–26", "Apologies via police"), ("JUN 29", "Suspensions")], 1, "NBC News, Jun 29, 2012"), p=0.4)
seg(B, "On June twenty-ninth, the school district announced the punishment.",
    TL("JUNE 2012", [("JUN 19", "Video posted"), ("JUN 21–26", "Apologies via police"), ("JUN 29", "Suspensions")], 2, "Greece Central School District statement"), p=0.4)
seg(B, "All four students were suspended for one year. They'd spend the next school year at the district's Reengagement Center instead of Athena Middle School, and they were barred from regular bus transportation.",
    LEDGER("THE PUNISHMENT", [("Suspension", "1 school year", "Greece Central School District"), ("Community service", "50 hours", "With senior citizens"), ("Early return", "after 30 weeks", "If in good standing")], hi=0), p=0.4)
seg(B, "Each of them also had to do fifty hours of community service, working with senior citizens.",
    LEDGER("THE PUNISHMENT", [("Suspension", "1 school year", "Greece Central School District"), ("Community service", "50 hours", "With senior citizens"), ("Early return", "after 30 weeks", "If in good standing")], hi=1), p=0.4)
seg(B, "If they behaved, they could apply to come back to their regular school after thirty weeks. The families waived their right to a hearing and agreed to the terms.",
    LEDGER("THE PUNISHMENT", [("Suspension", "1 school year", "Greece Central School District"), ("Community service", "50 hours", "With senior citizens"), ("Early return", "after 30 weeks", "If in good standing")], hi=2), p=0.4)
seg(B, "Superintendent Barbara Deane-Williams described it as a chance for the students to learn the kind of behavior that prepares them for a productive future.",
    CP("KK_NPR", mv="pl"), p=0.4)
seg(B, "Asked what she thought of the punishment, Klein's answer was four words. It's fine with me.",
    CARD("KAREN KLEIN", "\"It's fine with me.\"", "To the AP, Jun 30, 2012", "CS Monitor / AP", "lime"), p=0.4)
seg(B, "She also said she'd like to meet them someday.",
    CP("KK_CSM4", mv="in"), p=0.6)
seg(B, "The district noted that the parents and students had cooperated fully with both the school investigation and the police. And over the summer, staff, including transportation workers, went ahead with bullying prevention training that had already been scheduled.",
    PARA("JUN 29, 2012", "District: families cooperated; staff, including transportation, continue bullying-prevention training.", "School Bus Fleet, on the district's statement"), p=0.4)
seg(B, "Think about that for a second. The internet raised seven hundred thousand dollars because of how badly these kids treated her. And the one person with every reason to want them punished was the one asking everybody to calm down.",
    CP("KK_TMZ", mv="pl"), p=0.6)
seg(B, "Meanwhile, the money kept coming.",
    CARD("PART FIVE", "The check", None, None, "lime"), p=1.2, m="silence")

B = 5
seg(B, "The offers came from everywhere. Disney offered her a trip to Disney World. Southwest Airlines offered to cover the flights.",
    CP("KK_GMA3", mv="in"), p=0.4, m="human")
seg(B, "On June twenty-eighth, she was honored in Boston. A youth cheerleading squad greeted her. She walked a red carpet and received an honorary Boston school bus monitor certificate.",
    CP("KK_CSM1", mv="pl", over="Jun 28, 2012", sub="Boston"), p=0.4)
seg(B, "She rode a duck boat, one of the amphibious tour vehicles, surrounded by schoolchildren. An Associated Press photographer captured her there, in the middle of a crowd of kids.",
    CP("KK_CSM1", mv="in"), p=0.4)
seg(B, "A month earlier, a bus full of kids had been the worst part of her week. Now she was sitting in one, laughing.",
    CP("KK_CSM4", mv="pl"), p=0.6)
seg(B, "The Indiegogo campaign closed on Friday, July twentieth, twenty twelve.",
    PARA("JUL 20, 2012", "The campaign closes.", "Dawn / AP, Jul 2012"), p=0.4)
seg(B, "Final total, as reported at the close: seven hundred and three thousand, eight hundred and seventy-three dollars.",
    NUM("$703,873", "raised · goal was $5,000", "AP, as reported by Dawn, Jul 2012"), p=0.4)
seg(B, "The campaign page itself shows a slightly different figure, seven hundred and three thousand, one hundred sixty-eight, from thirty-two thousand, two hundred fifty-one backers. Fees and late changes explain the small differences.",
    LEDGER("THE FINAL NUMBERS", [("Reported at close", "$703,873", "AP / Dawn"), ("Shown on campaign page", "$703,168", "Indiegogo"), ("Check handed over", "$703,833", "CTV News")], hi=None, note="Small differences between sources"), p=0.4)
seg(B, "That's fourteen thousand percent of the goal.",
    NUM("14,063%", "of the original $5,000 goal", "Indiegogo campaign page"), p=0.4)
seg(B, "A few days later, at an event in Toronto, Max Sidorov handed Karen Klein a check.",
    CP("KK_KSL", mv="in", over="July 2012", sub="Toronto"), p=0.4)
seg(B, "Seven hundred and three thousand, eight hundred and thirty-three dollars. For a woman whose salary was fifteen and a half thousand a year.",
    VS(("HER SALARY", ["$15,506", "per year"]), ("THE CHECK", ["$703,833", "July 2012"]), "Indiegogo via NBC · CTV News", hi="R"), p=0.4)
seg(B, "That's about forty five years of pay. In one envelope.",
    NUM("~45 YEARS", "of her salary", "Calculation: $703,833 ÷ $15,506"), p=0.6)
seg(B, "So what does someone do with forty five years of pay?",
    CARD("PART SIX", "What she did with it", None, None, "lime"), p=1.2, m="silence")

B = 6
seg(B, "There's a well-known pattern with sudden money. Lottery winners, viral fundraisers, surprise inheritances. A lot of the time, it ends badly. Family fights. Bad investments. Money gone in a few years.",
    CP("KK_GMA2", mv="in"), p=0.4)
seg(B, "Karen Klein's story went a different way. And it started with a decision she made about her job.",
    CP("KK_CBS2", mv="pl"), p=0.4)
seg(B, "The first thing she did was quit. Sort of.",
    CP("KK_CBS2", mv="in"), p=0.4, m="human")
seg(B, "At the end of July, she told the AP she was retiring from her job as a bus monitor. And she was very clear about why it wasn't happening.",
    CP("KK_NBC1", mv="pl"), p=0.4)
seg(B, "She said she wasn't quitting because of what happened. She said she'd enjoyed working with the kids. It was just her time to leave.",
    PARA("JUL 27, 2012", "Klein: \"I'm not quitting because of what happened.\" She enjoyed working with the kids.", "AP, via ABC News"), p=0.4)
seg(B, "Retirement was something she said she couldn't have afforded before. Now she could.",
    CP("KK_SBF", mv="in"), p=0.4)
seg(B, "She took the vacation. She and her family went to Boston, and to Disney World in Orlando.",
    CP("KK_STN", mv="pl"), p=0.4)
seg(B, "Then she set aside one hundred thousand dollars to start something. The Karen Klein Anti-Bullying Foundation.",
    CLIP("KK_V_B2", "News coverage, 2012", "$100,000"), p=0.4)
seg(B, "The foundation promoted kindness through events, concerts and books. She traveled to Boston and Toronto and other cities for it. She took part in an anti-bullying event with the WNBA's New York Liberty.",
    CLIP("KK_V_B3", "News coverage, 2012"), p=0.4)
seg(B, "In twenty fourteen, the foundation was formally set up through an online charity platform called the GiveBack Foundation, with that hundred thousand dollars earmarked for anti-bullying work around the world.",
    PARA("NOV 2014", "Foundation established via the GiveBack Foundation with $100,000 for anti-bullying initiatives.", "AP, via Fox News, Nov 20, 2014"), p=0.4)
seg(B, "She was even invited to appear on a cable series hosted by Meghan McCain, the daughter of Senator John McCain. For a woman who described herself as unassuming, it was a strange year.",
    CP("KK_AJC", mv="pl"), p=0.4)
seg(B, "In October twenty twelve, during national anti-bullying month, she went on the Today show. The host asked her about the video.",
    CP("KK_STN", mv="pl", over="Oct 2012", sub="NBC's Today"), p=0.4)
seg(B, "She told him she'd never watched the whole thing. And she didn't want to.",
    CARD("KAREN KLEIN", "\"I never did see\nthe whole video.\"", "Today show, Oct 2012 (as quoted by STN)", "STN, 2012", "lime"), p=0.6)
seg(B, "She said that, in a strange way, she was glad it happened. Because now, maybe, people would pay attention to bullying.",
    CP("KK_CSM3", mv="in"), p=0.6)
seg(B, "One year later, the Associated Press went back to see how she was doing.",
    CARD("PART SEVEN", "One year later", None, None, "lime"), p=1.2, m="silence")

B = 7
seg(B, "The reporter found her in the same house in Greece where she'd lived for forty six years.",
    CP("KK_DUR", mv="in", over="June 2013", sub="Greece, New York"), p=0.4, m="human")
seg(B, "No new carpet. No new furniture. No fancy car in the driveway.",
    CP("KK_CSM2", mv="pl"), p=0.4)
seg(B, "Some of the money had gone to help family and friends. She said she hoped to use some of it to fix up the house. But mostly, her life looked the way it had before.",
    CP("KK_FOX2", mv="in"), p=0.4)
seg(B, "Her daughter, Amanda Klein-Romig, said that kind of fame would change a lot of people. Her mother, she said, had stayed exactly the same.",
    PARA("JUN 2013", "Daughter Amanda Klein-Romig: fame would change a lot of people; her mom stayed the same.", "AP, via Fox News"), p=0.4)
seg(B, "Klein herself still seemed puzzled by the whole thing. Why that video? Why her? She said she didn't really know. It's just the way it hit people, she guessed.",
    CP("KK_PH", mv="pl"), p=0.4)
seg(B, "Her Today show coffee mug was one of the few souvenirs. Every so often, a stranger asked for a photo.",
    CP("KK_AJC", mv="in"), p=0.4)
seg(B, "Think about what she could have done. Moved somewhere warm. Bought a new car. Disappeared from public view and never talked about that bus again. People would have understood.",
    CARD("WHAT SHE COULD HAVE DONE", "Anything.", None, None), p=0.5)
seg(B, "Instead, she stayed in the town where it happened. In the same house. Speaking at events about the thing that had hurt her.",
    CP("KK_PH", mv="pl"), p=0.4)
seg(B, "She told the AP there was a lot she wished she could be doing, but that she didn't know how. And then she laughed and said, I'm just a regular old lady.",
    CARD("KAREN KLEIN, 2013", "\"I'm just a regular\nold lady.\"", "To the AP, June 2013", "AP, via Las Vegas Review-Journal", "lime"), p=0.6)
seg(B, "And she said one more thing. That she'd learned there are a lot of nice people out there. And that you should ignore the negative ones.",
    CP("KK_CSM2", mv="pl"), p=0.6)
seg(B, "Now here's why this story matters more than it seems.",
    CARD("PART EIGHT", "Why it worked", None, None, "lime"), p=1.2, m="silence")

B = 8
seg(B, "In twenty twelve, crowdfunding was still new. Indiegogo and Kickstarter were mostly for gadgets and art projects. GoFundMe barely registered.",
    CP("KK_IBT", mv="in"), p=0.4, m="tension")
seg(B, "Karen Klein's campaign was one of the first times the general public saw what could happen when a viral video met a donate button.",
    CP("KK_DAWN", mv="pl"), p=0.4)
seg(B, "The Washington Post ran a story asking why so many people were giving money to a bus monitor they'd never met.",
    HEAD("The Washington Post", "June 21, 2012", "Karen Klein: Why are people giving money to bullied bus monitor?", "Headline as cited by Wikipedia"), p=0.4)
seg(B, "It's a fair question. She wasn't injured. She hadn't lost her home. Nobody was asking for help on her behalf because she was in danger.",
    CP("KK_SPOK", mv="in"), p=0.4)
seg(B, "Some commentators argued the money was out of proportion. A few insults, however cruel, and suddenly seven hundred thousand dollars. Wouldn't that money do more good somewhere else?",
    CP("KK_DAWN", mv="in"), p=0.4)
seg(B, "That's a real argument. But it misunderstands what donors were doing. Nobody was calculating the most efficient use of twenty dollars. They were reacting to one person, on one bus, on one afternoon.",
    CP("KK_INQ", mv="pl"), p=0.4)
seg(B, "But people weren't really paying for a vacation. They were paying to say something. That what they'd watched was wrong. That the person on the receiving end mattered.",
    CARD("WHAT PEOPLE BOUGHT", "Not a vacation.\nA way to answer.", None, None), p=0.5)
seg(B, "And for once, the money went exactly where it was supposed to go. A stranger set up the page, the platform delivered the funds, and the person it was meant for received it, in full, in public, within a month.",
    TL("WHERE THE MONEY WENT", [("JUN 2012", "32,000+ donors"), ("JUL 2012", "Check to Klein"), ("2012–13", "Foundation · family")], 1, "CTV · AP, 2012–2013"), p=0.4)
seg(B, "If you watched our episode about the GoFundMe for a homeless veteran in Philadelphia, you know how rare that is. Same internet, same instinct, completely different ending.",
    CP("KK_KSL", mv="pl"), p=0.4)
seg(B, "The difference wasn't the platform. It was the people in the middle. Max Sidorov handed over every dollar. Karen Klein didn't use it to change who she was.",
    VS(("THE ORGANIZER", ["Max Sidorov", "Handed over the full amount"]), ("THE RECIPIENT", ["Karen Klein", "Stayed in her house of 46 years"]), "CTV · AP, 2012–2013"), p=0.6)
seg(B, "Sidorov's campaign also became a story of its own in Toronto. Local news ran pieces about how his act was inspiring other people to give back. He'd set out to help one person and ended up as an example.",
    CP("KK_CTV2", mv="in"), p=0.4)
seg(B, "There's one more side to it, though. The internet that rallied around Karen Klein was the same internet that went after four twelve and thirteen year olds with names, addresses and threats.",
    CP("KK_CBS3", mv="in"), p=0.4)
seg(B, "The kids did something cruel. They were punished for it, by the system that was supposed to handle it. The part that went beyond that came from strangers, and Klein herself was one of the first to say so.",
    CP("KK_NBC2", mv="pl"), p=0.6)
seg(B, "And there's a third group in this story that nobody talks about. Everyone else on that bus.",
    CARD("THE BYSTANDERS", "Everyone else\non the bus.", None, None), p=0.5)
seg(B, "There were other kids on board that afternoon. One of them was holding the phone. In ten minutes, nobody on the video steps in to tell the boys to stop.",
    CP("KK_WTVR", mv="in"), p=0.4)
seg(B, "That's not a judgment on twelve year olds. Most adults freeze in that situation too. It's just a reminder that the thirty two thousand people who acted were all watching from a safe distance. The hardest place to do the right thing is in the seat next to it.",
    CP("KK_NPR", mv="pl"), p=0.5)
seg(B, "If there's a lesson schools took from Karen Klein, it's probably that one. Bullying prevention isn't only about the bully. It's about the kids sitting nearby who decide whether to laugh, film, or speak up.",
    CP("KK_SBF", mv="in"), p=0.6)
seg(B, "So where does that leave us?",
    CARD("PART NINE", "The last word", None, None, "lime"), p=1.2, m="silence")

B = 9
seg(B, "The boys on that bus wanted a video of a bus monitor crying. They got one.",
    CP("KK_TW", mv="in"), p=0.4, m="end")
seg(B, "What they didn't expect was that the people watching would take her side, thirty two thousand times over.",
    DOTS(2, 32251, "BACKERS|One dot per backer · Indiegogo campaign page"), p=0.6)
seg(B, "And what nobody expected was that the woman at the center of it would refuse to become anyone's symbol of revenge.",
    CP("KK_CSM4", mv="pl"), p=0.4)
seg(B, "She didn't press charges. She asked people to leave the kids alone. She took her vacation, kept her house, and put a hundred thousand dollars toward teaching kindness.",
    LEDGER("WHAT SHE DID", [("Criminal charges", "declined", "Greece Police, 2012"), ("Vacation", "taken", "Boston · Disney World"), ("Foundation", "$100,000", "AP, 2013")], hi=2), p=0.4)
seg(B, "In the video, she says that if you don't have something nice to say, don't say anything at all. The boys didn't listen. Everyone else did.",
    CARD("THE LAST WORD", "Something nice\nto say.", None, None, "lime"), p=0.6)
seg(B, "Ten minutes of cruelty. Thirty two thousand answers. And one regular old lady who wouldn't let it change her.",
    CP("KK_CSM1", mv="in"), p=0.6)
seg(B, "If you'd been on that bus, what do you think you would have done? Tell us in the comments.",
    CARD("YOUR TURN", "What would you\nhave done?", "Tell us in the comments", None, "lime"), p=3.0)

BLOCKS = {0: "Cold open", 1: "The bus", 2: "The video", 3: "Five thousand dollars", 4: "The boys", 5: "The check", 6: "What she did with it",
          7: "One year later", 8: "Why it worked", 9: "The last word"}
THUMBS = [dict(name="thumb_a", photo="KK_CSM1", words="$5,000 GOAL\n$703,000\nRAISED", accent="lime"),
          dict(name="thumb_b", photo="KK_KSL", words="BULLIED.\nTHEN THIS.", accent="red"),
          dict(name="thumb_c", photo="KK_DUR", words="SHE STAYED\nTHE SAME", accent="lime")]
KAREN = ["KK_CSM1", "KK_CSM2", "KK_CSM3", "KK_CSM4", "KK_PH", "KK_DUR", "KK_AJC", "KK_FOX2", "KK_GMA2", "KK_CBS2", "KK_NBC1", "KK_SBF", "KK_STN"]
MAX = ["KK_CTV1", "KK_CTV2", "KK_KSL", "KK_GMA1", "KK_HUFF", "KK_FOX1", "KK_DAWN", "KK_INQ", "KK_SPOK", "KK_IBT"]
VIDEO = ["KK_CBS1", "KK_NPR", "KK_GMA3", "KK_WTVR", "KK_CBS4", "KK_HUFF2", "KK_DT", "KK_TW", "KK_CBS3", "KK_NBC2", "KK_FOX3", "KK_TMZ"]
GREECE = ["C_GR_POND", "C_GR_CHURCH", "C_GR_PARADE", "KK_NYS"]
RULES = [
    (("Sidorov", "Toronto", "Indiegogo", "check", "backers", "donat", "dollars"), MAX),
    (("Greece", "rally", "Robach", "community", "house"), GREECE + ["KK_DUR", "KK_PH"]),
    (("suspend", "police", "apolog", "district", "Superintendent", "boys", "students", "threat"), VIDEO[4:] + ["KK_CBS3"]),
    (("Boston", "duck boat", "Disney", "vacation"), ["KK_CSM1", "KK_CSM4", "KK_STN", "KK_GMA3"]),
    (("foundation", "Today show", "retir", "year later", "daughter"), KAREN),
]
BLOCK_POOL = {0: VIDEO[:4] + MAX[:3], 1: GREECE + KAREN[:4], 2: VIDEO, 3: MAX + GREECE[:2], 4: VIDEO[4:] + KAREN[:2], 5: MAX + ["KK_CSM1", "KK_CSM4"],
              6: KAREN, 7: KAREN, 8: MAX + VIDEO[6:], 9: KAREN[:6] + MAX[:3]}
PLACE = {}
finalize(RULES, BLOCK_POOL, PLACE)
