# Episode 05 — Ted Williams, "the man with the golden voice". Addiction is handled factually, without detail.
# Sources: [DISP] Columbus Dispatch timeline & Dec 2025 report (via AOL) · [AP] AP Jan 2011 photos/captions (Star-Advertiser, Fox)
# [NPR] NPR Jan 5, Jan 13, Feb 9 2011; Jan 16 2016 · [CBS] CBS Jan 2011 + timeline gallery · [POY] Poynter interview with Doral Chenoweth III
# [TIME] TIME Jan 2011 · [ET] Entertainment Tonight Jan 2012 · [ADW] Adweek Jan 2012 · [WIKI] Wikipedia · [6ABC] 6abc Sep 2012 · [NEWSONE] 2016
from common import *

TITLE = "The Homeless Man With the Golden Voice: What Happened Next"
B = 0
seg(B, "January twenty eleven. A freeway exit in Columbus, Ohio. A man in a camouflage jacket stands at the light, holding a cardboard sign.",
    CP("C_COL_HIGH", mv="in", over="Jan 2011", sub="Columbus, Ohio"), p=0.4, m="pulse")
seg(B, "The sign says he has a God-given gift of voice. That he used to be a radio announcer.",
    CARD("THE SIGN", "\"God-given\ngift of voice.\"", "As quoted from his sign, Jan 2011", "Yahoo · Columbus Dispatch"), p=0.4)
seg(B, "A driver stops, rolls down his window, and holds out a camera. He tells the man, more or less, go ahead. Prove it.",
    CLIP("TW_V_ORIG", "Columbus Dispatch video, January 2011"), p=0.4)
seg(B, "And the man opens his mouth, and out comes a voice that sounds like it belongs on late-night radio. Deep. Smooth. Perfectly timed.",
    CLIP("TW_V_ORIG2", "Columbus Dispatch video, January 2011", "THE VOICE"), p=0.6)
seg(B, "The video is a minute and a half long. Within days, millions of people have watched it.",
    NUM("8.5M+", "views in a few days, per the Dispatch", "Columbus Dispatch, Dec 2025"), p=0.4)
seg(B, "Within a week, he's had a haircut, been on national morning shows, recorded promos for a cable news network, and been reunited with his mother in New York.",
    CLIP("TW_V_JOBS", "News coverage, January 2011"), p=0.4)
seg(B, "Within two weeks, he's in rehab.",
    CARD("TWO WEEKS", "From the roadside\nto rehab.", None, None, "red"), p=0.8)
seg(B, "This is the story of Ted Williams. The man with the golden voice. Everyone remembers the first ninety seconds. Almost nobody remembers the fifteen years after.",
    CP("TW_CBSG", mv="in"), p=0.6)
seg(B, "And those years are the real story. Because the internet can change your life in a weekend. It can't change who you were the week before.",
    CP("TW_GN", mv="pl"), p=0.6)
seg(B, "Let's start before the video.",
    CARD("PART ONE", "Before the sign", None, None, "lime"), p=1.2, m="silence")

B = 1
seg(B, "Theodore Fred Williams was born on September twenty-second, nineteen fifty-seven, in Brooklyn, New York. He was adopted, and grew up in public housing.",
    TL("TED WILLIAMS", [("1957", "Born, Brooklyn"), ("1980s", "Radio, Columbus"), ("1990s", "Addiction · prison"), ("2011", "The video")], 0, "Columbus Dispatch timeline · Wikipedia"), p=0.4, m="tension")
seg(B, "According to the Columbus Dispatch timeline, built from his own memoir, he started sneaking the leftovers of his father's cocktails when he was eight years old.",
    PARA("1965", "At age 8, he begins drinking the remains of his father's cocktails, per his memoir.", "Columbus Dispatch timeline"), p=0.4)
seg(B, "His dream was radio. His father didn't approve. He served three years in the U.S. Army, was honorably discharged, and went to broadcasting school.",
    CP("TW_GRUNGE", mv="in"), p=0.4)
seg(B, "In the nineteen eighties, he made it. He worked as a DJ at radio stations in Columbus, including one called W V K O.",
    CP("C_COL_VIEW", mv="pl"), p=0.4)
seg(B, "By his own account, it was a good career. Good money. A voice people recognized.",
    CP("TW_BR", mv="in"), p=0.4)
seg(B, "And then it fell apart. The drinking got worse. Then drugs. He lost the radio job. In the nineteen nineties, he also served time in prison.",
    CP("TW_FOX1", mv="pl"), p=0.4)
seg(B, "Years later, he summed up those years plainly. He said he lost custody of his kids, lost places to live, and lost the trust and love of his family.",
    PARA("2012", "Williams: he lost custody of his kids, places to live, and his family's trust.", "6abc, Sep 21, 2012"), p=0.4)
seg(B, "He has nine children. For a long stretch, he was not part of their lives.",
    NUM("9", "children", "Wikipedia · press coverage, 2011"), p=0.4)
seg(B, "It's worth saying what that looks like from the inside. Addiction doesn't usually take everything at once. It takes a job, then an apartment, then a relationship, then the next one. Each loss makes the next one easier.",
    CP("TW_GRUNGE", mv="in"), p=0.4)
seg(B, "By the time someone is standing at a freeway exit with a sign, most of the people who'd help have already been asked. Many times.",
    CP("C_COL_AER", mv="pl"), p=0.4)
seg(B, "By twenty ten, he'd been on the streets of Columbus for years. According to the AP, just before the video, he'd been living in a tent near a highway.",
    CP("TW_SA", mv="in"), p=0.4)
seg(B, "He stood at an exit ramp where Interstate seventy-one meets Hudson Street, holding his sign, doing voice bits for anyone who'd roll down a window.",
    CP("C_COL_AER", mv="pl", over="I-71 & Hudson St.", sub="Columbus, Ohio"), p=0.6)
seg(B, "Which is where Doral Chenoweth found him.",
    CARD("PART TWO", "The video", None, None, "lime"), p=1.2, m="silence")

B = 2
seg(B, "He was one of hundreds of thousands. In the most recent national count, from January twenty twenty-five, the federal government counted about seven hundred and forty-five thousand people experiencing homelessness on a single night.",
    NUM("745,652", "people experiencing homelessness on one night, Jan 2025", "HUD Point-in-Time count, via National Alliance to End Homelessness"), p=0.4)
seg(B, "Almost none of them get a viral video. That's part of what makes Ted Williams' story so strange. He wasn't typical. He was the one in hundreds of thousands who happened to have a sign, a voice, and a stranger with a camera at a red light.",
    CP("C_COL_HIGH", mv="in"), p=0.5)
seg(B, "Doral Chenoweth the third was a photojournalist and web producer at the Columbus Dispatch. He wasn't working that day. He was going shopping with his wife, Robin.",
    CP("TW_POY", mv="in"), p=0.4, m="pulse")
seg(B, "He told Poynter that the light was red, he stopped, and he read the sign. Then he started filming.",
    PARA("2011", "Chenoweth: \"The light was red, I stopped and read his sign.\"", "Poynter interview with Doral Chenoweth III"), p=0.4)
seg(B, "He told Williams he was going to make him work for his dollar.",
    CLIP("TW_V_ORIG3", "Columbus Dispatch video, January 2011"), p=0.4)
seg(B, "Williams didn't hesitate. He launched into the kind of radio intro he used to do for a living. Station identification. A smooth sign-off. The whole thing.",
    CLIP("TW_V_ORIG2", "Columbus Dispatch video, January 2011"), p=0.4)
seg(B, "Chenoweth put the clip on the Dispatch website on January third, twenty eleven. He later admitted it wasn't polished. He said it wasn't going to be a prize winner.",
    TL("JANUARY 2011", [("JAN 3", "Video posted"), ("JAN 5", "Haircut · radio"), ("JAN 6", "Mother · NYC"), ("JAN 12–13", "Rehab")], 0, "Columbus Dispatch timeline · AP · NPR"), p=0.4)
seg(B, "But he also said that if he'd made it longer and prettier, Ted would probably still be homeless.",
    CP("TW_POY", mv="in"), p=0.4)
seg(B, "The video jumped from the Dispatch to YouTube to Reddit, where users pushed it to the top of the site. Then it hit TV.",
    CP("TW_DD", mv="pl"), p=0.4)
seg(B, "The Daily Dot later gave Reddit much of the credit. Users there shared the clip, tracked down where he was, and pushed news organizations to follow up.",
    PARA("2012", "The Daily Dot: Reddit propelled the golden voice to pop-culture fame.", "The Daily Dot, Kevin Morris"), p=0.4)
seg(B, "It's an early example of something we now take for granted. A local newspaper clip, amplified by strangers online, turning into a national story in under forty-eight hours.",
    CP("TW_DD", mv="in"), p=0.4)
seg(B, "TIME later reported it was viewed more than seven million times early on. The Dispatch put it at eight and a half million views in just a few days.",
    LEDGER("THE VIDEO", [("Length", "~90 seconds", "Global News"), ("Views, early count", "7,000,000+", "TIME"), ("Views, first days", "8,500,000+", "Columbus Dispatch")], hi=2), p=0.4)
seg(B, "And the job offers started.",
    CARD("PART THREE", "One week", None, None, "lime"), p=1.2, m="silence")

B = 3
seg(B, "On January fifth, two days after the video, Ted Williams had a new haircut and clean clothes. A local station, WNCI, had him on its morning show.",
    CLIP("TW_V_RT", "News coverage, January 2011", "Jan 5, 2011"), p=0.4, m="pulse")
seg(B, "The AP photographed him showing reporters the spot on the north side of Columbus where he'd been living.",
    CP("TW_SA", mv="pl"), p=0.4)
seg(B, "The same day, he was on CBS's Early Show. Then the Today show. Then everywhere.",
    CP("TW_AFRO", mv="in"), p=0.4)
seg(B, "The offers poured in. Voice-over work. Radio jobs. The Cleveland Cavaliers offered him a job, and reportedly a house.",
    CLIP("TW_V_GOD", "News coverage, January 2011"), p=0.4)
seg(B, "On January sixth, he was in New York, recording promos for MSNBC's Lean Forward campaign.",
    CP("TW_TIMEC", mv="in", over="Jan 6, 2011", sub="Recording MSNBC promos, New York"), p=0.4)
seg(B, "And that same day, in New York, he saw his mother. Julia Williams was ninety years old. It was an emotional reunion, caught on camera.",
    CP("TW_SA", mv="pl", over="Jan 6, 2011", sub="Reunited with his mother, Julia, 90"), p=0.6)
seg(B, "Those photos are some of the most emotional images of the whole story. A son who'd been lost for a long time, hugging his mother on camera.",
    CP("TW_FOX2", mv="in"), p=0.6)
seg(B, "His mother was interviewed too, on CBS. Asked about her son's sudden fame, she came across exactly as you'd hope. Proud, cautious, and just glad to see him.",
    CP("TW_CBSG", mv="pl"), p=0.4)
seg(B, "Here is what happened in seven days. A man goes from holding a cardboard sign by a freeway to having his own national TV appearances, a choice of jobs, and a family reunion.",
    TL("JANUARY 2011", [("JAN 3", "Video posted"), ("JAN 5", "Haircut · radio"), ("JAN 6", "Mother · NYC"), ("JAN 12–13", "Rehab")], 2, "AP · TIME · NPR"), p=0.4)
seg(B, "If you'd stopped watching here, you'd think it was a fairy tale. A lot of people did stop watching here.",
    CP("TW_YH", mv="pl"), p=0.6)
seg(B, "But one Minnesota Public Radio writer was already uneasy. He wrote that the media was ignoring how complicated escaping homelessness actually is. That the fairy tale had never really existed.",
    PARA("JAN 12, 2011", "MPR commentary: escaping homelessness is more complicated than the fairy tale.", "MPR News, \"A good fairy tale gone bad\""), p=0.6)
seg(B, "He was right. And it took about a week to prove it.",
    CARD("PART FOUR", "Los Angeles", None, None, "red"), p=1.2, m="silence")

B = 4
seg(B, "Williams flew to Los Angeles to tape appearances on Dr. Phil and Entertainment Tonight.",
    CP("TW_CBS1", mv="in"), p=0.4, m="tension")
seg(B, "The trip got off to a rough start. There were reports of a disturbance at his Los Angeles hotel, involving him and one of his adult daughters. TIME reported he was briefly detained by police.",
    CP("TW_NPR3", mv="pl"), p=0.4)
seg(B, "Here's the thing. In the first wave of interviews, Williams had said he'd been sober for more than two years. His family said that wasn't true.",
    VS(("WHAT HE SAID", ["2+ years sober", "In early interviews"]), ("WHAT HIS FAMILY SAID", ["Drinking daily", "Per TIME and CBS"]), "TIME · CBS, Jan 2011", hi="R"), p=0.4)
seg(B, "On Dr. Phil's show, he admitted he'd been drinking every day. Including, according to reports, every day since he'd become famous.",
    CP("TW_CBS1", mv="in"), p=0.4)
seg(B, "After a long one-on-one conversation with Phil McGraw, he agreed to go into a private treatment facility. The show paid for it.",
    PARA("JAN 12–13, 2011", "After a one-on-one with Dr. Phil, Williams agrees to enter a private rehab facility.", "Dr. Phil show statement, via CBS and Yahoo"), p=0.4)
seg(B, "A statement quoted by CBS said it would be a real tragedy if he didn't make the most of this extraordinary second chance.",
    CP("TW_CBSNY", mv="pl"), p=0.4)
seg(B, "The episode aired. Williams reunited on stage with his ex-wife and five of his nine children.",
    CP("TW_YH", mv="in"), p=0.4)
seg(B, "And then he went to Texas, to treatment.",
    CP("TW_TIMEN", mv="pl"), p=0.4)
seg(B, "He left after twelve days.",
    NUM("12 DAYS", "in rehab before he walked out", "Wikipedia · CBS, Jan 24, 2011", accent="red"), p=0.6)
seg(B, "TMZ reported he'd checked himself out against the advice of staff. CBS reported he'd left after only about two weeks of treatment.",
    CP("TW_WEEK", mv="in"), p=0.4)
seg(B, "So, three weeks after the video. The jobs were still there. The fame was still there. And the man at the center of it was back at square one.",
    CP("TW_SALON", mv="pl"), p=0.6)
seg(B, "There's a hard truth in that sequence. The things that happened to him in January were things most people would find overwhelming even when healthy. Constant cameras. Flights. Hotel rooms. Family reunions in front of millions. Strangers who wanted something.",
    CP("TW_WEEK", mv="in"), p=0.4)
seg(B, "For someone in early recovery, or not in recovery at all, that's not a reward. It's a risk.",
    CARD("THE RISK", "Fame is not\ntreatment.", None, None, "red"), p=0.6)
seg(B, "This is the part of viral stories that nobody wants to film.",
    CARD("PART FIVE", "Second chances", None, None, "lime"), p=1.2, m="silence")

B = 5
seg(B, "In February twenty eleven, Williams told NPR his recent troubles were behind him. He said he was living in a clean and sober facility and working again.",
    CP("TW_NPR2", mv="in"), p=0.4, m="human")
seg(B, "He was staying, he said, with other professionals who do voice-overs. In March, back on the Today show, he thanked two well-known voice actors who'd become mentors, Randy Thomas and Joe Cipriano. He was living in a sober house in Studio City, in Los Angeles.",
    PARA("MAR 9, 2011", "On Today, Williams thanks mentors Randy Thomas and Joe Cipriano; lives in a sober house in Studio City.", "Wikipedia, citing the Today show"), p=0.4)
seg(B, "But the offer from the Cavaliers quietly went away. By May, it was reported that it was no longer on the table.",
    CP("TW_BR", mv="pl"), p=0.4)
seg(B, "That fall, he went back on Dr. Phil. Phil McGraw had paid for another stay in a Texas recovery center. Ninety days. This time, Williams finished it.",
    PARA("SEP 15, 2011", "Back on Dr. Phil; McGraw funded a second, 90-day stay, which Williams completed.", "Columbus Dispatch timeline"), p=0.4)
seg(B, "He later gave a sobriety date. August sixth, twenty eleven.",
    CARD("SOBER SINCE", "August 6, 2011", "As stated by Williams in 2016", "NewsOne, 2016", "lime"), p=0.6)
seg(B, "That second try matters. Most people who recover from addiction don't do it on the first attempt. The first rehab stay, the one everyone saw, didn't work. The second, almost nobody saw. And that's the one that did.",
    CP("TW_6ABC", mv="pl"), p=0.5)
seg(B, "A year after the video, Entertainment Tonight went to see him. He was sober, living in a condo with his girlfriend, Kathy, and with a sober living coach named Eric.",
    CP("TW_ET", mv="in"), p=0.4)
seg(B, "He was the voice of New England Cable News. He'd landed a voice-over deal with Kraft Macaroni and Cheese. In February twenty twelve, he became the Golden Voice of Love for a Kraft Valentine's campaign, reading out people's tweeted declarations.",
    LEDGER("2012", [("New England Cable News", "voice", "ET · Adweek, 2012"), ("Kraft Mac & Cheese", "voice-over deal", "Adweek, Jan 2012"), ("Memoir", "May 2012", "Co-written with Bret Witter")], hi=1), p=0.4)
seg(B, "And in May twenty twelve, he published a memoir, co-written with Bret Witter. A Golden Voice: How Faith, Hard Work, and Humility Brought Me From the Streets to Salvation.",
    HEAD("Memoir · May 2012", "Published May 2012", "A Golden Voice: How Faith, Hard Work, and Humility Brought Me from the Streets to Salvation", "By Ted Williams with Bret Witter", hi_note=False), p=0.4)
seg(B, "Adweek wrote that his story could have gone either way for a while. And that it was good to see him on solid ground.",
    CP("TW_ADW", mv="pl"), p=0.4)
seg(B, "Asked about that first January, he told a Minnesota radio station that it had all been a little too fast, too soon.",
    CARD("TED WILLIAMS, 2012", "\"A little bit too fast,\ntoo soon.\"", "To WCCO Radio", "CBS Minnesota", "lime"), p=0.6)
seg(B, "That September, he was in Philadelphia for an addiction recovery walk. He told the local news he was totally clean and sober, and reunited with his family.",
    CP("TW_6ABC", mv="in"), p=0.6)
seg(B, "So there's your happy ending. Except life doesn't end at a happy ending.",
    CARD("PART SIX", "The radio years", None, None, "lime"), p=1.2, m="silence")

B = 6
seg(B, "The years that followed were quieter, and harder to sum up in a headline.",
    CP("C_COL_VIEW", mv="in"), p=0.4, m="human")
seg(B, "In March twenty thirteen, he hosted an afternoon show on a Columbus-based online station. In twenty fourteen, he married Carol Gibson.",
    TL("AFTER THE FAME", [("2013", "Online radio show"), ("2014", "Married · Marion radio"), ("2016", "Back at WVKO"), ("2024", "Movie cameo")], 0, "Columbus Dispatch timeline · Wikipedia"), p=0.4)
seg(B, "That October, he got his own weekly radio show in Marion, Ohio. On the air, he said something that surprised listeners. Despite all the fame, he was broke.",
    CP("TW_WOSU", mv="pl"), p=0.4)
seg(B, "It's a reminder of what viral fame actually is. Not a salary. A spike. A rush of attention that pays for a few months, and then moves on to the next person.",
    CARD("VIRAL FAME", "A spike,\nnot a salary.", None, None), p=0.5)
seg(B, "HLN checked in around the same time. He lived with his long-time partner, in their own place. Still sober, still working.",
    CLIP("TW_V_2Y", "Interview, 2013"), p=0.4)
seg(B, "Then, in January twenty sixteen, something that felt like the real ending. Ted Williams went back to W V K O, the Columbus station where he'd started as a DJ in the eighties.",
    CP("TW_NPR4", mv="pl", over="Jan 2016", sub="Back at WVKO, Columbus"), p=0.4)
seg(B, "He co-hosted a daily show called The Golden Voice Show. The Dispatch reported it was his first full-time job since nineteen ninety-three.",
    NUM("1993", "his last full-time job, until 2016", "Columbus Dispatch, via NPR, Jan 16, 2016"), p=0.4)
seg(B, "The station's general manager said that when people heard that voice, they'd turn their heads and say, hey, that's the golden voice.",
    CP("TW_YH2", mv="in"), p=0.4)
seg(B, "On air, he said it had come full circle. He thanked God.",
    CP("TW_BD", mv="pl"), p=0.4)
seg(B, "He also said something more honest than most success stories allow. He told an interviewer he didn't know what tomorrow would bring. That one day at a time really meant one second at a time.",
    CARD("TED WILLIAMS, 2016", "\"One day at a time\nreally means one\nsecond at a time.\"", "As quoted by EURweb", "EURweb, 2016", "lime"), p=0.6)
seg(B, "By April twenty sixteen, the show was no longer on the schedule.",
    CP("TW_TPR", mv="in"), p=0.4)
seg(B, "It's easy to read that as failure. But radio is a tough business, and shows come and go. For a man who'd had no full-time job for more than twenty years, even a few months back on the air was a real thing.",
    CP("TW_HN", mv="pl"), p=0.4)
seg(B, "He kept working, on and off. Voice-overs, appearances, local events. He founded a small nonprofit to support homeless shelters. In Columbus, he was a celebrity in the way only a local legend can be. People stopped him on the street for selfies, or just to hear the voice.",
    CP("TW_AOL2", mv="pl"), p=0.6)
seg(B, "And in twenty twenty-four, Hollywood called again.",
    CARD("PART SEVEN", "Marty Supreme", None, None, "lime"), p=1.2, m="silence")

B = 7
seg(B, "In November twenty twenty-four, Williams and his manager, Scott Anthony, traveled to New York to film a cameo for a movie.",
    CP("TW_AOL1", mv="in"), p=0.4, m="human")
seg(B, "The movie was Marty Supreme. It came out in December twenty twenty-five, and it was a hit.",
    PARA("DEC 2025", "Marty Supreme is released, with a small part for Ted Williams.", "Columbus Dispatch timeline"), p=0.4)
seg(B, "Fifteen years after a roadside video, the voice was on the big screen.",
    CP("TW_AOL2", mv="pl"), p=0.6)
seg(B, "For anyone who'd followed his story since twenty eleven, it felt like a perfect bookend. The man who'd begged for dollars by a freeway exit, in a movie theater near you.",
    CP("TW_AOL1", mv="in"), p=0.4)
seg(B, "But in the same month, the Columbus Dispatch published a very different story.",
    CARD("DECEMBER 2025", "A different story.", None, "Columbus Dispatch", "red"), p=0.8, m="tension")
seg(B, "A reporter, Danae King, met him outside his apartment in the Hilltop neighborhood of Columbus. The Dispatch reported that he was struggling with addiction again, and needed treatment.",
    CP("TW_AOL2", mv="in", over="Dec 27, 2025", sub="Hilltop, Columbus"), p=0.4)
seg(B, "Williams told the paper he was addicted to fentanyl, and that he felt he was near death.",
    PARA("DEC 2025", "Williams tells the Dispatch he is addicted to fentanyl and near death.", "Columbus Dispatch, via AOL, Dec 2025"), p=0.8)
seg(B, "The headline the paper ran alongside its timeline asked a question. Golden tragedy?",
    HEAD("The Columbus Dispatch", "December 2025", "Golden tragedy? Ted Williams' struggles with addiction continue despite fame", "Headline as cited in the Dispatch timeline", hi_note=False), p=0.6)
seg(B, "We don't know how this chapter ends. As of this video, there's no public update saying where things stand.",
    CARD("WHERE THINGS STAND", "No ending yet.", "As of December 2026, no public update found", None), p=0.6)
seg(B, "And it's worth being careful here. Addiction is a disease, not a plot twist. Relapse is common, and it doesn't erase the years of recovery that came before.",
    CP("C_COL_VIEW", mv="pl"), p=0.6)
seg(B, "So what does Ted Williams' story actually tell us?",
    CARD("PART EIGHT", "What the video couldn't fix", None, None, "lime"), p=1.2, m="silence")

B = 8
seg(B, "The Daily Dot, writing a year after the video, put it as clearly as anyone. Millions of strangers helped change his life. But fame doesn't treat addiction.",
    CARD("THE DAILY DOT, 2012", "\"Fame doesn't\ntreat addiction.\"", "Kevin Morris, The Daily Dot", "Daily Dot", "lime"), p=0.6, m="tension")
seg(B, "That's the lesson the internet keeps having to relearn. A viral video is very good at one thing. Getting attention. Fast. For one person.",
    CP("TW_DD", mv="in"), p=0.4)
seg(B, "What it can't do is the slow work. Treatment. Housing. Rebuilding trust with nine kids. Staying sober on an ordinary Tuesday when nobody's filming.",
    LEDGER("WHAT A VIDEO CAN'T DO", [("Treat an addiction", "no", "Daily Dot, 2012"), ("Pay a salary", "no", "Broke by 2014, he said"), ("Rebuild a family", "slowly, maybe", "His own account")], hi=None), p=0.4)
seg(B, "In January twenty eleven, Ted Williams was given more opportunities in a week than most people get in a decade. And almost immediately, he was also given more pressure than most people ever face.",
    CP("TW_SALON", mv="pl"), p=0.4)
seg(B, "Salon, the week he went to rehab, captured that bind. Everyone wanted the humbled, hopeful survivor. Nobody wanted the parts of the story that didn't fit.",
    CP("TW_SALON", mv="in"), p=0.4)
seg(B, "And yet, it's not a story of failure either. The video got him off the street. It got him back to his mother. It got him into treatment that, the second time, worked for years.",
    VS(("WHAT THE VIDEO GAVE", ["A second chance", "Mother · treatment · work"]), ("WHAT IT COULDN'T", ["A cure", "Addiction stayed"]), "Coverage, 2011–2025"), p=0.4)
seg(B, "And notice who shows up again and again in this story. Not the TV hosts, who moved on in weeks. The people who stayed were a reporter in Columbus, a couple of voice actors in Los Angeles, a sober living coach, a partner, and eventually a wife. Ordinary people, over years.",
    CP("TW_POY", mv="pl"), p=0.4)
seg(B, "For a stretch, he really did get his voice back on the radio, in the same city, at the same station where he started.",
    CP("TW_NPR4", mv="pl"), p=0.6)
seg(B, "The man with the golden voice was never a fairy tale. He was a person. Which means his story is still being written.",
    CP("TW_CBSG", mv="in"), p=0.6)
seg(B, "If you or someone you know is struggling with addiction in the U.S., the SAMHSA National Helpline is free, confidential and open twenty-four seven. One eight hundred, six six two, help.",
    CARD("HELP IS AVAILABLE", "1-800-662-HELP", "SAMHSA National Helpline · free, confidential, 24/7 · U.S.", "SAMHSA", "lime"), p=1.5)
seg(B, "Do you think the internet helped Ted Williams, or made things harder? Tell us in the comments.",
    CARD("YOUR TURN", "Did the internet\nhelp him?", "Tell us in the comments", None, "lime"), p=3.0, m="end")

BLOCKS = {0: "Cold open", 1: "Before the sign", 2: "The video", 3: "One week", 4: "Los Angeles", 5: "Second chances", 6: "The radio years",
          7: "Marty Supreme", 8: "What the video couldn't fix"}
THUMBS = [dict(name="thumb_a", photo="TW_SA", words="THE GOLDEN\nVOICE.\n15 YEARS\nLATER", accent="lime"),
          dict(name="thumb_b", photo="TW_CBSG", words="FAMOUS IN\n7 DAYS", accent="red"),
          dict(name="thumb_c", photo="TW_AOL2", words="WHAT\nHAPPENED\nNEXT", accent="red")]
EARLY = ["TW_NPR1", "TW_POY", "TW_TIME", "TW_YH", "TW_CBSG", "TW_GN", "TW_DD", "TW_BR", "TW_NBCPHL"]
WEEK1 = ["TW_SA", "TW_FOX2", "TW_TIMEC", "TW_AFRO", "TW_NBCPHL", "TW_CBSG", "TW_YH"]
REHAB = ["TW_CBS1", "TW_CBS2", "TW_CBSNY", "TW_NPR3", "TW_FOX1", "TW_FOXR", "TW_TIMEN", "TW_WEEK", "TW_SALON"]
RECOV = ["TW_NPR2", "TW_ET", "TW_ADW", "TW_N2", "TW_CBS3", "TW_6ABC", "TW_AOL3", "TW_EUR"]
RADIO = ["TW_NPR4", "TW_TPR", "TW_HN", "TW_YH2", "TW_N1", "TW_BD", "TW_WOSU", "TW_EUR"]
NOW = ["TW_AOL1", "TW_AOL2", "TW_GRUNGE", "C_COL_VIEW", "C_COL_HIGH"]
COL = ["C_COL_HIGH", "C_COL_VIEW", "C_COL_AER"]
RULES = [
    (("Dr. Phil", "McGraw", "rehab", "treatment", "drinking", "Texas", "disturbance"), REHAB),
    (("mother", "Julia", "haircut", "MSNBC", "Today", "Early Show", "Cavaliers"), WEEK1),
    (("Chenoweth", "Dispatch", "Reddit", "sign", "video"), EARLY),
    (("WVKO", "W V K O", "radio", "station", "Marion"), RADIO),
    (("Kraft", "memoir", "sober", "Kathy", "New England"), RECOV),
    (("Marty Supreme", "Hilltop", "fentanyl", "Golden tragedy"), NOW),
    (("Columbus", "Hudson", "Interstate"), COL),
]
BLOCK_POOL = {0: EARLY[:6] + WEEK1[:2] + COL[:1], 1: ["TW_GRUNGE", "TW_BR", "TW_FOX1", "TW_SA"] + COL, 2: EARLY, 3: WEEK1,
              4: REHAB, 5: RECOV, 6: RADIO + COL[:2], 7: NOW, 8: ["TW_DD", "TW_SALON", "TW_NPR4", "TW_CBSG", "TW_SA", "TW_AOL2"]}
PLACE = {}
finalize(RULES, BLOCK_POOL, PLACE)
