# Episode 02 — Fyre Festival. Narration (vo) is written for the speech engine; visual text is what viewers read.
# Sources: [AP] AP sentencing story Oct 11 2018 · [NPR] NPR Oct 11 2018 · [SEC] SEC v. McFarland (2018) · [CBS] CBS Philadelphia Apr 28 2017
# [RS] Rolling Stone Apr 28 2017 / Jan 2019 / Jul 2025 · [SPIN] Spin timeline May 2017 · [CBC] CBC Jan 2019 · [FORT] Fortune Jul 16 2025
# [N24] News24 Apr 29 2017 · [WIKI] Wikipedia "Fyre Festival" (dates, regatta) · [TRUSTEE] bankruptcy trustee statements via press (Jenner)
from common import *

TITLE = "Fyre Festival: The Orange Square That Sold a Lie"
B = 0
seg(B, "On December twelfth, twenty sixteen, at five in the afternoon, a few hundred of the most followed people on Instagram posted the exact same picture.",
    CARD("DEC 12, 2016 · 5:00 PM", "One picture.\nHundreds of accounts.", "As described in the festival's own pitch materials, quoted in later coverage", "Spin, May 2017 · Fyre pitch deck as reported"), p=0.4, m="pulse")
seg(B, "No words in it. No faces. Just a flat orange square.",
    CARD("THE POST", "An orange square.", None, "Spin, May 2017"), p=0.6)
seg(B, "Four months later, the people who bought tickets because of that square were standing in the dark on an island in the Bahamas, holding a foam box with two slices of bread and some cheese inside.",
    CP("FY_CBSPHL", mv="in"), p=0.4)
seg(B, "They had paid hundreds, thousands, and in some cases more than a hundred thousand dollars for luxury villas, private jets and gourmet food.",
    NUM("$100,000+", "paid by some guests", "AP, Oct 11, 2018", note="Tickets started in the hundreds"), p=0.4)
seg(B, "What they got was a gravel lot, rows of white tents left over from disaster relief, and no music at all.",
    CP("FY_ST", mv="pl"), p=0.4)
seg(B, "This is the story of the Fyre Festival. It's usually told as a joke about rich kids and a sad sandwich. But the sandwich is the least interesting part.",
    CP("FY_FADER", mv="in"), p=0.5)
seg(B, "The interesting part is how a twenty five year old with a credit card company and a famous rapper sold a festival that did not exist, to thousands of people, using nothing but a square of color.",
    VS(("THE FOUNDER", ["Billy McFarland", "Age 25 in 2017"]), ("THE PARTNER", ["Ja Rule", "Rapper, co-founder of Fyre Media"]), "AP · News24, Apr 29, 2017"), p=0.5)
seg(B, "And how, after the whole thing collapsed in public, the people who paid the steepest price weren't the ones holding the sandwiches.",
    CP("FY_ROLLE_CBC", mv="pl"), p=0.6)
seg(B, "Let's go back to the square.",
    CARD("PART ONE", "The square", None, None, "lime"), p=1.2, m="silence")

B = 1
seg(B, "The orange tile went up at five p.m. sharp, Eastern time. According to the festival's own pitch deck, around four hundred influencers took part.",
    NUM("~400", "influencers in the launch", "Fyre pitch deck, as reported by Spin and others"), p=0.4, m="pulse")
seg(B, "The same deck claimed the posts reached three hundred million impressions in the first twenty-four hours.",
    NUM("300M", "impressions claimed in 24 hours", "Fyre pitch deck, as reported", note="The festival's own claim"), p=0.4)
seg(B, "The names behind those posts were some of the biggest in fashion. Models like Kendall Jenner, Bella Hadid and Emily Ratajkowski.",
    CP("C_EMRAT", mv="in"), p=0.4)
seg(B, "Each post linked to a promotional video. Supermodels on a white sand beach. Jet skis. Yachts. Pigs swimming in clear water. A voice promising an experience you couldn't get anywhere else.",
    CP("FY_SPIN", mv="pl"), p=0.4)
seg(B, "The marketing called the place Fyre Cay, and linked the island to the drug lord Pablo Escobar.",
    CP("C_NORMANS", mv="in", over="\"Fyre Cay\"", sub="Name used in the 2017 promotion"), p=0.4)
seg(B, "There's one detail most people scrolling past never noticed. The vast majority of those posts didn't say they were ads.",
    CARD("THE MISSING WORD", "#ad", "Most launch posts carried no paid-promotion label, as later reported", "Coverage, 2017–2019"), p=0.4)
seg(B, "Kendall Jenner's post was later reported to have cost two hundred and fifty thousand dollars. The bankruptcy trustee who chased Fyre's money afterward put the figure at two hundred and seventy five thousand.",
    LEDGER("ONE POST", [("Reported fee", "$250,000", "Press reports, 2017–2019"), ("Trustee's figure", "$275,000", "Bankruptcy trustee Gregory Messer"), ("Settlement, May 2020", "$90,000", "Jenner paid the trustee")], hi=1), p=0.4)
seg(B, "In May twenty twenty, she agreed to pay ninety thousand dollars back to the trustee, to settle his claim. She didn't admit wrongdoing.",
    LEDGER("ONE POST", [("Reported fee", "$250,000", "Press reports, 2017–2019"), ("Trustee's figure", "$275,000", "Bankruptcy trustee Gregory Messer"), ("Settlement, May 2020", "$90,000", "Jenner paid the trustee")], hi=2), p=0.5)
seg(B, "But in December twenty sixteen, nobody was thinking about trustees. They were thinking about the beach.",
    CP("FY_R29", mv="pl"), p=0.4)
seg(B, "The festival was set for two weekends. April twenty-eighth to thirtieth, and May fifth to seventh, twenty seventeen, in the Exuma islands of the Bahamas.",
    TL("FYRE FESTIVAL · AS ANNOUNCED", [("DEC 12, 2016", "Orange square"), ("APR 28–30, 2017", "Weekend one"), ("MAY 5–7, 2017", "Weekend two")], 1, "Fyre Festival announcements"), p=0.4)
seg(B, "Ticket packages ran from a few hundred dollars into the tens of thousands. CBS reported packages listed as high as twelve thousand, seven hundred and eighty dollars. Some VIP offers were reported at two hundred and fifty thousand.",
    LEDGER("WHAT IT COST", [("Basic passes", "$450+", "Business Insider, Apr 2017"), ("Luxury package", "$12,780", "CBS, Apr 28, 2017"), ("Top VIP offers", "$250,000", "News24, Apr 29, 2017")], hi=1), p=0.4)
seg(B, "The pitch was simple. Exclusivity. You weren't buying a concert. You were buying a place in the photo.",
    CP("FY_RS1", mv="in"), p=0.6)
seg(B, "Think about what that pitch asks you to believe. A brand-new festival, with no track record, on an island most buyers had never heard of, promising a level of luxury that established festivals with decades of experience don't attempt.",
    CP("FY_SPIN", mv="pl"), p=0.4)
seg(B, "Normally, that would make people skeptical. But the pitch didn't come from the festival. It came from people their audiences already trusted, or at least envied, posting in the same voice they used for everything else.",
    CP("C_EMRAT", mv="in"), p=0.4)
seg(B, "That's the real invention here. Not the festival. The launch. Hundreds of accounts, one minute, one image, no explanation. It made Fyre look like something everybody already knew about.",
    CARD("THE INVENTION", "Not the festival.\nThe launch.", None, None, "lime"), p=0.5)
seg(B, "And the man selling that place had done something similar before.",
    CARD("PART TWO", "The founder", None, None, "lime"), p=1.2, m="silence")

B = 2
seg(B, "Billy McFarland grew up in New Jersey and left college early to start companies. By his early twenties, he was running a members-only card business in New York, built around access to events and perks.",
    CP("FY_NPR_SENT", mv="in"), p=0.4, m="tension")
seg(B, "Prosecutors would later describe that period in blunt terms. From twenty thirteen to twenty seventeen, they said, he ran a private events business and exaggerated its potential and accomplishments to twenty investors.",
    PARA("2013–2017", "Prosecutors say McFarland overstated his events business to 20 investors.", "AP, Oct 11, 2018 · Assistant U.S. Attorney Kristy Jean Greenberg"), p=0.4)
seg(B, "In twenty fifteen, he and the rapper Ja Rule launched Fyre Media. The idea was an app for booking celebrities and musicians for private events.",
    CP("C_JARULE_WS", mv="pl"), p=0.4)
seg(B, "The festival was supposed to promote the app. A huge, glamorous launch party that would make the brand famous.",
    CP("C_JARULE_16", mv="in"), p=0.4)
seg(B, "It did make the brand famous. Just not the way anyone planned.",
    CARD("THE PLAN", "Promote the app.", "The festival was created to market the Fyre booking app", "Wikipedia · press coverage"), p=0.5)
seg(B, "Here is what investors were told. According to the federal case, McFarland claimed Fyre Media had brought in millions of dollars in revenue.",
    VS(("WHAT INVESTORS WERE TOLD", ["Millions", "in revenue, per McFarland"]), ("WHAT PROSECUTORS FOUND", ["Under $60,000", "from roughly 60 bookings"]), "U.S. v. McFarland · SEC complaint, 2018", hi="R"), p=0.4)
seg(B, "The real number, prosecutors said, was about fifty seven thousand dollars. From roughly sixty bookings.",
    NUM("$57,443", "actual Fyre Media revenue, per prosecutors", "U.S. v. McFarland (S.D.N.Y.)"), p=0.4)
seg(B, "There was more. Investigators said he showed a potential investor a brokerage statement saying he owned stock worth about two and a half million dollars. The real account, they said, held less than fifteen hundred.",
    LEDGER("ONE STATEMENT", [("Shown to an investor", "$2,500,000", "Doctored brokerage statement"), ("Actually in the account", "< $1,500", "Per the federal complaint")], hi=1), p=0.4)
seg(B, "The SEC later put the total like this. More than a hundred investors. Twenty-seven point four million dollars.",
    NUM("$27.4M", "raised from 100+ investors", "SEC v. McFarland, 2018"), p=0.4)
seg(B, "Hold on to that number. Because it matters for what happened on the ground in the Bahamas. Money was coming in. It just wasn't becoming a festival.",
    CP("FY_KOMO", mv="pl"), p=0.6)
seg(B, "There's a pattern worth noticing. Every number McFarland showed the outside world was bigger than the real one. Revenue. Assets. Bookings. The festival itself.",
    LEDGER("THE PATTERN", [("Revenue claimed", "millions", "Per prosecutors"), ("Revenue actual", "$57,443", "Per prosecutors"), ("Stock shown", "$2,500,000", "Doctored statement"), ("Stock actual", "< $1,500", "Per the complaint")], hi=None), p=0.4)
seg(B, "And each inflated number was used to get the next pile of money. That's not a party that got out of hand. That's how a fraud stays alive. It needs new money faster than it needs results.",
    CP("FY_NPR_SENT", mv="in"), p=0.5)
seg(B, "Which brings us to the island.",
    CARD("PART THREE", "The island", None, None, "lime"), p=1.2, m="silence")

B = 3
seg(B, "The promotional video was shot on Norman's Cay, a small island in the northern Exumas with an airstrip and a famous history as a drug-smuggling hub in the nineteen seventies and eighties.",
    CP("C_NORMANS", mv="in"), p=0.4, m="tension")
seg(B, "But the festival didn't end up there. The arrangement on Norman's Cay fell apart, and the organizers moved the whole thing to Great Exuma, to a site near Roker's Point and Coco Plum Beach.",
    TL("WHERE IT WAS GOING TO BE", [("PROMO", "Norman's Cay"), ("THEN", "Arrangement falls through"), ("APRIL 2017", "Great Exuma · Roker's Point")], 2, "Coverage 2017 · Rolle family's GoFundMe text"), p=0.4)
seg(B, "That site was not a private island. It wasn't an island at all, in the sense the ads suggested. It was part of a larger island with a resort development nearby.",
    CARD("NOT AS PROMISED", "Not a private island.", "Exuma Online raised this before the festival", "Spin timeline, May 2017"), p=0.4)
seg(B, "A local website, Exuma Online, noticed. Weeks before the festival, it published a piece asking whether Fyre was a scam or legit. It pointed out that the place in the computer renderings wasn't what the marketing claimed.",
    HEAD("Exuma Online", "Spring 2017", "Fyre Festival: Scam or Legit?", "Headline as cited in Spin's festival timeline"), p=0.4)
seg(B, "Hardly anyone outside the Bahamas read it.",
    CP("C_FYRE_PLANE", mv="pl"), p=0.4)
seg(B, "There was another problem nobody in the marketing seemed to have checked. The first festival weekend fell on the same dates as the Exuma Regatta, a long-running sailing event that fills up the island's hotels and rentals.",
    VS(("APR 28–30, 2017", ["Fyre Festival", "Weekend one"]), ("SAME WEEKEND", ["Exuma Regatta", "Fills hotels and rentals"]), "Wikipedia, Fyre Festival"), p=0.4)
seg(B, "So the luxury villas had to come from somewhere else. And with weeks to go, there weren't enough of them.",
    CP("FY_POLL", mv="in"), p=0.4)
seg(B, "Ticket buyers had been promised modern geodesic domes. What crews actually set up on the gravel were white tents.",
    VS(("PROMISED", ["Geodesic domes", "Luxury villas"]), ("DELIVERED", ["Relief tents", "On a gravel lot"]), "Refinery29 · CBS · AP, Apr 2017", hi="R"), p=0.4)
seg(B, "Meanwhile, hundreds of Bahamian workers were building the site, cooking, driving and cleaning. Many of them, as we'll see, were never paid.",
    CP("FY_ROLLE_WRAL", mv="pl"), p=0.6)
seg(B, "People who worked on the project later described the final weeks as a scramble. Not enough time, not enough housing, not enough of anything. And a founder who kept saying it would all come together.",
    CP("FY_POLL", mv="in"), p=0.4)
seg(B, "There was a moment when the festival could have been called off quietly. Postponed before anyone got on a plane. It wasn't.",
    CARD("THE LAST EXIT", "It could have been\ncalled off.", "It wasn't", None, "red"), p=0.5)
seg(B, "On Thursday, April twenty-seventh, the guests began to land.",
    CARD("PART FOUR", "Arrival", None, None, "lime"), p=1.2, m="silence")

B = 4
seg(B, "The plan was charter flights from Miami straight to Exuma. Some guests made it. Others were held back in Miami, told they wouldn't be continuing to the islands that day.",
    CP("C_FYRE_PLANE", mv="in"), p=0.4, m="pulse")
seg(B, "Those stuck in Florida would turn out to be the lucky ones.",
    CARD("APRIL 27, 2017", "The lucky ones\nnever left Miami.", "Rolling Stone, Apr 28, 2017", "Rolling Stone"), p=0.4)
seg(B, "The ones who landed were taken first to a beach restaurant, where they were given drinks and asked to wait.",
    CP("FY_ROLLE_MC", mv="pl"), p=0.4)
seg(B, "That restaurant belonged to a woman named Maryann Rolle. Remember her. She'll be back.",
    CP("FY_ROLLE_ABC", mv="in", over="Maryann Rolle", sub="Exuma Point Bar and Grille"), p=0.4)
seg(B, "When guests finally reached the festival site, it was getting dark. And the photos they took that night are the reason anyone remembers Fyre.",
    CP("FY_WEAR", mv="pl"), p=0.4)
seg(B, "One attendee, Jake Strang, photographed tents and a portable toilet on the lot. Associated Press distributed his pictures around the world.",
    CP("FY_JAK", mv="in", over="Photo: Jake Strang", sub="Distributed by the Associated Press"), p=0.4)
seg(B, "He told reporters the tents had holes, and that rain had soaked the beds. People described stepping onto carpet and feeling water pool around their feet.",
    CP("FY_CBC1", mv="pl"), p=0.4)
seg(B, "There were no wristbands, no clear staff, and no system for who slept where. Guests started grabbing tents and mattresses for themselves.",
    CP("FY_CBSMIA", mv="in"), p=0.4)
seg(B, "Luggage arrived in shipping containers and was dumped in the dark. People used phone flashlights to dig for their bags.",
    CP("FY_N24", mv="pl"), p=0.4)
seg(B, "Another guest posted a photo of a bare mattress under a tent, with the caption, my bed tonight. Others posted lockers without padlocks, half-built plywood structures, and stray dogs wandering the site.",
    CP("FY_FOX", mv="in"), p=0.4)
seg(B, "One Twitter user claimed the tents were leftover disaster relief tents. Whether or not that was literally true, it's how they looked, and the description stuck.",
    CP("FY_CBSMIA", mv="pl"), p=0.4)
seg(B, "And then dinner came.",
    CARD("THE MEAL", "And then dinner came.", None, None), p=0.8, m="silence")
seg(B, "On April twenty-eighth, a guest posting as trev four president put up a photo of his meal. A foam container. Two slices of bread. Two slices of cheese. A side salad.",
    CP("FY_CBSPHL", mv="in", over="Apr 28, 2017", sub="Guest's photo of the catered meal, as shared online"), p=0.4)
seg(B, "He noted that the festival had promised food catered by Stephen Starr, the well-known restaurateur. According to later reporting, Starr's company had already backed out.",
    PARA("APR 28, 2017", "Guest notes the meal was promised from a celebrity caterer; it was bread, cheese and salad.", "Tweet by @trev4president, as reported by CBS"), p=0.4)
seg(B, "That picture became the symbol of the whole event. Within hours it was everywhere.",
    CP("FY_FADER", mv="pl"), p=0.4)
seg(B, "But the sandwich was only the visible part. What guests couldn't see yet was that nearly every promise behind that orange square had already failed.",
    CP("FY_ST", mv="in"), p=0.6)
seg(B, "By the next morning, so had the festival.",
    CARD("PART FIVE", "The collapse", None, None, "red"), p=1.2, m="silence")

B = 5
seg(B, "Even before guests landed, the music had started falling apart. On April twenty-seventh, Blink one eighty-two, one of the headliners, announced it wouldn't perform.",
    TL("48 HOURS", [("APR 27", "Blink-182 pulls out"), ("APR 27 NIGHT", "Guests in tents"), ("APR 28", "Festival 'postponed'")], 0, "Blink-182 statement · Fyre Festival statement"), p=0.4, m="tension")
seg(B, "The band said it wasn't confident it would have what it needed to give fans the kind of show they expected.",
    PARA("APR 27, 2017", "Blink-182 says it lacks confidence the festival can deliver what the band needs.", "Blink-182 statement, Apr 27, 2017 (paraphrased)"), p=0.4)
seg(B, "Other artists followed. By Friday morning, there was no lineup left to speak of.",
    CP("FY_RS1", mv="pl"), p=0.4)
seg(B, "That Friday morning, the organizers emailed guests. The message said Fyre had set out to provide a once in a lifetime musical experience on the islands of the Exumas, and that circumstances out of their control had made that impossible.",
    PARA("APR 28, 2017", "Email to guests: the festival set out to deliver a once-in-a-lifetime experience; it could not.", "The FADER, Apr 28, 2017"), p=0.4)
seg(B, "Guests began heading back to the airport. Hundreds of them crowded into Exuma International, a small terminal not built for a mass evacuation.",
    CP("FY_SPIN", mv="in"), p=0.4)
seg(B, "Some described being held in a waiting room for hours without food or water. Someone fainted. Flights to Miami were delayed and rebooked.",
    CP("FY_CBSSF", mv="pl"), p=0.4)
seg(B, "Some travelers ended up needing help from the U.S. Embassy to get home.",
    CP("FY_CBSMIA", mv="in"), p=0.4)
seg(B, "Here's the irony. The festival sold itself as a chance to unplug, to get away from your phone. Its collapse was documented, minute by minute, on everyone's phones.",
    CARD("THE IRONY", "Sold as a way\nto unplug.", "Documented live on social media", "Chicago Sun-Times / AP, May 1, 2017"), p=0.4)
seg(B, "The same feeds that carried the orange square in December now carried pictures of wet mattresses and stranded travelers. And people who'd felt left out in December now felt very differently about missing it.",
    CP("FY_ST", mv="in"), p=0.4)
seg(B, "On Friday, April twenty-eighth, the festival posted that, quote, due to unforeseen and extenuating circumstances, it had been fully postponed.",
    TL("48 HOURS", [("APR 27", "Blink-182 pulls out"), ("APR 27 NIGHT", "Guests in tents"), ("APR 28", "Festival 'postponed'")], 2, "Fyre Festival on Twitter, Apr 28, 2017"), p=0.4)
seg(B, "The Bahamas Ministry of Tourism issued an apology to the visitors. It said it was extremely disappointed in the way the events had unfolded, and stressed that the government had not organized the festival.",
    PARA("APR 28, 2017", "Bahamas Ministry of Tourism apologizes to visitors; says it did not organize the event.", "Ministry statement, as reported by Business Insider and Rolling Stone"), p=0.4)
seg(B, "The organizers promised refunds, and free VIP passes to next year's festival.",
    CARD("THE OFFER", "Free VIP passes\nfor next year.", "Fyre Festival statement, Apr 2017", "Chicago Sun-Times / AP"), p=0.4)
seg(B, "There would be no next year. Not like that, anyway.",
    CP("FY_POLL", mv="pl"), p=0.4)
seg(B, "Within days, the first lawsuits were filed. Ticket holders sued for fraud and breach of contract, and lawyers sought millions on their behalf.",
    CP("FY_FOX", mv="in"), p=0.4)
seg(B, "And people started asking a question that should have been asked months earlier. If tickets brought in millions, and investors put in millions more, where did all of it go?",
    CP("C_CIVIC", mv="pl"), p=0.6)
seg(B, "Before we get there, let's go back to the beach restaurant.",
    CARD("PART SIX", "The people who stayed", None, None, "lime"), p=1.2, m="silence")

B = 6
seg(B, "Maryann Rolle and her husband, Elvis, run the Exuma Point Bar and Grille and a small resort on Great Exuma.",
    CP("FY_ROLLE_CBS", mv="in"), p=0.4, m="human")
seg(B, "In April twenty seventeen, the Fyre organizers booked every room at their resort. And Maryann took on the catering.",
    CP("FY_ROLLE_GN", mv="pl"), p=0.4)
seg(B, "In her own words, on her fundraising page, she pushed herself to the limit, cooking no fewer than a thousand meals a day.",
    NUM("1,000", "meals a day, by her account", "Rolle family GoFundMe, Jan 2019"), p=0.4)
seg(B, "Breakfast, lunch and dinner, prepared at her place and delivered to Coco Plum Beach and Roker's Point, where the festival was being built.",
    CP("FY_ROLLE_WRAL", mv="in"), p=0.4)
seg(B, "She had what she called a good faith contract. She never saw the money.",
    CARD("THE DEAL", "A good-faith contract.", "She says she was never paid", "CBS News, Jan 2019"), p=0.4)
seg(B, "When the festival collapsed, the workers she'd hired still expected their wages. So she paid them. Out of her own savings.",
    CP("FY_ROLLE_RS", mv="pl"), p=0.4)
seg(B, "She told the documentary makers it cost her about fifty thousand dollars. In other interviews, the figure was closer to fifty-five. Either way, it was her life savings.",
    LEDGER("WHAT IT COST HER", [("Wages and food she covered", "~$50,000", "Netflix documentary, 2019"), ("Figure in CBC report", "$55,000", "CBC, Jan 20, 2019"), ("Paid to her by Fyre", "$0", "Her account")], hi=2), p=0.4)
seg(B, "She wasn't the only one. Construction workers, drivers, villa owners and staff across the island said they were owed money for weeks or months of work.",
    CP("FY_ROLLE_SBS", mv="in"), p=0.4)
seg(B, "For the guests, Fyre was a terrible weekend. For a lot of people on Exuma, it was a hole in their finances that lasted for years.",
    CP("FY_ROLLE_CBC2", mv="pl"), p=0.6)
seg(B, "Now. The money.",
    CARD("PART SEVEN", "The money", None, None, "lime"), p=1.2, m="silence")

B = 7
seg(B, "Federal investigators started looking at Billy McFarland almost immediately.",
    CP("C_MOYNIHAN", mv="in"), p=0.4, m="tension")
seg(B, "The criminal complaint, filed in Manhattan, was sworn out by an FBI special agent, Brandon Racz. It focused not on the guests, but on the investors.",
    CARD("THE CASE", "United States v.\nWilliam McFarland", "Southern District of New York · complaint sworn by FBI Special Agent Brandon Racz", "U.S. Attorney's Office, S.D.N.Y."), p=0.4)
seg(B, "The complaint said at least two investors had put in a combined one point two million dollars after being shown false information about the company.",
    NUM("$1.2M", "from two investors named in the complaint", "U.S. v. McFarland, criminal complaint, June 2017"), p=0.4)
seg(B, "As the case grew, prosecutors put the full picture in front of a judge. They said he had used false claims about his earlier business to persuade eighty investors to put twenty four million dollars into Fyre. A separate two million came from another entity.",
    LEDGER("INTO FYRE", [("80 investors", "$24,000,000", "AUSA Greenberg, sentencing"), ("Another entity", "$2,000,000", "AUSA Greenberg, sentencing"), ("Restitution ordered", "$26,000,000", "Judge Buchwald")], hi=0), p=0.4)
seg(B, "And according to the prosecutor, about thirteen million of it went into his private accounts.",
    NUM("$13M", "diverted to private accounts, prosecutors said", "AP, Oct 11, 2018"), p=0.4)
seg(B, "She told the court he used it to fund an extravagant lifestyle. He moved, she said, from an eight thousand dollar a month apartment in Manhattan into a penthouse that cost twenty-one thousand a month.",
    VS(("BEFORE", ["$8,000", "a month, Manhattan apartment"]), ("AFTER", ["$21,000", "a month, penthouse"]), "AP, Oct 11, 2018 · prosecutor's account", hi="R"), p=0.4)
seg(B, "Luxury cars. Frequent trips. Private planes. Those were the prosecutor's words, not ours.",
    CP("FY_KUTV_G", mv="pl"), p=0.4)
seg(B, "So the money was real. The investors were real. The tickets were real. The one thing that never existed was the festival they were all paying for.",
    CP("C_CIVIC", mv="in"), p=0.6)
seg(B, "On June thirtieth, twenty seventeen, two months after the tents, Billy McFarland was arrested.",
    CARD("PART EIGHT", "The arrest", None, None, "red"), p=1.2, m="silence")

B = 8
seg(B, "He was charged with wire fraud and released on bail while the case moved forward.",
    TL("THE CASE", [("JUN 30, 2017", "Arrested"), ("MAR 6, 2018", "Pleads guilty"), ("OCT 11, 2018", "Sentenced")], 0, "U.S. Attorney's Office, S.D.N.Y."), p=0.4, m="tension")
seg(B, "On March sixth, twenty eighteen, he pleaded guilty to two counts of wire fraud.",
    TL("THE CASE", [("JUN 30, 2017", "Arrested"), ("MAR 6, 2018", "Pleads guilty"), ("OCT 11, 2018", "Sentenced")], 1, "AP, Mar 6, 2018"), p=0.4)
seg(B, "Here's the part that turns a disaster into something stranger. While he was out on bail, waiting to be sentenced for fraud, he started another one.",
    CP("FY_KUTV_G", mv="in", over="Out on bail", sub="2018"), p=0.4)
seg(B, "Through a company called NYC VIP Access, he sold tickets to exclusive events. The Met Gala. The Grammys. Coachella. The Super Bowl. Tickets he didn't have.",
    LEDGER("NYC VIP ACCESS · 2018", [("Met Gala", "not available", "Federal charges, 2018"), ("Grammys", "not available", "Federal charges, 2018"), ("Coachella · Super Bowl", "not available", "Federal charges, 2018")], hi=None, note="Tickets sold that he could not provide"), p=0.4)
seg(B, "Prosecutors said he targeted the same kind of customers who'd bought Fyre tickets. That scam brought in more than a hundred thousand dollars.",
    NUM("$100,000+", "from the ticket scheme", "AP, Oct 11, 2018"), p=0.4)
seg(B, "He was arrested again, pleaded guilty to that too in July twenty eighteen, and was held in jail until his sentencing.",
    CP("FY_YAHOO_SENT", mv="pl"), p=0.4)
seg(B, "October eleventh, twenty eighteen. Federal court in Manhattan. Billy McFarland, twenty-six years old, stood in front of Judge Naomi Reice Buchwald.",
    CP("C_MOYNIHAN", mv="in", over="Oct 11, 2018", sub="Federal court, Manhattan"), p=0.4)
seg(B, "According to NPR, he told the court that the thing that pushed him more than anything was fear. Fear of the festival collapsing, and of letting everyone down.",
    PARA("OCT 11, 2018", "McFarland tells the court fear drove him: of collapse, of letting people down.", "NPR, Oct 11, 2018"), p=0.4)
seg(B, "Prosecutors had asked for more than fifteen years. The judge didn't go that far. But she didn't accept his version of events either.",
    VS(("PROSECUTORS ASKED", ["15+ years", "in prison"]), ("THE JUDGE GAVE", ["6 years", "plus 3 years' supervision"]), "AP · NPR, Oct 11, 2018", hi="R"), p=0.4)
seg(B, "She called him a serial fraudster. She said Fyre was not a good idea gone bad, the way he liked to describe it.",
    CARD("JUDGE NAOMI REICE BUCHWALD", "\"Serial fraudster.\"", "Sentencing hearing, Oct 11, 2018", "AP, Oct 11, 2018", "red"), p=0.4)
seg(B, "Bad intent, the judge said, was longstanding. He was a fraudster, she said, and not simply a misguided young man.",
    PARA("OCT 11, 2018", "Judge Buchwald: bad intent was longstanding; not simply a misguided young man.", "AP, Oct 11, 2018 (paraphrased)"), p=0.4)
seg(B, "The prosecutor, Kristy Greenberg, went further. She called him selfish and self-absorbed. And she made a prediction. If he got out of prison soon, she said, she had no doubt he'd be on to the next scam.",
    CARD("THE PREDICTION", "\"On to the next scam.\"", "Assistant U.S. Attorney Kristy Jean Greenberg, Oct 11, 2018", "AP, Oct 11, 2018", "red"), p=0.4)
seg(B, "Hold on to that one too.",
    CP("FY_KOMO", mv="pl"), p=0.4)
seg(B, "Six years in federal prison. Three years of supervision after that. And an order to forfeit twenty six million dollars.",
    NUM("6 YEARS", "and $26 million to forfeit", "U.S. Attorney's Office · AP, Oct 11, 2018", accent="red"), p=0.4)
seg(B, "The U.S. Attorney in Manhattan, Geoffrey Berman, said McFarland had found out the hard way that empty promises don't lead to jet-setting and champagne. They lead to federal prison.",
    PARA("OCT 11, 2018", "U.S. Attorney Geoffrey Berman: empty promises lead to federal prison.", "U.S. Attorney's statement, as reported by AFP/Yahoo"), p=0.6)
seg(B, "That might have been the end. Then, three months later, two documentaries came out in the same week.",
    CARD("PART NINE", "The documentaries", None, None, "lime"), p=1.2, m="silence")

B = 9
seg(B, "In January twenty nineteen, Hulu released Fyre Fraud. A few days later, Netflix released FYRE: The Greatest Party That Never Happened.",
    VS(("HULU · JAN 2019", ["Fyre Fraud", "Documentary"]), ("NETFLIX · JAN 2019", ["FYRE", "Netflix documentary"]), "Release coverage, Jan 2019"), p=0.4, m="human")
seg(B, "Millions of people watched the same footage the guests had lived through. The tents. The airport. The sandwich.",
    CP("FY_EBAY_NBC", mv="in"), p=0.4)
seg(B, "The Netflix film had a complication of its own. It was co-produced by Jerry Media, the agency that had run Fyre's social media marketing. Critics pointed out that the people who helped sell the festival were now helping tell its story.",
    VS(("2016–2017", ["Jerry Media", "Ran Fyre's social promotion"]), ("2019", ["Jerry Media", "Co-produced the Netflix film"]), "Coverage of the Netflix release, Jan 2019"), p=0.4)
seg(B, "The Hulu film, for its part, included a paid interview with McFarland himself. Each documentary criticized the other's choices. Viewers watched both.",
    CP("FY_EBAY_NBC", mv="pl"), p=0.4)
seg(B, "But the scene people talked about most was Maryann Rolle, at her restaurant, describing how she'd emptied her savings to pay her staff.",
    CP("FY_ROLLE_SBS", mv="pl"), p=0.4)
seg(B, "Four days before the Netflix film premiered, the Rolles had opened a GoFundMe. The goal was one hundred and twenty three thousand dollars.",
    NUM("$123,000", "fundraising goal", "Rolling Stone, Jan 2019"), p=0.4)
seg(B, "Three days after the documentary came out, it had passed the goal.",
    CP("FY_ROLLE_RS", mv="in"), p=0.4)
seg(B, "Most of the donations were small. Rolle told CBS that the festival itself hadn't contributed a cent. This was money, she said, that people gave in five and ten dollar donations.",
    PARA("JAN 2019", "Rolle: the donations came in $5 and $10 amounts, not from the festival.", "CBS News, Jan 2019"), p=0.4)
seg(B, "Within a couple of weeks, the fund was past two hundred thousand. CBC reported it topping two hundred and thirty five thousand.",
    LEDGER("THE ROLLES' FUND", [("Goal", "$123,000", "Rolling Stone"), ("10 days in", "$184,669", "Global News"), ("Reported total", "$235,000+", "CBC")], hi=2), p=0.4)
seg(B, "And then she did something nobody required her to do. She said her first priority was paying other people on the island who were still owed wages from Fyre.",
    CP("FY_ROLLE_CBC", mv="pl"), p=0.4)
seg(B, "Years later, she said she'd given about half of the money away.",
    CP("FY_ROLLE_MC", mv="in"), p=0.6)
seg(B, "She also said, with some grace, that the festival had brought a few unexpected good things. The fundraiser, for one. And a wave of curious tourists who wanted to see the place for themselves.",
    CP("FY_ROLLE_GN", mv="pl"), p=0.4)
seg(B, "But when McFarland announced a second festival, she was clear. Even someone who preaches love and forgiveness, she told the Daily Beast, couldn't get behind that.",
    PARA("2023", "Rolle tells the Daily Beast she won't support Fyre Festival II.", "The Daily Beast, via Yahoo"), p=0.5)
seg(B, "Billy McFarland, meanwhile, was in federal prison. And he was already thinking about what came next.",
    CARD("PART TEN", "The sequel", None, None, "red"), p=1.2, m="silence")

B = 10
seg(B, "He was released early, in twenty twenty-two, after serving about four years.",
    TL("AFTER PRISON", [("2022", "Released early"), ("2023", "Fyre II announced"), ("JUL 15, 2025", "Brand sold on eBay")], 0, "NBC · Entrepreneur · Rolling Stone, 2025"), p=0.4, m="tension")
seg(B, "In twenty twenty-three, he announced Fyre Festival two.",
    TL("AFTER PRISON", [("2022", "Released early"), ("2023", "Fyre II announced"), ("JUL 15, 2025", "Brand sold on eBay")], 1, "NBC News, 2025"), p=0.4)
seg(B, "He went on national TV and said that this time things would be different. He said he'd be crazy not to try again.",
    CP("FY_NBCNY", mv="in"), p=0.4)
seg(B, "The new festival was supposed to happen near Playa del Carmen, in Mexico, in the spring of twenty twenty-five. Tickets went on sale with prices from fourteen hundred dollars to one point one million.",
    LEDGER("FYRE II · 2025", [("Cheapest ticket", "$1,400", "Fortune, Jul 2025"), ("Top package", "$1,100,000", "Fortune, Jul 2025"), ("Festival held", "not made", "Postponed, then sold")], hi=1), p=0.4)
seg(B, "The million dollar package included a private jet from Miami, a four bedroom villa and what were described as Fyre experiences.",
    CP("C_PLAYA_F", mv="pl"), p=0.4)
seg(B, "Then came disputes over the Mexican location. The event was postponed. And in April twenty twenty-five, McFarland announced the brand itself was for sale.",
    CP("C_PLAYA_A", mv="in"), p=0.4)
seg(B, "On July fifteenth, twenty twenty-five, the Fyre Festival name, its trademarks and its social media accounts were auctioned on eBay.",
    CP("FY_EBAY_TC", mv="pl", over="Jul 15, 2025", sub="Auction on eBay"), p=0.4)
seg(B, "Forty-two bidders. A hundred and seventy-five bids. Final price, two hundred forty five thousand, three hundred dollars.",
    NUM("$245,300", "final price for the Fyre brand", "Fortune · Rolling Stone, Jul 2025"), p=0.4)
seg(B, "He'd hoped for at least a million. Streaming the auction live, he reacted to the final number in two words. Damn. And then, this sucks, it's so low.",
    CP("FY_EBAY_ENT", mv="in"), p=0.4)
seg(B, "Here's the math that makes that moment sting. The entire brand sold for less than a quarter of one ticket package at his own planned festival.",
    VS(("THE BRAND", ["$245,300", "Sold on eBay"]), ("ONE PACKAGE", ["$1,100,000", "Fyre II 'Prometheus'"]), "Fortune, Jul 16, 2025", hi="L"), p=0.4)
seg(B, "And it barely touches the twenty six million dollars a federal court ordered him to pay back.",
    NUM("$25.75M", "still owed after the sale, per Rolling Stone", "Rolling Stone, Jul 2025", accent="red"), p=0.6)
seg(B, "Remember the prosecutor's prediction in twenty eighteen? That if he got out soon, he'd be on to the next scam? Nobody has charged him over Fyre two. But the first thing he did with his freedom was try to sell the same festival again.",
    VS(("OCT 2018", ["'On to the next scam'", "Prosecutor's prediction"]), ("2023–2025", ["Fyre II", "Tickets sold, festival not held"]), "AP, 2018 · NBC / Fortune, 2025"), p=0.5)
seg(B, "So what was Fyre, really?",
    CP("FY_EBAY_RS", mv="pl"), p=0.5)
seg(B, "It wasn't a festival. It was an advertisement for a festival, so good that it raised millions of dollars and sold thousands of tickets before anyone checked whether the thing being advertised existed.",
    CP("FY_R29", mv="in"), p=0.4)
seg(B, "The orange square worked because it was empty. Everybody filled it with what they wanted to see. Supermodels. Private islands. Being in the right photo.",
    CARD("THE SQUARE", "It worked\nbecause it was empty.", None, None), p=0.5)
seg(B, "The people who checked were a small local website and a woman cooking a thousand meals a day. One asked out loud whether it was a scam. The other paid for it.",
    CP("FY_ROLLE_ABC", mv="pl"), p=0.6)
seg(B, "Next time a post looks perfect, it's worth asking who paid for it. And who's going to pay when it isn't.",
    CP("FY_ST", mv="in"), p=0.6)
seg(B, "Have you ever bought something because of an ad that turned out nothing like the real thing? Tell us in the comments.",
    CARD("YOUR TURN", "Ever been sold\nan orange square?", "Tell us in the comments", None, "lime"), p=3.0, m="end")

BLOCKS = {0: "Cold open", 1: "The square", 2: "The founder", 3: "The island", 4: "Arrival", 5: "The collapse", 6: "The people who stayed",
          7: "The money", 8: "The arrest", 9: "The documentaries", 10: "The sequel"}
THUMBS = [dict(name="thumb_a", photo="FY_ST", words="THEY PAID\n$12,000\nFOR THIS", accent="red"),
          dict(name="thumb_b", photo="FY_CBSPHL", words="THE $12K\nSANDWICH", accent="lime"),
          dict(name="thumb_c", photo="FY_EBAY_TC", words="SOLD FOR\n$245K", accent="red")]
TENTS = ["FY_ST", "FY_WEAR", "FY_JAK", "FY_POLL", "FY_CBC1", "FY_FOX", "FY_N24", "FY_CBSMIA", "FY_SPIN", "FY_R29", "FY_FADER"]
SANDWICH = ["FY_CBSPHL", "FY_FADER", "FY_RS1", "FY_CBSSF"]
ROLLE = ["FY_ROLLE_CBS", "FY_ROLLE_CBC", "FY_ROLLE_CBC2", "FY_ROLLE_RS", "FY_ROLLE_ABC", "FY_ROLLE_MC", "FY_ROLLE_GN", "FY_ROLLE_WRAL", "FY_ROLLE_SBS"]
BILLY = ["FY_NPR_SENT", "FY_KOMO", "FY_KUTV_G", "FY_YAHOO_SENT", "FY_EBAY_TC", "FY_EBAY_FORT", "FY_EBAY_ENT", "FY_EBAY_RS", "FY_NBCNY"]
COURT = ["C_MOYNIHAN", "C_CIVIC", "FY_KOMO", "FY_KUTV_G", "FY_NPR_SENT", "FY_YAHOO_SENT"]
RULES = [
    (("Rolle", "meals", "GoFundMe", "savings", "wages", "Exuma Point", "five and ten"), ROLLE),
    (("Ja Rule",), ["C_JARULE_WS", "C_JARULE_16", "C_JARULE_FH"]),
    (("Jenner", "Ratajkowski", "Hadid", "models", "influencer", "trustee"), ["C_EMRAT", "FY_R29", "FY_SPIN"]),
    (("sandwich", "bread", "cheese", "dinner", "meal", "Starr"), SANDWICH),
    (("Norman's Cay", "Escobar", "Fyre Cay", "smuggling"), ["C_NORMANS", "FY_SPIN"]),
    (("Miami", "charter", "flight", "airport", "plane"), ["C_FYRE_PLANE", "FY_SPIN", "FY_CBSSF"]),
    (("Mexico", "Playa", "Fyre Festival two", "Fyre II"), ["C_PLAYA_F", "C_PLAYA_A", "FY_NBCNY"]),
    (("eBay", "auction", "bidders", "sold"), ["FY_EBAY_TC", "FY_EBAY_NBC", "FY_EBAY_FORT", "FY_EBAY_RS", "FY_EBAY_ENT", "FY_EBAY_EN"]),
    (("court", "judge", "prosecutor", "pleaded", "sentenc", "complaint", "FBI", "arrested", "Berman", "investors", "SEC"), COURT),
    (("tent", "mattress", "gravel", "rain", "luggage", "Blink", "postponed", "Ministry", "refund", "lawsuit"), TENTS),
]
BLOCK_POOL = {0: TENTS[:5] + SANDWICH[:2], 1: ["C_EMRAT", "FY_R29", "FY_SPIN", "FY_RS1", "C_NORMANS"], 2: BILLY[:4] + ["C_JARULE_WS", "C_JARULE_16"],
              3: ["C_NORMANS", "FY_POLL", "FY_SPIN", "C_FYRE_PLANE", "FY_ROLLE_WRAL"], 4: TENTS + SANDWICH, 5: TENTS, 6: ROLLE, 7: COURT + BILLY[:3],
              8: COURT, 9: ROLLE + ["FY_EBAY_NBC"], 10: BILLY[4:] + ["C_PLAYA_F", "C_PLAYA_A"] + ROLLE[:2]}
PLACE = {}
finalize(RULES, BLOCK_POOL, PLACE)
