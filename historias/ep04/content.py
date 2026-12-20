# Episode 04 — Wanda Dench & Jamal Hinton, the wrong-number Thanksgiving text.
# Sources: [ESS] Essence Dec 3 2021 (date Nov 15 2016) · [VAR] Variety via Yahoo Dec 2021 · [WIKI] Wikipedia "Jamal Hinton and Wanda Dench"
# [NPR] NPR Dec 3 2021 & Nov 20 2021 · [CBS] CBS 2021–2022 · [GMA] ABC/GMA 2019–2024 · [BI] Business Insider Nov 2020 (NYT)
# [CX] Complex 2025–2026 · [FOX] Fox News Nov 27 2025 · [AZF] azfamily Nov 27 2025 · [CNN] CNN via CTV/CP24 Nov 26 2026 · [WR/GMA] text lines
from common import *

TITLE = "She Texted the Wrong Number. He Came to Dinner. For 10 Years."
SRCTXT = "Re-created from the screenshots Jamal Hinton posted, as quoted by GMA and others · excerpt"
B = 0
seg(B, "November twenty sixteen. A grandmother in Mesa, Arizona, sends a text to her family about Thanksgiving dinner.",
    CP("C_MESA_E", mv="in", over="Nov 2016", sub="Mesa, Arizona"), p=0.4, m="human")
seg(B, "One of her grandsons has changed his phone number. She doesn't know that. So one of the texts goes to a stranger. A seventeen year old high school senior across town.",
    CLIP("WD_V_ABC1", "ABC15 Arizona, November 2016"), p=0.4)
seg(B, "He has no idea who she is. She has no idea who he is. He could have ignored it. She could have apologized and moved on.",
    CP("WD_ESS", mv="in"), p=0.4)
seg(B, "Instead, he asked if he could still come. And she said yes.",
    MSG([("Jamal", "Can I still get a plate tho?", "R"), ("Wanda", "Of course you can. That's what grandmas do… feed everyone.", "L")], SRCTXT, head="Nov 2016"), p=1.0)
seg(B, "Ten years later, they're still having Thanksgiving together.",
    CP("WD_AZF", mv="pl"), p=0.4)
seg(B, "In between, they've been through a pandemic, a death, a cancer diagnosis, a wedding, a TV game show, brand deals, and two different movie announcements.",
    TL("TEN YEARS", [("2016", "The text"), ("2020", "Lonnie dies"), ("2024", "Cancer"), ("2025", "Year ten")], None, "Wikipedia · CBS · Complex · Fox News"), p=0.4)
seg(B, "This is the story of Wanda Dench and Jamal Hinton. It's one of the gentlest stories the internet has ever produced. And it almost didn't happen, because of a phone number.",
    CP("WD_CBS", mv="in"), p=0.6)
seg(B, "Let's start with the text.",
    CARD("PART ONE", "The text", None, None, "lime"), p=1.2, m="silence")

B = 1
seg(B, "Wanda Dench was in her late fifties. Married to Lonnie, her husband of four decades. A grandmother who liked to have the whole family over for the holidays.",
    CP("WD_GMA20", mv="in"), p=0.4, m="human")
seg(B, "According to Essence, the date was November fifteenth, twenty sixteen. She was sending out her Thanksgiving plans, the way she did every year.",
    PARA("NOV 15, 2016", "Wanda Dench texts Thanksgiving plans to family, including a number she thinks is her grandson's.", "Essence, Dec 3, 2021"), p=0.4)
seg(B, "She wanted to make sure her grandson was coming. Dinner at three p.m.",
    CARD("THE INVITE", "Thanksgiving.\n3 p.m.", "As described by Variety, 2021", "Variety, via Yahoo"), p=0.4)
seg(B, "The number she had wasn't his anymore. It had recently been assigned to someone else. Jamal Hinton, a senior at Desert Vista High School in Phoenix.",
    VS(("THE SENDER", ["Wanda Dench", "Grandmother, Mesa, AZ"]), ("THE RECEIVER", ["Jamal Hinton", "17, Desert Vista High School"]), "Wikipedia · azfamily", hi=None), p=0.4)
seg(B, "Jamal got the message, apparently in the middle of the school day. A Thanksgiving invitation from a number he didn't recognize.",
    CP("WD_GGG", mv="pl"), p=0.4)
seg(B, "So he asked who it was. And the answer came back.",
    MSG([("Wanda", "Your grandma.", "L")], SRCTXT, head="Nov 2016"), p=1.0)
seg(B, "Now, Jamal knew his grandma. And this wasn't her. According to the screenshots, he asked for a picture.",
    CP("WD_YH1", mv="in"), p=0.4)
seg(B, "She sent a selfie. He sent one back. Two strangers looking at each other's faces through a phone. A white grandmother in her late fifties and a Black teenager, in the weeks right after a very divisive presidential election.",
    VS(("HER", ["Wanda", "Late 50s"]), ("HIM", ["Jamal", "17"]), "Wikipedia · The New York Times, 2016"), p=0.4)
seg(B, "The New York Times would later describe their story as a holiday reprieve from a racially tense election year.",
    PARA("NOV 2016", "The New York Times calls it a holiday reprieve from a racially tense election year.", "As cited by Wikipedia"), p=0.4)
seg(B, "Then Jamal sent the line that made the whole thing famous. He asked if he could still get a plate.",
    MSG([("Jamal", "Can I still get a plate tho?", "R")], SRCTXT, head="Nov 2016"), p=0.8)
seg(B, "It was a joke. Mostly. And Wanda answered it like a grandmother.",
    MSG([("Jamal", "Can I still get a plate tho?", "R"), ("Wanda", "Of course you can. That's what grandmas do… feed everyone.", "L")], SRCTXT, head="Nov 2016"), p=1.2)
seg(B, "Jamal took screenshots of the conversation and posted them on Twitter.",
    CLIP("WD_V_ABC3", "ABC15 Arizona, November 2016"), p=0.4)
seg(B, "The internet did what the internet does. The screenshots spread everywhere. People started asking the only question that mattered. Is he actually going?",
    CP("WD_WNYC", mv="pl"), p=0.6)
seg(B, "He was.",
    CARD("PART TWO", "The first dinner", None, None, "lime"), p=1.2, m="silence")

B = 2
seg(B, "Before we get to the dinner, it's worth stopping on how this happened in the first place. Because it's not as rare as it sounds.",
    CARD("A SIDE NOTE", "The number.", None, None), p=0.5)
seg(B, "In the United States, when someone gives up a phone number, it doesn't disappear. Carriers put it back in the pool and hand it to someone new.",
    CP("C_MESA_E", mv="in"), p=0.4)
seg(B, "According to the Federal Communications Commission, about thirty five million phone numbers are disconnected and made available for reassignment every single year.",
    NUM("~35 MILLION", "U.S. numbers disconnected and reassigned each year", "FCC, 2018"), p=0.4)
seg(B, "Under federal rules, a disconnected number has to sit unused for at least forty-five days before it can be reassigned. After that, it's anybody's.",
    NUM("45 DAYS", "minimum wait before a number is reassigned", "FCC rules, as summarized by Jones Day, 2019"), p=0.4)
seg(B, "For most people, that means the occasional wrong call. A debt collector looking for a stranger. A dentist reminder for someone you've never met. A group chat you didn't sign up for.",
    CP("WD_GGG", mv="pl"), p=0.4)
seg(B, "The FCC even set up a national database of reassigned numbers, mostly to cut down on calls meant for the previous owner.",
    PARA("DEC 12, 2018", "FCC adopts rules creating a reassigned numbers database to reduce unwanted calls.", "FCC press release"), p=0.4)
seg(B, "In other words, Jamal's phone receiving a text meant for someone else was ordinary. Thirty five million times a year ordinary. What happened next was not.",
    CP("WD_ESS", mv="in"), p=0.6)
seg(B, "On Thanksgiving Day, twenty sixteen, Jamal Hinton showed up at Wanda Dench's house.",
    CLIP("WD_V_ABC2", "ABC15 Arizona, Thanksgiving 2016", "Thanksgiving 2016"), p=0.4, m="human")
seg(B, "He posted a selfie with her. The caption was simple. So this just happened.",
    PARA("THANKSGIVING 2016", "Jamal posts a selfie with Wanda: \"So this just happened.\"", "Twitter, as captioned in CNN's report"), p=0.4)
seg(B, "Lonnie was there too. Wanda's husband. By every account, he was as welcoming as she was.",
    CLIP("WD_V_ABC4", "ABC15 Arizona, Thanksgiving 2016"), p=0.4)
seg(B, "Later, people would ask how that first dinner went. Wanda said it best years afterward. She told NBC she felt there was no generation gap at all. Like they'd just been pals forever.",
    CARD("WANDA DENCH", "\"No generation gap\nat all.\"", "To NBC News, Nov 2025", "NBC News", "lime"), p=0.4)
seg(B, "And that could have been the end. A cute holiday story. A few days of headlines. Then everyone forgets.",
    CP("WD_WWNO", mv="in"), p=0.4)
seg(B, "Think about how many ways that first evening could have gone wrong. A teenager walking into a house full of strangers, with half the internet watching to see what happened. A family welcoming someone they knew only from a selfie.",
    CP("WD_GRIO", mv="in"), p=0.4)
seg(B, "Any awkwardness would have been screenshotted, analyzed and memed. And instead, the photo that came out of it was just two people smiling at a kitchen table.",
    CP("WD_NBC", mv="pl"), p=0.4)
seg(B, "Jamal himself expected exactly that. He said later that the first year, he thought they'd have their fifteen minutes of fame, like everybody does, and then everyone would move on.",
    PARA("2026", "Jamal: he expected fifteen minutes of fame, then for everyone to move on.", "CNN, via CTV News, Nov 2026"), p=0.4)
seg(B, "That's not what happened. Because a year later, Wanda sent another text.",
    CARD("PART THREE", "Year two", None, None, "lime"), p=1.2, m="silence")

B = 3
seg(B, "In twenty seventeen, the two had been staying in touch. Wanda gave Jamal advice about life and his career. And when Thanksgiving came around again, she invited him back.",
    TL("THE TRADITION", [("2016", "First dinner"), ("2017", "Year two"), ("2018", "Year three"), ("2019", "Year four")], 1, "Wikipedia · GMA"), p=0.4, m="human")
seg(B, "This time it wasn't an accident.",
    CP("WD_YH2", mv="in"), p=0.4)
seg(B, "He came, and he brought his girlfriend, Mikaela. On Twitter, he shared the photos from twenty sixteen and twenty seventeen side by side. That post got more than a hundred and ninety thousand likes.",
    NUM("191,200", "likes on the 2017 side-by-side post", "Yahoo, citing Jamal Hinton's post of Nov 23, 2017"), p=0.4)
seg(B, "Now it wasn't a one-time story. It was a tradition. And people started checking in every November to see if it was still going.",
    CP("WD_YH19", mv="pl"), p=0.4)
seg(B, "In twenty eighteen, year three, it was. Lonnie and Mikaela were both in the photos now. Four people, around one table.",
    TL("THE TRADITION", [("2016", "First dinner"), ("2017", "Year two"), ("2018", "Year three"), ("2019", "Year four")], 2, "GMA, Nov 26, 2018"), p=0.4)
seg(B, "That year, Jamal posted a video of their dinner on YouTube. In it, Wanda said something that sums up the whole story better than anyone else has. Family is more than blood. It's the people you want to be with.",
    CARD("WANDA DENCH, 2018", "\"Family is more\nthan blood.\"", "Thanksgiving video, 2018", "As quoted by NPR, Nov 2021", "lime"), p=0.6)
seg(B, "In twenty nineteen, the tradition flipped. For the first time, Jamal's side hosted. Dinner was at the home of Mikaela's aunt.",
    TL("THE TRADITION", [("2016", "First dinner"), ("2017", "Year two"), ("2018", "Year three"), ("2019", "Year four")], 3, "GMA, Nov 2019 · Wikipedia"), p=0.4)
seg(B, "Wanda told the Today show that when Mikaela invited them, she said yes before Mikaela even finished the sentence. She was excited to meet everybody. And, she added, not to have to cook.",
    CP("WD_YH19", mv="in"), p=0.4)
seg(B, "That fall, Jamal also posted a video of the four of them, Wanda, Lonnie, Mikaela and himself, at a pumpkin patch. It wasn't just Thanksgiving anymore. They were part of each other's lives.",
    CP("WD_CX6", mv="pl"), p=0.4)
seg(B, "Jamal by then had a full-time job. He told Good Morning America that Wanda was a really good person, and that he really enjoyed the time he spent with her.",
    CP("WD_GMA20", mv="in"), p=0.6)
seg(B, "Then came twenty twenty.",
    CARD("PART FOUR", "Lonnie", None, None, "red"), p=1.2, m="silence")

B = 4
seg(B, "In the spring of twenty twenty, as the pandemic spread across the United States, Wanda and Lonnie both got sick. Both were hospitalized with COVID nineteen.",
    CLIP("WD_V_COVID", "ABC15 Arizona, April 2020"), p=0.4, m="tension")
seg(B, "Wanda recovered. Lonnie didn't. He died on April fifth, twenty twenty, of complications from the virus.",
    CARD("APRIL 5, 2020", "Lonnie Dench", "Died of complications from COVID-19", "GMA, 2020 · NPR, Dec 2021", "red"), p=1.2)
seg(B, "They had been married for more than four decades.",
    CP("WD_CBS6", mv="pl"), p=0.6)
seg(B, "A few days later, Jamal posted a video of himself with Wanda and Lonnie, sharing lunch. The caption said, we miss you Lonnie.",
    PARA("APR 9, 2020", "Jamal posts a video of lunch with Wanda and Lonnie: \"We miss you Lonnie.\"", "Twitter, as reported by Black Enterprise"), p=0.6)
seg(B, "Lonnie had believed in what the two of them had started. He'd once described the tradition as part of a plan toward healing the country.",
    CARD("LONNIE DENCH", "A plan toward\n\"healing the country.\"", "As quoted by Complex, 2025", "Complex", "lime"), p=0.6)
seg(B, "That summer, Jamal and Mikaela cooked dinner for Wanda and filmed it. On camera, they asked her how she was coping.",
    CP("WD_BI20", mv="in"), p=0.4)
seg(B, "And when November came, there was the obvious question. Would Thanksgiving still happen, in the middle of a pandemic, without Lonnie?",
    CLIP("WD_V_WT", "What's Trending, 2020"), p=0.4)
seg(B, "Jamal's answer, in a statement to CNN, was that Lonnie would have been very angry if they didn't have Thanksgiving together.",
    PARA("NOV 2020", "Jamal: Lonnie \"would have been very angry\" if they skipped Thanksgiving.", "Statement to CNN, as quoted by Complex"), p=0.4)
seg(B, "So they did it carefully. Everyone got tested first. A small group. Wanda, her daughter, her grandson, Jamal and Mikaela. On the Friday after Thanksgiving.",
    LEDGER("YEAR FIVE · 2020", [("Guests", "5", "Wanda · daughter · grandson · Jamal · Mikaela"), ("Date", "the day after", "Friday after Thanksgiving"), ("Before dinner", "all tested", "Business Insider, citing the NYT")], hi=None), p=0.4)
seg(B, "In the photo Jamal shared, the three of them stand together holding a framed picture of Lonnie. Next to it, a print of the very first photo from twenty sixteen.",
    CP("WD_IH22", mv="in"), p=0.6)
seg(B, "Year five. The first one without him.",
    CP("WD_HNHH", mv="pl"), p=0.8)
seg(B, "It's worth pausing on what Jamal did that year. He was twenty-one. He could easily have let the tradition fade. A grieving family, a pandemic, a good excuse to skip a year. Nobody would have blamed him.",
    CP("WD_BI20", mv="in"), p=0.4)
seg(B, "Instead, he showed up more. Lunch videos. Dinners in the summer. Checking in. The kid who got a text by mistake had become one of the people Wanda leaned on.",
    CARD("2020", "He showed up more.", None, None, "lime"), p=0.6)
seg(B, "The next year, Hollywood called.",
    CARD("PART FIVE", "The movie", None, None, "lime"), p=1.2, m="silence")

B = 5
seg(B, "In November twenty twenty-one, Wanda texted Jamal again. On purpose, this time. She wrote that it would bring her great joy if he, Mikaela and his family would come share good food and great conversation. She signed it, your friend always, Wanda.",
    PARA("NOV 2021", "Wanda's invitation: \"It would bring me great joy…\" signed \"Your friend always, Wanda.\"", "Black Enterprise, Nov 17, 2021"), p=0.4, m="human")
seg(B, "Jamal posted it with four words. We are all set for year six.",
    CLIP("WD_V_6", "A Plus, 2021", "Year six"), p=0.4)
seg(B, "A few weeks later, Netflix made an announcement. It was developing a feature film about their story. The working title was The Thanksgiving Text.",
    HEAD("Netflix", "December 2021", "The Thanksgiving Text", "Feature film announced, based on the true story · NPR, CBS, Variety", hi_note=False), p=0.4)
seg(B, "Netflix's description called it a deep friendship formed despite their very different backgrounds.",
    CP("WD_WSET", mv="pl"), p=0.4)
seg(B, "The screenplay was to be written by Abdul Williams. For two people who'd met by accident five years earlier, it was a surreal thing to read about themselves.",
    CP("WD_ESS7", mv="in"), p=0.4)
seg(B, "Jamal said they were excited to share their story with the world.",
    CP("WD_CBS", mv="in"), p=0.4)
seg(B, "It was a big moment. A wrong number turned into a movie deal. And it's also where this story teaches you something about how the entertainment business works. Because years went by, and the Netflix film didn't come out.",
    CARD("THE CATCH", "Announced.\nNot released.", "As of 2026, no Netflix release", None), p=0.5)
seg(B, "Meanwhile, the real thing kept going. In twenty twenty-two, year seven. Jamal was twenty-two now. Wanda was sixty-five. They hung out outside of Thanksgiving too, like the day Wanda got a tattoo.",
    CLIP("WD_V_7", "People, 2022", "Year seven"), p=0.4)
seg(B, "In twenty twenty-three, the two of them went on the TBS game show The Cube together, competing for up to two hundred and fifty thousand dollars.",
    CP("WD_GMA23", mv="in", over="2023", sub="TBS's The Cube"), p=0.4)
seg(B, "That year's Thanksgiving, number eight, was hosted with help from Airbnb.",
    CP("WD_GMA23", mv="pl"), p=0.4)
seg(B, "The brand deals had started. And some people online grumbled about that. Was this still a sweet story, or was it now a business?",
    CP("WD_BE", mv="in"), p=0.4)
seg(B, "It's a fair question. But look at it from their side. Two ordinary people who happened to go viral, and who kept showing up for each other for years after the cameras could have lost interest. If companies wanted to pay for the turkey, it's hard to call that a betrayal.",
    CP("WD_GRIO", mv="pl"), p=0.6)
seg(B, "Jamal had also been building something of his own. In May twenty twenty-two, at twenty-three, he opened a car wrapping, painting and tinting shop in Tempe, Arizona, called Wrap-A-Lot.",
    CP("WD_BE_WRAP", mv="in", over="May 2022", sub="Wrap-A-Lot · Tempe, Arizona"), p=0.4)
seg(B, "He put up a billboard for it. And on that billboard was a photo of him, at Thanksgiving, with Wanda and Lonnie.",
    CP("WD_BLAV_WRAP", mv="pl"), p=0.4)
seg(B, "People online noticed. One replied that putting them up there was elite.",
    CP("WD_BLAV", mv="in"), p=0.4)
seg(B, "Then, on Thanksgiving twenty twenty-two, year seven, Jamal announced something new. He and Wanda had gone into business together. A company called Black M P, selling alkaline water.",
    PARA("NOV 2022", "Jamal: \"From year 1 as strangers, to year 7 as family, but now BUSINESS PARTNERS!\"", "Twitter, as quoted by Black Enterprise, Nov 29, 2022"), p=0.4)
seg(B, "From strangers, he wrote, to family, to business partners.",
    VS(("2016", ["Strangers", "A wrong number"]), ("2022", ["Business partners", "Year seven"]), "Black Enterprise, Nov 2022"), p=0.4)
seg(B, "On the Today show that year, Jamal said he'd told Wanda that the cameras and the fame could stop tomorrow, and nothing would change between them. Wanda agreed. He's in my heart for life, she said.",
    CARD("WANDA DENCH, 2022", "\"He's in my heart\nfor life.\"", "Today show, Nov 2022", "As quoted by Black Enterprise", "lime"), p=0.6)
seg(B, "And then, in twenty twenty-four, the story got hard again.",
    CARD("PART SIX", "Year nine", None, None, "red"), p=1.2, m="silence")

B = 6
seg(B, "In twenty twenty-four, Jamal shared that Wanda had been diagnosed with breast cancer, and was going through chemotherapy.",
    CP("WD_CX2", mv="in"), p=0.4, m="tension")
seg(B, "Jamal had announced he'd host that year. He'd posted a collage of their photos over the years and written that he was excited to host Thanksgiving for Wanda and himself.",
    PARA("NOV 2024", "Jamal: \"Excited to announce that I'm hosting Thanksgiving this year for Wanda and I!\"", "Instagram, as quoted by ABC News"), p=0.4)
seg(B, "But with Wanda in treatment, they couldn't be together in person. For the first time in nine years, Thanksgiving happened over a video call.",
    CARD("YEAR NINE · 2024", "A video call.", "Wanda was undergoing chemotherapy", "Complex, 2025", "white"), p=0.6)
seg(B, "It wasn't the same. But it counted. Nine years, nine Thanksgivings. Not one skipped.",
    CP("WD_GMA24", mv="pl"), p=0.4)
seg(B, "Wanda had told people before what Jamal meant to her. That he'd changed her life, and changed how she saw young people. That she'd learned to be open to friendships she never would have expected.",
    CP("WD_BE_BIZ", mv="pl"), p=0.4)
seg(B, "In a post that year, Jamal wrote that they were so blessed to find a genuine friendship, brought together by God, from a mistaken text message.",
    CP("WD_ABC7", mv="in"), p=0.6)
seg(B, "And in twenty twenty-five, there was good news.",
    CARD("PART SEVEN", "Year ten", None, None, "lime"), p=1.2, m="silence")

B = 7
seg(B, "By the fall of twenty twenty-five, Wanda told Fox News Digital she was officially cancer-free.",
    CP("WD_FOX", mv="in", over="2025", sub="Cancer-free"), p=0.4, m="human")
seg(B, "She also said that meeting Jamal was the best thing ever, and that she was saying it from her heart.",
    CARD("WANDA DENCH, 2025", "\"Meeting Jamal was\nthe best thing ever.\"", "To Fox News Digital, Nov 2025", "Fox News", "lime"), p=0.4)
seg(B, "Thanksgiving number ten. Jamal hosted. The meal was catered as part of a partnership with Green Giant, which was celebrating its own hundredth anniversary.",
    LEDGER("YEAR TEN · 2025", [("Host", "Jamal", "Express Tribune / Fox News"), ("Partner", "Green Giant", "Brand's 100th anniversary"), ("Wanda", "cancer-free", "Fox News Digital")], hi=0), p=0.4)
seg(B, "Jamal said that sharing their tenth year alongside Green Giant's hundredth made the holiday feel especially meaningful. They even shared recipes, including a green bean casserole.",
    CP("WD_AOL", mv="pl"), p=0.4)
seg(B, "On November twenty-seventh, twenty twenty-five, they sat down together. Ten Thanksgivings after the wrong number.",
    CLIP("WD_V_10", "What's Trending, 2025", "Year ten"), p=0.4)
seg(B, "Jamal summed it up in one line. Ten Thanksgivings ago, a simple text brought us together.",
    CARD("JAMAL HINTON", "\"Ten Thanksgivings ago,\na simple text brought\nus together.\"", "Nov 2025", "iHeart", "lime"), p=0.6)
seg(B, "NBC reported on everything those years had held. Jamal growing up. The pandemic. Losing Lonnie. Wanda's cancer treatment. And still, every year, a table.",
    CP("WD_NBC", mv="pl"), p=0.6)
seg(B, "And twenty twenty-six brought a new chapter.",
    CARD("PART EIGHT", "Year eleven", None, None, "lime"), p=1.2, m="silence")

B = 8
seg(B, "This year, CNN reported Jamal's recent marriage, among the big moments the two had seen each other through.",
    CP("WD_CP24", mv="in"), p=0.4, m="human")
seg(B, "Days before Thanksgiving twenty twenty-six, CNN found them sitting side by side on a park bench in Arizona, planning the logistics of dinner number eleven.",
    CP("WD_CTV", mv="pl"), p=0.4)
seg(B, "Wanda joked that somehow, Jamal has managed to get out of cooking every Thanksgiving. Although, she admitted, he's lent a hand in the past.",
    PARA("NOV 2026", "Wanda jokes that Jamal has somehow gotten out of cooking each Thanksgiving.", "CNN, via CP24, Nov 26, 2026"), p=0.4)
seg(B, "And there was news. On November nineteenth, Jamal announced on Instagram that Lifetime would turn their story into a movie, The Thanksgiving Grandma, aimed for around next Thanksgiving.",
    HEAD("Lifetime", "Announced Nov 19, 2026", "The Thanksgiving Grandma", "Movie planned for around Thanksgiving 2027 · Complex · CNN", hi_note=False), p=0.4)
seg(B, "He said the network believed in their story.",
    CP("WD_CXL", mv="in"), p=0.4)
seg(B, "So, after one announcement that never made it to screen, there's a second one. Maybe this one will arrive. Either way, the tradition never needed a movie to keep going.",
    VS(("2021", ["Netflix", "Thanksgiving Text · unreleased"]), ("2026", ["Lifetime", "Thanksgiving Grandma · planned"]), "NPR · Complex · CNN"), p=0.6)
seg(B, "Before we talk about why this story lasts, let's put the whole decade in one place.",
    CARD("PART NINE", "Ten years, one table", None, None, "lime"), p=1.2, m="silence")

B = 9
seg(B, "Twenty sixteen. A wrong number, a selfie, and a plate. Jamal is seventeen.",
    CP("WD_GRIO", mv="in", over="2016", sub="Year one"), p=0.4, m="human")
seg(B, "Twenty seventeen. He comes back on purpose, with Mikaela. The side-by-side photos go viral all over again.",
    CP("WD_YH2", mv="pl", over="2017", sub="Year two"), p=0.4)
seg(B, "Twenty eighteen. Four people at the table. Wanda says family is more than blood.",
    CP("WD_HNHH", mv="in", over="2018", sub="Year three"), p=0.4)
seg(B, "Twenty nineteen. Jamal's side hosts for the first time. Wanda doesn't have to cook.",
    CP("WD_YH19", mv="pl", over="2019", sub="Year four"), p=0.4)
seg(B, "Twenty twenty. Lonnie is gone. A small, tested, careful dinner on the Friday after Thanksgiving, with his photo in their hands.",
    CP("WD_IH22", mv="in", over="2020", sub="Year five"), p=0.4)
seg(B, "Twenty twenty-one. A text on purpose, signed your friend always. And a movie announcement.",
    CP("WD_NPR21", mv="pl", over="2021", sub="Year six"), p=0.4)
seg(B, "Twenty twenty-two. A car shop, a billboard, and a water company with two unlikely co-founders.",
    CP("WD_BE_BIZ", mv="in", over="2022", sub="Year seven"), p=0.4)
seg(B, "Twenty twenty-three. A game show, and dinner number eight.",
    CP("WD_GMA23", mv="pl", over="2023", sub="Year eight"), p=0.4)
seg(B, "Twenty twenty-four. Chemotherapy. Thanksgiving on a screen.",
    CP("WD_GMA24", mv="in", over="2024", sub="Year nine"), p=0.4)
seg(B, "Twenty twenty-five. Cancer-free. Jamal hosts. Ten years.",
    CP("WD_AZF", mv="pl", over="2025", sub="Year ten"), p=0.4)
seg(B, "Twenty twenty-six. A wedding, a park bench, and a new movie on the way.",
    CP("WD_CP24", mv="in", over="2026", sub="Year eleven"), p=0.8)
seg(B, "So why does this story keep coming back every November?",
    CARD("PART TEN", "Why it lasts", None, None, "lime"), p=1.2, m="silence")

B = 9
B = 10
seg(B, "Most viral stories are about a single moment. A clip, a screenshot, a reaction. They burn hot for a week and they're gone.",
    CP("WD_ROOT", mv="in"), p=0.4, m="human")
seg(B, "This one is about something that takes the opposite of a moment. Showing up. Again and again. Even when it's inconvenient, even when it's sad, even when it's on a video call.",
    TL("SHOWING UP", [("2016", "Accident"), ("2017–19", "Habit"), ("2020", "Grief"), ("2024", "Video call"), ("2026", "Year eleven")], 4, "CBS · GMA · Complex · CNN"), p=0.4)
seg(B, "The first text was a mistake. Everything after it was a choice. Two people kept choosing it.",
    CARD("THE DIFFERENCE", "The first text\nwas a mistake.", "Everything after was a choice", None), p=0.6)
seg(B, "There's also the timing. The first dinner happened right after one of the most divisive elections in recent American history. People were desperate for proof that strangers from different backgrounds could still sit down together.",
    CP("WD_GRIO", mv="pl"), p=0.4)
seg(B, "And there's something about the format, too. Thanksgiving comes once a year. That gave the internet a built-in reason to check back. Every November, a new photo. Older faces. Sometimes new faces. Sometimes one missing.",
    TL("EVERY NOVEMBER", [("2016", "Two"), ("2018", "Four"), ("2020", "Lonnie's photo"), ("2025", "Year ten")], None, "Jamal Hinton's annual posts, as reported"), p=0.4)
seg(B, "It's like a family photo album that millions of strangers got to flip through, one page a year.",
    CP("WD_HNHH", mv="pl"), p=0.4)
seg(B, "Lonnie understood that. That's why he called it a plan toward healing the country. He was half joking. And half not.",
    CP("WD_CBS6", mv="in"), p=0.4)
seg(B, "And there's the simplest reason of all. Jamal asked if he could still get a plate. Wanda said yes. Everybody has wanted, at some point, to be the person who gets that answer.",
    MSG([("Jamal", "Can I still get a plate tho?", "R"), ("Wanda", "Of course you can. That's what grandmas do… feed everyone.", "L")], SRCTXT, head="Nov 2016"), p=1.0)
seg(B, "Wanda put it in four words back in twenty eighteen. Family is more than blood.",
    CP("WD_NPR21", mv="pl"), p=0.6)
seg(B, "If you've watched some of our other episodes, you know how often stories like this go wrong. A fundraiser built on a lie. A viral hero who turns out to be something else. The internet has taught a lot of people to wait for the twist.",
    CP("WD_ROOT", mv="in"), p=0.4)
seg(B, "This story has been watched closely, every year, for a decade. Reporters have checked in. The two of them have been on national TV, on a game show, in business together. And the twist never came.",
    CARD("THE TWIST", "There isn't one.", "Ten years of public check-ins", None, "lime"), p=0.6)
seg(B, "Sometimes the most surprising ending is that the nice thing was real.",
    CP("WD_AZF", mv="pl"), p=0.6)
seg(B, "So the next time a wrong number lights up your phone, maybe don't just delete it. You never know who's on the other side, or how many Thanksgivings they've got planned.",
    CP("WD_FOX", mv="in"), p=0.6)
seg(B, "Have you ever made a real friend by accident? Tell us how in the comments.",
    CARD("YOUR TURN", "Ever made a friend\nby accident?", "Tell us in the comments", None, "lime"), p=3.0, m="end")

BLOCKS = {0: "Cold open", 1: "The text", 2: "The first dinner", 3: "Year two", 4: "Lonnie", 5: "The movie", 6: "Year nine", 7: "Year ten",
          8: "Year eleven", 9: "Ten years, one table", 10: "Why it lasts"}
THUMBS = [dict(name="thumb_a", photo="WD_AZF", words="WRONG\nNUMBER.\n10 YEARS.", accent="lime"),
          dict(name="thumb_b", photo="WD_IH22", words="GRANDMA\nTEXTED\nA STRANGER", accent="lime"),
          dict(name="thumb_c", photo="WD_FOX", words="CAN I STILL\nGET A PLATE?", accent="red")]
EARLY = ["WD_NPR", "WD_ESS", "WD_YH1", "WD_WNYC", "WD_WWNO", "WD_NBC", "WD_GRIO", "WD_GGG", "WD_YH2", "WD_YH19", "WD_GMA20"]
LONNIE = ["WD_CBS6", "WD_IH22", "WD_HNHH", "WD_BI20", "WD_BE21", "WD_GMA20", "WD_NPR", "WD_AJC"]
MOVIE = ["WD_CBS", "WD_WSET", "WD_ESS", "WD_NPR21", "WD_CBS7", "WD_ESS7", "WD_CX6", "WD_GMA23", "WD_CC", "WD_CXL"]
LATE = ["WD_AZF", "WD_FOX", "WD_AOL", "WD_TRIB", "WD_CX1", "WD_CX2", "WD_IH", "WD_BE", "WD_GGG", "WD_ROOT", "WD_WR1", "WD_WR2", "WD_BLAV", "WD_NBC", "WD_GMA24", "WD_ABC7"]
NOW = ["WD_CTV", "WD_CP24", "WD_CXL", "WD_CC"]
RULES = [
    (("Lonnie", "COVID", "hospital", "angry", "framed"), LONNIE),
    (("Netflix", "movie", "film", "Hollywood"), MOVIE),
    (("Lifetime", "married", "park bench", "eleven"), NOW),
    (("cancer", "chemo", "video call"), ["WD_CX2", "WD_GMA24", "WD_ABC7", "WD_FOX"]),
    (("Green Giant", "ten", "tenth"), LATE[:8]),
    (("Mesa", "Arizona"), ["C_MESA_E"] + EARLY[:3]),
]
BLOCK_POOL = {0: EARLY[:6] + ["C_MESA_E"], 1: EARLY, 2: EARLY[5:] + NOW[:2], 3: EARLY[8:] + ["WD_CX6", "WD_HNHH", "WD_NPR21"], 4: LONNIE,
              5: MOVIE, 6: ["WD_CX2", "WD_GMA24", "WD_ABC7", "WD_CX1"], 7: LATE, 8: NOW + LATE[:3], 9: EARLY + LONNIE + MOVIE[:4] + LATE[:4], 10: LATE + EARLY[:4]}
PLACE = {}
finalize(RULES, BLOCK_POOL, PLACE)
