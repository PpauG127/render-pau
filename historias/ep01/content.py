# Episode 01 — "They Raised $400,000 for Him. Then He Sued Them."
# Content file: narration (vo), on-screen visual spec (v), pause after (p, seconds), music cue (m).
# vo is written for the speech engine (numbers spelled out). Visual text is what viewers read.
# Source keys: [1] federal complaint U.S. v. D'Amico (FBI affidavit)  [2] Burlington County probable-cause affidavit
# [3] Inquirer Nov 21 2017 + 2018 editor's note  [4] Inquirer timeline  [5] DOJ plea release Mar 6 2019
# [6] DOJ sentencing release Oct 3 2022  [7] CBS Philadelphia / AP Dec 25 2018  [8] NPR/AP Jan 7 2023 (state sentences)
# [9] Inquirer Aug 5 2022 (D'Amico state sentence)

S = []
def seg(block, vo, v, p=0.5, m=None, src=""):
    S.append(dict(block=block, vo=vo, v=v, p=p, m=m, src=src))

# Visual constructors ---------------------------------------------------------
def P(img, fx=.5, fy=.5, mv="in", tag="Illustrative photo", over=None, sub=None, small=None):
    return dict(t="photo", img=img, fx=fx, fy=fy, mv=mv, tag=tag, over=over, sub=sub, small=small)
def CARD(kicker, big, sub=None, src=None, accent="white", bg=None):
    return dict(t="card", kicker=kicker, big=big, sub=sub, src=src, accent=accent, bg=bg)
def NUM(value, label, src=None, accent="lime", bg=None, note=None):
    return dict(t="num", value=value, label=label, src=src, accent=accent, bg=bg, note=note)
def TIMES(stage, src="U.S. v. D'Amico · FBI affidavit ¶7–8 · times Eastern"):
    return dict(t="times", stage=stage, src=src)
def CAMP(stage):
    return dict(t="camp", stage=stage)
def TL(title, items, hi, src=None):
    return dict(t="tl", title=title, items=items, hi=hi, src=src)
def MSG(bubbles, tag, head=None):
    return dict(t="msg", bubbles=bubbles, tag=tag, head=head)
def PARA(date, text, src):
    return dict(t="para", date=date, text=text, src=src)
def DOC(src, lines, hl=None, label="Transcribed excerpt"):
    return dict(t="doc", src=src, lines=lines, hl=hl, label=label)
def LEDGER(title, rows, hi=None, note=None):
    return dict(t="ledger", title=title, rows=rows, hi=hi, note=note)
def HEAD(outlet, date, headline, note=None, hi_note=False):
    return dict(t="head", outlet=outlet, date=date, headline=headline, note=note, hi_note=hi_note)
def VS(left, right, src=None, hi=None):
    return dict(t="vs", left=left, right=right, src=src, hi=hi)
def ROLES(hi):
    return dict(t="roles", hi=hi)
def DOTS(stage):
    return dict(t="dots", stage=stage)

import docfind as _df
FEDSRC = "U.S. v. Mark D'Amico, D.N.J. · criminal complaint, FBI affidavit"
PCSRC = "Burlington County Prosecutor's Office · affidavit of probable cause"
_X = dict(FED_PDF=(0.08, 0.93), PC_PDF=(0.04, 0.96), BCPO_PR=(0.06, 0.94))
def _lines(key, page):
    ws = sorted(_df.load(key)[page - 1], key=lambda w: (w[1], w[0])); rows = []
    for w in ws:
        if rows and abs(rows[-1][-1][1] - w[1]) < 0.005: rows[-1].append(w)
        else: rows.append([w])
    return rows
def DP(key, page, hl, label, above=0.03, below=0.03, note=None, src=None):
    """A crop of the real filing page, highlighting the given one-line phrases."""
    rects = []
    for ph in hl:
        h = [x for x in _df.find(key, ph) if x[0] == page]
        assert h, (key, page, ph)
        rects.append(h[0][1:])
    y0 = max(0.0, min(r[1] for r in rects) - above); y1 = min(1.0, max(r[3] for r in rects) + below)
    # snap to whole text lines so no line is cut in half
    ln = [(min(w[1] for w in L), max(w[3] for w in L)) for L in _lines(key, page)]
    inside = [l for l in ln if (l[0] + l[1]) / 2 >= y0 and (l[0] + l[1]) / 2 <= y1]
    if inside: y0 = max(0.0, min(l[0] for l in inside) - .008); y1 = min(1.0, max(l[1] for l in inside) + .008)
    x0, x1 = _X[key]
    return dict(t="page", asset=key, page=page, fbox=(x0, y0, x1, y1), fhl=[(r[0] - .004, r[1] - .003, r[2] + .004, r[3] + .003) for r in rects],
                label=label, note=note, src=src or (FEDSRC if key == 'FED_PDF' else PCSRC if key == 'PC_PDF' else "Burlington County Prosecutor's Office · press release"))
def CP(key, tag, credit, fx=.5, fy=.5, mv="in", over=None, sub=None):
    v = P(key, fx, fy, mv, tag, over, sub); v['credit'] = credit; return v
A = json_assets = __import__('json').load(open(__import__('os').path.join(__import__('os').path.dirname(__file__), 'assets.json')))
def cred(k):
    a = A[k]
    if a['kind'] == 'commons': return f"Photo: {a['author'][:40]} / Wikimedia Commons · {a['license']}"
    if a['kind'] == 'unsplash': return f"Photo: {a['author']} / Unsplash"
    return a['credit']
PHL = "Philadelphia"
KATE = "Kate's account · Illustrative photo"

# 0 — COLD OPEN (00:00–00:45) -----------------------------------------------
seg(0, "A New Jersey couple raised over four hundred thousand dollars for Johnny Bobbitt.",
    P("phl_cars_kk", .55, .45, "in", PHL, over="$400,000+", sub="raised for Johnny Bobbitt Jr.", small="Raised for him — not what he received"), p=0.15, m="pulse")
seg(0, "Then Johnny sued them.",
    CARD("AUG 28, 2018 · CIVIL LAWSUIT", "Johnny Bobbitt Jr.\nv. Kate McClure & Mark D'Amico", "Superior Court of New Jersey · Burlington County", "[2] Burlington County affidavit", accent="red"), p=0.9, m="cut")
seg(0, "When investigators pulled the records, they found two fundraisers.",
    TIMES(0), p=0.25, m="pulse")
seg(0, "Same guy. Same ten-thousand-dollar goal. Nine minutes apart.",
    TIMES(1), p=0.5)
seg(0, "The first one never got a single donation.",
    CAMP(0), p=0.3)
seg(0, "The second had something the first one didn't. A story about twenty bucks.",
    CAMP(1), p=0.6)
seg(0, "Kate said she'd run out of gas on I ninety-five in Philly.",
    P("hwy_night_2", .5, .55, "in", KATE, over="\"Out of gas on I-95\"", sub="Her story, as posted"), p=0.2)
seg(0, "Johnny had spent his last twenty to get her back on the road.",
    P("gas_night_1", .5, .5, "pr", KATE, over="$20", sub="His last twenty — in her telling"), p=0.3)
seg(0, "Three days after she posted that story, her own mom asked if it was true.",
    PARA("NOV 13, 2017", "Kate's mother asks whether the story really happened.", "Paraphrased · U.S. v. D'Amico ¶15(b)"), p=0.4)
seg(0, "Here's what Kate texted her boyfriend.",
    PARA("NOV 13, 2017", "Kate forwards the question to Mark.", "U.S. v. D'Amico ¶15(b)"), p=0.2, m="silence")
seg(0, "",
    MSG([("Kate", "So tell her the story is true?", "R"), ("Mark", "Yea.", "L")],
        "Re-created from court records · Excerpt · U.S. v. D'Amico ¶15(b)", head="Nov 13, 2017"), p=5.5)

# 1 — FIFTEEN MINUTES (00:45–03:00) -------------------------------------------
B = 1
seg(B, "But before either fundraiser existed, Mark had already taken the picture.",
    TL("FRIDAY, NOV 10, 2017", [("5:42 PM", "Photos taken"), ("5:48 PM", "Fundraiser #1 · Mark"), ("5:57 PM", "Fundraiser #2 · Kate")], 0, "U.S. v. D'Amico ¶7, ¶8, ¶15(a)"), p=0.4, m="pulse")
seg(B, "Quick introductions. Kate McClure was twenty-seven, from Burlington County, New Jersey, and worked for the state's Department of Transportation. Mark D'Amico was her boyfriend, from nearby Florence. Johnny Bobbitt Junior was a homeless veteran in Philadelphia.",
    VS(("KATE McCLURE · MARK D'AMICO", ["The couple", "Burlington County, N.J.", "Kate, 27: state DOT employee"]), ("JOHNNY BOBBITT JR.", ["The beneficiary", "Homeless veteran", "Philadelphia"]), "Inquirer, Nov 2017 · DOJ, Mar 2019 · AP, Jan 2023", hi=None), p=0.6)
seg(B, "November tenth, twenty seventeen. A Friday. At five forty-two in the evening, a phone took the photos that would end up on the fundraising page.",
    P("phone_night", .45, .45, "in", "Illustrative photo", over="5:42 PM", sub="Photo metadata · ¶15(a)"))
seg(B, "We know the minute because of the file data. Mark texted those pictures to Kate, and when federal agents later went through her phone, the photos still carried their timestamps.",
    DOC("U.S. v. D'Amico · FBI affidavit ¶15(a)", ["Nov. 10, 2017: D'Amico sends McClure", "the photos used for the campaign.", "Metadata: taken at 5:42 p.m."], hl=2, label="Summary of the affidavit"))
seg(B, "Six minutes later, Mark opened a fundraiser of his own. He called it Paying it Forward. He asked for ten thousand dollars.",
    TL("FRIDAY, NOV 10, 2017", [("5:42 PM", "Photos taken"), ("5:48 PM", "Fundraiser #1 · Mark"), ("5:57 PM", "Fundraiser #2 · Kate")], 1, "U.S. v. D'Amico ¶7"))
seg(B, "Nine minutes after that, Kate opened hers. Same idea. Same goal. Johnny's photo at the top.",
    TL("FRIDAY, NOV 10, 2017", [("5:42 PM", "Photos taken"), ("5:48 PM", "Fundraiser #1 · Mark"), ("5:57 PM", "Fundraiser #2 · Kate")], 2, "U.S. v. D'Amico ¶8"))
seg(B, "Kate's page went live that night. Mark's just sat there. Weeks later it was shut down, and according to the federal complaint, it never received a single donation.",
    CAMP(2), p=0.5)
seg(B, "So what was different? The complaint describes Mark's page by its title and its goal. Kate's page had the part people would actually repeat.",
    CAMP(3))
seg(B, "A stranded woman. A highway at night. A man with nothing who gave her everything he had.",
    P("hwy_night_4", .6, .5, "pl", KATE), p=0.5)
seg(B, "Here's the version that got told, and retold, that November.",
    P("phl_traffic_kk", .5, .6, "in", PHL, over="The 2017 version", sub="As told by Kate, as reported in November 2017"))
seg(B, "Kate was driving into Philadelphia to see a friend, around eleven at night, when she ran out of gas on an exit ramp off southbound I ninety-five.",
    P("hwy_night_1", .5, .5, "in", KATE, over="~11 PM", sub="Her account: an exit ramp off I-95 southbound"))
seg(B, "In her telling, a homeless man who sat by that ramp walked off, and came back with gas he'd bought with his last twenty dollars.",
    P("gas_night_6", .45, .5, "pr", KATE))
seg(B, "She didn't have cash to pay him back. She promised she'd return. And then, the story went, she did. Again and again. With clothes, and food, and gift cards.",
    P("phl_cityhall_night", .5, .4, "in", PHL), p=0.5)
seg(B, "On the page, Kate wrote that Johnny never asked her for a dollar. And she wrote that she'd been stopping by his spot for the past few weeks. That line was meant to show loyalty. Read it again later, and it shows something else: they already knew where to find him.",
    P("phl_traffic_kk", .35, .55, "pl", PHL, over="\"His spot\"", sub="Kate's campaign text, as quoted in 2018 coverage"), p=0.6)
seg(B, "It's a good story. It's specific. It has a road you can find on a map. And it fits in one sentence, which matters, because one-sentence stories are the ones that travel.",
    P("phl_skyline_traffic", .5, .6, "pl", PHL), p=0.5)
seg(B, "What the photo couldn't show was everything around it. A picture can prove that someone stood in a certain spot at a certain minute. It can't prove what happened before the shutter.",
    P("phone_silhouette", .55, .5, "in", "Illustrative photo"), p=0.6)
seg(B, "And state investigators found one more text from before that Friday.",
    TL("BEFORE THE FUNDRAISERS", [("OCT 16", "Kate texts Mark"), ("NOV 10", "Photos · two pages"), ("NOV 13", "Mom's question")], 0, "[2] Burlington County affidavit, p. 3"))
seg(B, "October sixteenth, about three and a half weeks earlier. Kate texted Mark about a homeless guy near SugarHouse, a casino on the Philadelphia waterfront that the couple went to a lot. Mark wrote back that he'd just been thinking about him too.",
    MSG([("Kate", "IDK why but that homeless guy by sugarhouse keeps popping in my damn head today", "R"), ("Mark", "Dude I just thought about him!!", "L")],
        "Re-created from court records · Excerpt · as quoted by The Philadelphia Inquirer", head="Oct 16, 2017"), p=1.5)
seg(B, "According to investigators, that guy was Johnny. The couple had known him for at least a month, from their trips to the casino. So the man in the photo wasn't a stranger Kate met for the first time on a dark ramp.",
    P("phl_night_dm", .5, .55, "in", PHL, over="Known for at least a month", sub="Investigators, as reported by The Inquirer · Nov 2018"), p=0.6)
seg(B, "By five fifty-seven, the page existed. The goal was ten thousand dollars. Now it needed strangers.",
    CAMP(4), p=1.0)

# 2 — HOW IT WENT VIRAL (03:00–05:45) --------------------------------------
B = 2
seg(B, "For the first few days, it barely moved.",
    NUM("$769", "raised by midday, Nov 14, 2017", "U.S. v. D'Amico ¶9"), m="pulse")
seg(B, "By midday on November fourteenth, it had about seven hundred and sixty-nine dollars, according to the federal complaint. That's a decent bake sale. It's not a national story.",
    NUM("$769", "raised by midday, Nov 14, 2017", "U.S. v. D'Amico ¶9", note="Goal: $10,000"), p=0.5)
seg(B, "Then, on November fifteenth, the Burlington County Times wrote about it. That's a local paper in South Jersey, where Kate and Mark lived.",
    CARD("NOV 15, 2017", "A local paper\npicks up the story", "Burlington County Times · South Jersey", "[2] p. 7 · [4]"))
seg(B, "That same day, a friend texted Kate a warning. The gas story might backfire, the friend said. And they needed to tell Johnny first.",
    PARA("NOV 15, 2017", "A friend warns Kate that the story could backfire — and that they need to tell Johnny first.", "Paraphrased · U.S. v. D'Amico ¶15(c)"), p=0.6)
seg(B, "That night, Kate and Mark sat with Johnny, showed him the article, and filmed his reaction. The video went everywhere.",
    P("phone_hold", .5, .5, "in", "Illustrative photo", over="NOV 15 · NIGHT", sub="The couple films Johnny reading the article"))
seg(B, "It's not hard to see why people shared it. Twenty dollars is a number everybody understands. You've lent someone twenty bucks. You've needed twenty bucks.",
    P("cash_ones", .5, .5, "in", "Illustrative photo"))
seg(B, "And the ending was built in. She pays him back. Then you pay him back, with her. A few thousand times over.",
    P("cash_pile_ones", .4, .5, "pr", "Illustrative photo"))
seg(B, "The donate button stopped feeling like charity. It felt like a way to be part of the ending.",
    P("phl_skyline_flag", .5, .45, "in", PHL), p=0.6)
seg(B, "Then the bigger outlets showed up.",
    TL("NOVEMBER 2017", [("NOV 15", "Local paper · video"), ("NOV 21", "Philadelphia Inquirer"), ("NOV 24", "$300K+"), ("NOV 26", "Good Morning America")], 1, "[1] ¶9–10 · [3] · [4]"))
seg(B, "On November twenty-first, The Philadelphia Inquirer ran its version. By that night, the headline said two hundred and eighty thousand dollars.",
    HEAD("The Philadelphia Inquirer", "Nov 21, 2017 · updated 9:47 PM", "$280,000 payback for Philadelphia homeless man who spent his last $20 helping N.J. woman", note="An editor's note was added to this page in 2018."), p=0.8)
seg(B, "That's the version people were reading in twenty seventeen. Keep it in mind. The same page is still online, and it says something different now.",
    HEAD("The Philadelphia Inquirer", "Nov 21, 2017 · updated 9:47 PM", "$280,000 payback for Philadelphia homeless man who spent his last $20 helping N.J. woman", note="An editor's note was added to this page in 2018.", hi_note=True), p=0.5)
seg(B, "The paper sent a photographer, Elizabeth Robertson. The three of them posed together at a Citgo station, the station where, according to the story, Johnny had bought the gas.",
    P("gas_night_6", .55, .45, "in", "Illustrative photo · not the station in the case", over="A posed press photo", sub="The Inquirer · Elizabeth Robertson · not shown (rights)"))
seg(B, "So there are two different pictures here, from two different moments. One came from Mark's phone at five forty-two, before there was any money. The other was taken for a newspaper, after the money was already pouring in.",
    VS(("CAMPAIGN PHOTO", ["Nov 10, 2017 · 5:42 PM", "Taken on Mark's phone", "Before any donations"]),
       ("PRESS PHOTO", ["November 2017", "Posed for The Inquirer", "At a Citgo station", "After the story went viral"]), "[1] ¶15(a) · [3]"), p=0.6)
seg(B, "By November twenty-fourth, the total had passed three hundred thousand dollars, from more than eleven thousand people.",
    NUM("$300,000+", "from 11,000+ donors · Nov 24, 2017", "[4] Inquirer timeline"))
seg(B, "Two days later, Kate and Johnny were on Good Morning America.",
    CARD("NOV 26, 2017", "Good Morning America", "Kate McClure and Johnny Bobbitt Jr. tell the story on national TV", "[4]"), p=0.4)
seg(B, "On the page itself, the updates kept coming. More than twenty of them. On November twenty-seventh, Mark texted Kate the wording for a new update, and it went up. Two days later, a long update went up from Johnny. Mark had offered to write that one too.",
    DOC("U.S. v. D'Amico · FBI affidavit ¶10, ¶15(e)–(f)", ["20+ updates posted to the campaign", "Nov. 27: D'Amico sends proposed update text", "Nov. 29: Bobbitt posts a long update", "D'Amico had offered to write it"], hl=3, label="Summary of the affidavit"), p=0.8)

# 3 — PAST THE GOAL (05:45–08:30) ------------------------------------------
B = 3
seg(B, "Okay. Let's get the numbers straight, because they blur together fast.",
    LEDGER("THE MONEY, STEP BY STEP", [("Goal", "$10,000", "Campaign page"), ("Raised", "$402,706", "State affidavit"), ("Paid out by GoFundMe", "$367,108.81", "State affidavit")], hi=None), m="pulse")
seg(B, "The goal was ten thousand dollars.",
    LEDGER("THE MONEY, STEP BY STEP", [("Goal", "$10,000", "Campaign page"), ("Raised", "$402,706", "State affidavit"), ("Paid out by GoFundMe", "$367,108.81", "State affidavit")], hi=0))
seg(B, "By the time donations stopped in December, it had raised more than four hundred thousand. The state investigator's affidavit gives the exact figure: four hundred two thousand, seven hundred and six dollars, from fourteen thousand, three hundred and forty-seven donors.",
    LEDGER("THE MONEY, STEP BY STEP", [("Goal", "$10,000", "Campaign page"), ("Raised", "$402,706 · 14,347 donors", "State affidavit, p. 2"), ("Paid out by GoFundMe", "$367,108.81", "State affidavit")], hi=1), p=0.5)
seg(B, "That's what people gave. What GoFundMe actually paid out, according to the same affidavit, was about three hundred and sixty-seven thousand. The affidavit doesn't explain the difference.",
    LEDGER("THE MONEY, STEP BY STEP", [("Goal", "$10,000", "Campaign page"), ("Raised", "$402,706 · 14,347 donors", "State affidavit, p. 2"), ("Paid out by GoFundMe", "$367,108.81", "State affidavit, p. 9")], hi=2, note="The affidavit does not explain the gap."), p=0.5)
seg(B, "And here's where the payouts went. About three hundred and forty-seven thousand dollars landed in a bank account in Kate's name. About nineteen and a half thousand went onto prepaid cards, in Kate's name and Mark's.",
    LEDGER("WHERE THE PAYOUTS WENT", [("Kate's PNC account", "$347,567.40", "Nov 27 – Dec 12, 2017"), ("Prepaid cards · Kate & Mark", "$19,541.41", "Nov 16 – 22, 2017"), ("Directly to Johnny", "$0", "—")], hi=1, note="U.S. v. D'Amico ¶12–13 · State affidavit p. 9"))
seg(B, "None of the payouts went directly to Johnny.",
    LEDGER("WHERE THE PAYOUTS WENT", [("Kate's PNC account", "$347,567.40", "Nov 27 – Dec 12, 2017"), ("Prepaid cards · Kate & Mark", "$19,541.41", "Nov 16 – 22, 2017"), ("Directly to Johnny", "$0", "—")], hi=2, note="U.S. v. D'Amico ¶12–13 · State affidavit p. 9"), p=0.8)
seg(B, "The page had asked for help with the basics. Rent on an apartment. Food. A phone. A way to get around. As the total kept climbing, the plans got bigger.",
    P("phl_cityhall_night", .5, .5, "pl", PHL))
seg(B, "On the radio, on November twenty-eighth, Mark said they'd buy Johnny his dream house within a week. There was talk of trust funds, so the money would last.",
    VS(("WHAT WAS ANNOUNCED", ["A house, \"within a week\"", "Trust funds for Johnny", "Nov 28, 2017 · radio"]), ("WHAT HAPPENED", ["No house", "No trust was ever set up", "D'Amico admitted it to investigators"]), "[2] pp. 2, 8", hi="L"))
seg(B, "There was no house. And Mark would later admit to investigators that no trust was ever set up for Johnny.",
    VS(("WHAT WAS ANNOUNCED", ["A house, \"within a week\"", "Trust funds for Johnny", "Nov 28, 2017 · radio"]), ("WHAT HAPPENED", ["No house", "No trust was ever set up", "D'Amico admitted it to investigators"]), "[2] pp. 2, 8", hi="R"), p=0.6)
seg(B, "Johnny did meet with a financial adviser at one point. But according to the Inquirer, he never got access to the money, and never signed any paperwork for a trust.",
    VS(("WHAT JOHNNY HAD", ["A meeting with an adviser"]), ("WHAT HE DIDN'T", ["Access to the money", "Trust paperwork"]), "The Philadelphia Inquirer, 2018", hi="R"), p=0.5)
seg(B, "Here's what did happen. On December fourth, Kate bought a used camper trailer for eighteen thousand, three hundred and fifty dollars. Johnny moved into it, on a property in New Jersey. The title was in Kate's name.",
    P("camper_dusk", .5, .55, "in", "Illustrative photo · not the trailer in the case", over="$18,350", sub="Camper trailer · Dec 4, 2017 · titled to Kate"))
seg(B, "That same month, the fund also covered about twenty-four hundred dollars at a Hilton Garden Inn in Hamilton, New Jersey, for Johnny.",
    NUM("$2,368.39", "Hotel stay for Johnny · Hamilton, N.J. · Dec 2017", "[2] p. 9", accent="white"))
seg(B, "So Johnny had a roof. What he didn't have was access to the account.",
    LEDGER("WHO HELD WHAT", [("The campaign page", "Kate", ""), ("The bank account", "Kate", ""), ("The trailer title", "Kate", ""), ("Johnny", "A place to sleep", "")], hi=3, note="U.S. v. D'Amico ¶8, ¶13 · State affidavit p. 9"), p=0.5)
seg(B, "Which leaves the real question of this whole thing. Who got to decide how the money was used?",
    LEDGER("WHO HELD WHAT", [("The campaign page", "Kate", ""), ("The bank account", "Kate", ""), ("The trailer title", "Kate", ""), ("Johnny", "A place to sleep", "")], hi=None, note="U.S. v. D'Amico ¶8, ¶13 · State affidavit p. 9"), p=0.6)
seg(B, "On paper, the answer was simple. Kate. But a week into the fundraiser, on November seventeenth, Kate had texted Mark that she didn't trust him with money. She wanted every dollar accounted for. Mark told her it was fine. Trust him.",
    PARA("NOV 17, 2017", "Kate tells Mark she doesn't trust him with the money and wants it all accounted for. Mark says it's fine — trust him.", "Paraphrased · U.S. v. D'Amico ¶15(d)"), p=0.6)
seg(B, "Thirteen days later, Mark suggested they take out cash, and each get a card. Kate wrote back that she was worried they'd spend it all.",
    PARA("NOV 30, 2017", "Mark suggests taking cash and getting a card each. Kate worries they'll spend it all.", "Paraphrased · U.S. v. D'Amico ¶15(g)"), p=0.6)
seg(B, "And on December sixth, Kate sent Mark a thousand dollars. He asked for five hundred more. The federal agent reading those texts says the money was for poker.",
    PARA("DEC 6, 2017", "Kate sends Mark $1,000. He asks for $500 more — money the FBI affiant says was for poker.", "Paraphrased · U.S. v. D'Amico ¶15(i)"), p=1.0)

# 4 — JOHNNY HAS TO ASK (08:30–11:15) --------------------------------------
B = 4
seg(B, "Now look at the same weeks from Johnny's side.",
    P("phl_night_dm", .5, .4, "in", PHL), m="pulse")
seg(B, "December second. Johnny texts Kate. He wants to know the money situation.",
    PARA("DEC 2, 2017", "Johnny asks Kate what the money situation is.", "Paraphrased · U.S. v. D'Amico ¶15(h)"))
seg(B, "He's not asking for a car. He's asking how much there is, so he can figure out how much to give away, and to who.",
    PARA("DEC 2, 2017", "He wants to know the total so he can decide how much to give — and to whom.", "Paraphrased · U.S. v. D'Amico ¶15(h)"), p=0.5)
seg(B, "Then he asks if the number is somewhere around fifty thousand dollars. Kate tells him that's roughly what Mark said.",
    VS(("JOHNNY'S QUESTION · DEC 2", ["Is it about $50,000?", "Kate: roughly what Mark said"]), ("ALREADY RAISED BY NOV 24", ["$300,000+", "11,000+ donors"]), "U.S. v. D'Amico ¶15(h) · [4]", hi="R"), p=0.8)
seg(B, "By then, more than three hundred thousand dollars had been donated.",
    NUM("$300,000+", "donated by Nov 24, 2017", "[4] Inquirer timeline", accent="lime"), p=0.6)
seg(B, "Picture the two screens. On the fundraiser page, a man whose life just got fixed by thousands of strangers. On his phone, the same man asking how much of it he can give away.",
    P("phone_night", .5, .5, "pl", "Illustrative photo"), p=0.6)
seg(B, "On December ninth, the couple talked with a literary agent. About a book. And a movie.",
    CARD("DEC 9, 2017", "A literary agent", "The couple discusses a book and movie deal", "[4] Inquirer timeline"))
seg(B, "The next day, Johnny gave an interview to the Inquirer. Three weeks earlier, he said, he'd been homeless on the streets of Philadelphia with no hope. Now he believed he had a future.",
    P("phl_cars_kk", .6, .45, "in", PHL, over="DEC 10, 2017", sub="Johnny tells The Inquirer he believes he has a future"), p=0.8)
seg(B, "On December eleventh, Mark told Kate she could shut the campaign down. Within the hour, it stopped taking donations.",
    CARD("DEC 11, 2017", "Donations stop", "Within an hour of Mark's text", "U.S. v. D'Amico ¶11, ¶15(j)"), p=0.5)
seg(B, "Sixteen days later, on December twenty-seventh, Johnny got a bank account of his own. Kate put twenty-five thousand dollars into it.",
    NUM("$25,000", "Deposited into Johnny's new account · Dec 27, 2017", "U.S. v. D'Amico ¶13 · DOJ, Mar 2019"))
seg(B, "That number is going to come up again, so it's worth being precise about it. Twenty-five thousand is what federal prosecutors say the couple deposited for Johnny in December. It is not a full accounting of what he got.",
    NUM("$25,000", "Deposited into Johnny's new account · Dec 27, 2017", "U.S. v. D'Amico ¶13 · DOJ, Mar 2019", note="Not a total of what Johnny received"), p=0.4)
seg(B, "The trailer, the hotel, the clothes and the phone were separate. And the state affidavit says more money went into that account through March: about thirty-one thousand, six hundred dollars in all. Most of it was taken back out in cash.",
    LEDGER("JOHNNY'S ACCOUNT · DEC 27, 2017 – MAR 2018", [("Deposited in total", "$31,622.87", "State affidavit, p. 9"), ("Withdrawn in cash", "$23,644.85", "State affidavit, p. 9"), ("Initial deposit", "$25,000", "Federal complaint ¶13")], hi=0), p=0.6)
seg(B, "Meanwhile, the couple's own account was already in trouble. On February twenty-first, twenty eighteen, Kate texted Mark that it had gone negative, and that she'd had to move money into it four times.",
    PARA("FEB 21, 2018", "Kate complains the account has gone negative — she has had to move money into it four times.", "Paraphrased · U.S. v. D'Amico ¶15(n)"))
seg(B, "The next day, Mark asked her to withdraw six thousand dollars. His allowance.",
    PARA("FEB 22, 2018", "Mark asks Kate to withdraw $6,000 as his \"allowance.\"", "Paraphrased · U.S. v. D'Amico ¶15(o)"), p=0.6)
seg(B, "March third, twenty eighteen. Johnny texts Kate again.",
    P("phone_silhouette", .5, .5, "in", "Illustrative photo", over="MAR 3, 2018"))
seg(B, "He says he hates asking again. Could she send him some money? Five hundred dollars would do it.",
    PARA("MAR 3, 2018", "Johnny asks Kate to send him money again. He says he hates to ask. $500 would do.", "Paraphrased · U.S. v. D'Amico ¶15(q)"), p=0.8)
seg(B, "Later that same day, Kate tells him she and Mark are on their way home from card games. They didn't go well.",
    PARA("MAR 3, 2018", "Later, Kate says she and Mark are on their way home from card games that went badly.", "Paraphrased · U.S. v. D'Amico ¶15(q)"), p=1.0)
seg(B, "More than four hundred thousand dollars had been raised in his name. Four months later, he was asking for five hundred.",
    VS(("RAISED IN HIS NAME", ["$402,706", "Nov – Dec 2017"]), ("WHAT HE ASKED FOR", ["$500", "Mar 3, 2018"]), "[2] p. 2 · U.S. v. D'Amico ¶15(q)", hi="R"), p=2.0, m="silence")

# 5 — THE LAWSUIT AND THE BALANCE (11:15–14:00) ---------------------------
B = 5
seg(B, "By spring, things were coming apart.",
    P("phl_traffic_kk", .5, .5, "pr", PHL), m="tension")
seg(B, "On March ninth, Kate texted that Mark had blown through hundreds of thousands of dollars, and that this was much worse than before. Around the same time, she wrote, quote, I can't believe we have less than ten K left.",
    MSG([("Kate", "I can't believe we have less than 10K left.", "R")], "Re-created from court records · Excerpt · as quoted by The Philadelphia Inquirer", head="March 2018"), p=1.5)
seg(B, "On March twentieth, Mark admitted he'd messed up over the past few months, and asked her to stop.",
    PARA("MAR 20, 2018", "Mark admits he messed up in recent months and asks Kate to stop.", "Paraphrased · U.S. v. D'Amico ¶15(s)"), p=0.6)
seg(B, "By April, news reports said Johnny was struggling with an opioid addiction and was back in treatment. He told the Inquirer he'd been clean for three weeks. He didn't have a job.",
    CARD("APRIL 2018", "Johnny is back in treatment", "Reported struggle with opioid addiction", "[4] Inquirer timeline", accent="white"))
seg(B, "In June, Kate sold the camper for ten thousand dollars. Johnny moved out. The check went to Kate.",
    P("camper_old", .5, .55, "in", "Illustrative photo · not the trailer in the case", over="$10,000", sub="Trailer sold · June 11, 2018 · check cashed by Kate"))
seg(B, "By late August, Johnny was homeless again, cut off from the fund raised in his name.",
    P("phl_skyline_traffic", .5, .65, "in", PHL, over="AUG 2018", sub="Johnny is homeless again"), p=0.6)
seg(B, "On August twenty-seventh, twenty eighteen, Kate and Mark went on Megyn Kelly Today, on NBC. They told the gas story again, on national TV. Mark said the rest of the money was in an account only the two of them could access. And he said well over a hundred and fifty thousand dollars was still there.",
    LEDGER("WHAT WAS SAID ABOUT THE MONEY", [("Aug 27 · Mark, on TV", "\"Well over\" $150,000 left", "[2] p. 8 · [4]")], hi=0), p=0.6)
seg(B, "The next day, August twenty-eighth, Johnny's lawyers filed suit against them in Burlington County Superior Court. The claims included fraud, conspiracy, and conversion, which basically means taking property that isn't yours.",
    CARD("AUG 28, 2018 · CIVIL LAWSUIT", "Johnny Bobbitt Jr.\nv. Kate McClure & Mark D'Amico", "Conversion · Fraud · Tortious interference · Conspiracy", "[2] p. 3", accent="red"), p=0.8)
seg(B, "So that's the answer to the first question. Johnny sued the people who raised the money because, by his account, most of it never reached him.",
    CARD("WHY HE SUED", "He said most of the money\nnever reached him", None, "[2] p. 3", accent="lime"), p=0.6)
seg(B, "How much did reach him? That depends on who you ask.",
    LEDGER("HOW MUCH DID JOHNNY GET?", [("Johnny's side", "about $75,000", "Claim · Aug 2018"), ("Kate & Mark's side", "about $200,000", "Claim · Aug 2018")], hi=None, note="Claims by opposing sides in a lawsuit — not verified balances · [2] p. 3"))
seg(B, "Johnny's side said he'd gotten about seventy-five thousand dollars. Kate and Mark's side said about two hundred thousand had been turned over to him. Those are two claims from opposing sides of a lawsuit. Neither one is an audited number.",
    LEDGER("HOW MUCH DID JOHNNY GET?", [("Johnny's side", "about $75,000", "Claim · Aug 2018"), ("Kate & Mark's side", "about $200,000", "Claim · Aug 2018")], hi=1, note="Claims by opposing sides in a lawsuit — not verified balances · [2] p. 3"), p=0.6)
seg(B, "On August thirtieth, Judge Paula Dow ordered the remaining money moved within twenty-four hours, into an account where nobody could touch it while the case played out.",
    LEDGER("WHAT WAS SAID ABOUT THE MONEY", [("Aug 27 · Mark, on TV", "\"Well over\" $150,000 left", "[2] p. 8 · [4]"), ("Aug 30 · Judge Paula Dow", "Move remaining funds within 24 hrs", "[2] p. 3 · [4]")], hi=1))
seg(B, "The deadline passed. Nothing moved.",
    LEDGER("WHAT WAS SAID ABOUT THE MONEY", [("Aug 27 · Mark, on TV", "\"Well over\" $150,000 left", "[2] p. 8 · [4]"), ("Aug 30 · Judge Paula Dow", "Move remaining funds within 24 hrs", "[2] p. 3 · [4]"), ("Deadline", "Transfer not made", "[2] p. 3")], hi=2), p=1.0)
seg(B, "On September fourth, Johnny's lawyer learned the money wasn't there. In court, the lawyers' word for it was simple. Gone.",
    LEDGER("WHAT WAS SAID ABOUT THE MONEY", [("Aug 27 · Mark, on TV", "\"Well over\" $150,000 left", "[2] p. 8 · [4]"), ("Aug 30 · Judge Paula Dow", "Move remaining funds within 24 hrs", "[2] p. 3 · [4]"), ("Deadline", "Transfer not made", "[2] p. 3"), ("Early Sept · counsel", "The money is \"gone\"", "[2] p. 3 · [4]")], hi=3, note="Statements on different dates — not a running balance"), p=1.0)
seg(B, "Three days. A TV interview, a court order, and a missed deadline. Those aren't two balances on a bank statement. They're two different things people said about the same account.",
    P("court_cols", .5, .5, "in", "Illustrative photo"), p=0.5)
seg(B, "Which one was true? The bank records could answer that. And they had been answering it since March.",
    P("court_brick", .5, .45, "pl", "Illustrative photo · not the Burlington County courthouse"), p=1.0)

# 6 — FOLLOW THE MONEY (14:00–16:45) -------------------------------------
B = 6
seg(B, "Investigators followed the money. The federal complaint's finding is blunt. Every dollar that came out of GoFundMe had been spent by March twenty eighteen.",
    CARD("BY MARCH 2018", "All of the GoFundMe\nmoney was spent", "Five months before \"well over $150,000\" on TV", "U.S. v. D'Amico ¶14", accent="red"), m="tension", p=0.6)
seg(B, "That's five months before Mark told a national TV audience there was more than a hundred and fifty thousand left.",
    VS(("AUG 27, 2018 · ON TV", ["\"Well over\" $150,000 left"]), ("BANK RECORDS", ["Spent by March 2018"]), "[2] p. 8 · U.S. v. D'Amico ¶14", hi="R"), p=0.8)
seg(B, "So where did it go? Some of it went where you'd expect. The camper. The hotel. Clothes and a phone for Johnny. The twenty-five thousand in his account.",
    P("cash_ones", .3, .5, "pl", "Illustrative photo"))
seg(B, "Some of it went to family. About ninety-eight hundred dollars in repayments to relatives on both sides, according to the state affidavit.",
    NUM("~$9,800", "Repaid to family members · Nov–Dec 2017", "[2] p. 9", accent="white"))
seg(B, "And some of it went on trips. In December twenty seventeen, while the fundraiser was still open, there were vacations to Las Vegas, Disneyland, Disney World, and New York City.",
    TL("DECEMBER 2017 · TRIPS", [("", "Las Vegas"), ("", "Disneyland"), ("", "Disney World"), ("", "New York City")], None, "[2] pp. 2, 9–10"))
seg(B, "On February twenty-first, twenty eighteen, Kate bought a twenty fifteen BMW for about twenty-four thousand, four hundred dollars. Title in her name.",
    CARD("FEB 21, 2018", "2015 BMW · $24,432", "Titled to Kate McClure", "U.S. v. D'Amico ¶13 · [2] p. 9"))
seg(B, "Five days before that, she'd texted Mark that she wanted the car because he was spending everything on gambling. In May, the same car was used as collateral for a ten-thousand-dollar loan.",
    PARA("FEB 16, 2018", "Kate says she wants the car because Mark is spending everything on gambling.", "Paraphrased · U.S. v. D'Amico ¶15(m)"), p=0.6)
seg(B, "There were designer bags worth about eleven thousand dollars. More than eleven thousand dollars went to a cryptocurrency exchange.",
    LEDGER("SELECTED PURCHASES", [("Camper trailer", "$18,350", "Dec 4, 2017"), ("2015 BMW", "$24,432", "Feb 21, 2018"), ("Designer bags", "~$11,451", "State affidavit"), ("Crypto exchange", "~$11,828", "Federal ¶13")], hi=None, note="Selected items — not a full accounting · no item counted twice"))
seg(B, "Later in twenty eighteen, Johnny told the Inquirer that Mark had gambled some of the money away. Mark's response was that yes, he'd once used five hundred dollars from the account at SugarHouse, on a night he forgot his casino card, and that he'd paid it right back out of his winnings.",
    VS(("JOHNNY'S CLAIM · 2018", ["Mark gambled the money"]), ("MARK'S RESPONSE · 2018", ["$500, once", "\"Quickly repaid\""]), "The Philadelphia Inquirer, 2018", hi=None), p=0.8)
seg(B, "And then there's the cash.",
    NUM("~$150,000", "withdrawn in cash", "U.S. v. D'Amico ¶14", accent="red"), p=0.6)
seg(B, "According to the federal complaint, about a hundred and fifty thousand dollars came out in cash, much of it at casinos in Philadelphia, Atlantic City, and Las Vegas.",
    P("ac_pier", .5, .5, "in", "Illustrative photo · Atlantic City", over="~$150,000 in cash", sub="Much of it withdrawn at casinos · ¶14"))
seg(B, "Now, pulling cash at a casino doesn't prove every dollar got bet. People use the ATM wherever they are. The state's numbers are more cautious too. They count about eighty-five thousand dollars in withdrawals at or near casinos.",
    LEDGER("CASH WITHDRAWALS · TWO WAYS TO COUNT", [("Federal complaint", "~$150,000 cash, mostly at casinos", "¶14"), ("State affidavit", "$85,363 at or near casinos", "p. 10")], hi=1, note="Different methods — do not add these together"), p=0.6)
seg(B, "But the texts don't leave much room. On February twenty-seventh, Kate told Mark his withdrawals added up to enough for several cars. On March ninth, she said he'd blown hundreds of thousands.",
    PARA("FEB 27 · MAR 9, 2018", "Kate: Mark's withdrawals add up to several cars. Then: he has blown hundreds of thousands.", "Paraphrased · U.S. v. D'Amico ¶15(p), ¶15(r)"), p=0.6)
seg(B, "The account was charged off in May twenty eighteen. That's the bank closing it out as a loss.",
    CARD("MAY 18, 2018", "Account charged off", "The bank writes off the negative balance", "[2] p. 9"))
seg(B, "So by the time of the TV interview, there was nothing left to move. The lawsuit had turned into a question with a simple answer: the money was spent.",
    P("cash_pile_ones", .6, .4, "out", "Illustrative photo"), p=0.8)
seg(B, "But investigators were about to find a bigger problem than spending.",
    P("phone_hold", .5, .5, "in", "Illustrative photo"), p=0.3)
seg(B, "On September sixth, twenty eighteen, Burlington County investigators and Florence Township police served a search warrant. They took Kate's phone.",
    CARD("SEPT 6, 2018", "Search warrant", "Kate's phone is seized", "[2] p. 3 · U.S. v. D'Amico ¶15", accent="red"), p=0.5)
seg(B, "The same day, GoFundMe said it would make sure Johnny got the rest of what he was owed.",
    CARD("SEPT 6, 2018 · GOFUNDME", "A promise to Johnny", "GoFundMe says it will pay Bobbitt the remainder", "[4] Inquirer timeline"), p=0.5)
seg(B, "Investigators would end up going through more than sixty thousand messages. They were looking for where the money went. They also found how the story started.",
    P("phone_night", .45, .5, "in", "Illustrative photo"), p=1.2, m="silence")

# 7 — THE FULL CONVERSATION (16:45–19:15) ---------------------------------
B = 7
seg(B, "Let's go back to the text from the beginning.",
    MSG([("Kate", "So tell her the story is true?", "R"), ("Mark", "Yea.", "L")],
        "Re-created from court records · Excerpt · U.S. v. D'Amico ¶15(b)", head="Nov 13, 2017"), p=1.5, m="tension")
seg(B, "Here's what was around it. November thirteenth. Kate's mom asks whether the story on the page really happened. Kate forwards the question to Mark, and asks him what she should say.",
    PARA("NOV 13, 2017", "Kate's mother asks if the story happened. Kate forwards it to Mark and asks what to tell her.", "Paraphrased · U.S. v. D'Amico ¶15(b)"), p=0.5)
seg(B, "According to the complaint, Mark's answer is that everything is true, except one little lie. And he tells her to say they're not handing Johnny cash.",
    PARA("NOV 13, 2017", "Mark replies that everything is true except one little lie — and to say they aren't giving Johnny cash.", "Paraphrased · U.S. v. D'Amico ¶15(b)"), p=0.5)
seg(B, "The same paragraph quotes another line from Mark.",
    PARA("NOV 13, 2017", "Also quoted in ¶15(b):", "U.S. v. D'Amico ¶15(b)"), p=0.2)
seg(B, "",
    MSG([("Mark", "Tell her everything just lie about that little thing", "L")],
        "Re-created from court records · Excerpt · U.S. v. D'Amico ¶15(b)", head="Nov 13, 2017"), p=4.5)
seg(B, "The state's affidavit has its own version of that night. Mark, it says, called the gas story just a little lie.",
    DOC("Burlington County affidavit, p. 3", ["Nov. 13, 2017: D'Amico describes the", "gas story to McClure as", "\"just a little lie\""], hl=2, label="Summary of the affidavit"), p=0.6)
seg(B, "Three days earlier, on the night the page went up, Kate had texted her best friend. According to the county prosecutor, it was less than an hour after the campaign went live.",
    PARA("NOV 10, 2017", "Kate texts her best friend about the fundraiser.", "Burlington County affidavit, p. 3"), p=0.2)
seg(B, "",
    MSG([("Kate", "I had to make something up to make people feel bad", "R")],
        "Re-created from court records · Excerpt · Burlington County affidavit, p. 3", head="Nov 10, 2017"), p=4.0)
seg(B, "And she asked the friend to keep quiet about the made-up part.",
    PARA("NOV 10, 2017", "She asks the friend to keep quiet about \"the made up part.\"", "Burlington County affidavit, p. 3"), p=0.8)
seg(B, "So, the gas. Kate never ran out of gas on I ninety-five. Johnny never spent his last twenty dollars on her. That's not a theory. It's what federal prosecutors laid out, and it's what Kate admitted when she pleaded guilty.",
    P("hwy_night_3", .5, .5, "in", "Illustrative photo", over="It didn't happen", sub="Admitted in Kate's federal guilty plea · DOJ, Mar 2019"), p=0.8)
seg(B, "Remember Mark's first page? The one from five forty-eight, that never got a donation? The complaint describes it by its title and its goal. The rescue story shows up nine minutes later, on the second page. The one that worked.",
    CAMP(3), p=0.6)
seg(B, "Looking back, that's a clue. But a clue isn't proof. What proves it is the pile: the messages, the bank records, and what the people involved admitted in court.",
    LEDGER("WHAT ESTABLISHES IT", [("A clue", "No donations without the story", "¶7–8"), ("Messages", "\"make something up\" · \"one little lie\"", "¶15(b) · state affidavit"), ("Admissions", "Guilty pleas, March 2019", "DOJ")], hi=2), p=0.6)
seg(B, "One more thing from those phones. Late in August twenty eighteen, the day Johnny filed suit, Kate texted a friend. Quote. But none of them know the truth.",
    MSG([("Kate", "But none of them know the truth.", "R")], "Re-created from court records · Excerpt · Burlington County affidavit, p. 5", head="Aug 28, 2018"), p=1.5)
seg(B, "And on September second, four days before the search warrant, Mark texted Kate something that sounds like reassurance.",
    PARA("SEPT 2, 2018", "Mark texts Kate.", "Burlington County affidavit, p. 6"), p=0.2)
seg(B, "",
    MSG([("Mark", "You don't go to jail for lying on TV.", "L")], "Re-created from court records · Excerpt · Burlington County affidavit, p. 6", head="Sept 2, 2018"), p=3.5)
seg(B, "None of these messages say Johnny helped invent the story at five fifty-seven that Friday. On that point, the record points somewhere else.",
    P("phl_cars_kk", .4, .5, "pr", PHL), p=1.0)

# 8 — WHAT JOHNNY KNEW (19:15–21:45) --------------------------------------
B = 8
seg(B, "So when did Johnny know? Federal prosecutors put it in mid-November twenty seventeen, when the fundraiser was at about fifteen hundred dollars.",
    DOC("U.S. Attorney's Office, District of New Jersey · March 6, 2019", ["Mid-November 2017 · donations ≈ $1,500", "D'Amico and McClure tell Bobbitt about", "the campaign — and the false gas story"], hl=2, label="Summary of the press release"), m="pulse")
seg(B, "That's when, they say, Kate and Mark told him about the campaign, and about the story they'd made up.",
    NUM("~$1,500", "raised when Johnny was told · mid-Nov 2017", "DOJ, Mar 6, 2019", accent="lime"), p=0.5)
seg(B, "Fifteen hundred dollars. Before the reaction video went viral. Before the Inquirer. Before Good Morning America.",
    TL("WHEN JOHNNY KNEW", [("MID-NOV", "Told · ~$1,500"), ("NOV 15", "Reaction video"), ("NOV 21", "Inquirer"), ("NOV 26", "GMA")], 0, "DOJ, Mar 2019 · [1] · [4]"), p=0.8)
seg(B, "When the three were charged in New Jersey, the county prosecutor said all three of them had conspired. The federal case is more specific about Johnny's timing, and it puts his part after the page was already live.",
    VS(("COUNTY PROSECUTOR · NOV 2018", ["All three conspired"]), ("FEDERAL CASE · MAR 2019", ["Johnny told mid-November", "Page already live"]), "Burlington County Prosecutor, Nov 2018 · DOJ, Mar 2019", hi="R"), p=0.6)
seg(B, "What he did next is on the record. He went on television. On November twenty-second, he told ABC that he hadn't thought anything of giving away that twenty.",
    CARD("NOV 22, 2017 · ABC", "\"I didn't think anything about it\"", "Johnny Bobbitt Jr., on the gas he says he bought", "[2] p. 8"))
seg(B, "Four days later, he sat beside Kate on Good Morning America.",
    TL("WHEN JOHNNY KNEW", [("MID-NOV", "Told · ~$1,500"), ("NOV 15", "Reaction video"), ("NOV 21", "Inquirer"), ("NOV 26", "GMA")], 3, "DOJ, Mar 2019 · [1] · [4]"))
seg(B, "He posted that long update on the page. And in February, he texted that Mark was their publicist. Their fixer. Kate agreed.",
    PARA("FEB 10, 2018", "Johnny calls Mark their publicist and \"fixer.\" Kate agrees.", "Paraphrased · U.S. v. D'Amico ¶15(l)"), p=0.6)
seg(B, "That August, a week before the lawsuit, he texted the couple that he'd been avoiding the press. He didn't want people asking questions.",
    PARA("AUG 15, 2018", "Johnny tells the couple he has avoided the press — he doesn't want people asking questions.", "Paraphrased · Burlington County affidavit, p. 5"), p=0.6)
seg(B, "And three days after he sued, he told a Philadelphia TV station, I wish it didn't come to this. He called Mark a self-described gambling addict.",
    CARD("AUG 31, 2018 · 6ABC", "\"I wish it didn't come to this\"", "Johnny Bobbitt Jr., after filing suit", "[2] p. 8"), p=0.6)
seg(B, "In March twenty nineteen, in federal court in Camden, Johnny pleaded guilty to conspiracy to commit money laundering. The same day, Kate pleaded guilty to conspiracy to commit wire fraud.",
    CARD("MAR 6, 2019 · CAMDEN, N.J.", "Two guilty pleas", "Johnny: conspiracy to commit money laundering\nKate: conspiracy to commit wire fraud", "DOJ, Mar 6, 2019", accent="red"), p=0.6)
seg(B, "Johnny's part, as prosecutors describe it: he knew the story was false, and he took money from the scheme, including that twenty-five thousand dollars in December.",
    NUM("$25,000", "The deposit prosecutors tied to Johnny's plea", "DOJ, Mar 6, 2019", accent="red"), p=0.6)
seg(B, "So, one person. Three roles.",
    ROLES(-1), p=0.3)
seg(B, "In November twenty seventeen, he's the man the money is for.",
    ROLES(0))
seg(B, "In August twenty eighteen, he's the plaintiff, saying he got cheated.",
    ROLES(1))
seg(B, "In March twenty nineteen, he's a defendant, admitting his part.",
    ROLES(2))
seg(B, "All three are true. They're true at different times.",
    ROLES(3), p=1.0)
seg(B, "And here's the strangest part. When the charges were announced, the county prosecutor said the couple might have gotten away with it, if Johnny hadn't sued them. The lawsuit that was supposed to get him his money is what opened the phones.",
    CARD("NOV 15, 2018 · BURLINGTON COUNTY PROSECUTOR", "The lawsuit is\nwhat exposed it", "Prosecutor Scott Coffina: without Johnny's suit, the scheme might not have come out", "ABC News / Good Morning America, Nov 2018", accent="lime"), p=1.0)
seg(B, "Remember the Inquirer page from twenty seventeen? It's still up. Same headline. Same gas-station photo. But now there's an editor's note at the top.",
    HEAD("The Philadelphia Inquirer", "Nov 21, 2017", "$280,000 payback for Philadelphia homeless man who spent his last $20 helping N.J. woman", note="EDITOR'S NOTE · Nov 15, 2018: the three were arrested and charged. Prosecutors said the story was \"completely made up.\"", hi_note=True), m="tension")
seg(B, "It was added on November fifteenth, twenty eighteen, the day all three were arrested and charged. Prosecutors, it says, called the story completely made up.",
    HEAD("The Philadelphia Inquirer", "Nov 21, 2017", "$280,000 payback for Philadelphia homeless man who spent his last $20 helping N.J. woman", note="EDITOR'S NOTE · Nov 15, 2018: the three were arrested and charged. Prosecutors said the story was \"completely made up.\"", hi_note=True), p=0.8)
seg(B, "Nothing on that page was deleted. You just can't read it the same way anymore.",
    P("phl_cityhall_night", .5, .35, "out", PHL), p=1.2)

# 9 — WHO ANSWERED, WHO GOT REFUNDED (21:45–24:10) -------------------------
B = 9
seg(B, "After the arrests, Kate's lawyer argued that she'd been used, by Mark and by Johnny. Four months later, she pleaded guilty in federal court anyway, and admitted the story was made up.",
    VS(("NOV 2018 · HER LAWYER", ["\"She was used\""]), ("MAR 2019 · IN COURT", ["Guilty plea", "Admits the story was false"]), "ABC7, Nov 2018 · DOJ, Mar 6, 2019", hi="R"), p=0.8)
seg(B, "Here's how it ended in court. There were two courts, so stay with me.",
    P("court_gavel", .45, .5, "in", "Illustrative photo"), m="pulse")
seg(B, "Federal court first. In April twenty twenty-two, Mark was sentenced to twenty-seven months in federal prison.",
    LEDGER("FEDERAL COURT · DISTRICT OF NEW JERSEY", [("Mark D'Amico", "27 months in prison", "Apr 2022"), ("Kate McClure", "1 year and 1 day in prison", "Jul 2022"), ("Johnny Bobbitt Jr.", "3 years probation · $25,000 restitution", "Oct 3, 2022")], hi=0, note="DOJ, Oct 3, 2022"))
seg(B, "In July, Kate got a year and a day in federal prison.",
    LEDGER("FEDERAL COURT · DISTRICT OF NEW JERSEY", [("Mark D'Amico", "27 months in prison", "Apr 2022"), ("Kate McClure", "1 year and 1 day in prison", "Jul 2022"), ("Johnny Bobbitt Jr.", "3 years probation · $25,000 restitution", "Oct 3, 2022")], hi=1, note="DOJ, Oct 3, 2022"))
seg(B, "In October, Johnny got three years of probation, and was ordered to pay twenty-five thousand dollars in restitution. The same twenty-five thousand.",
    LEDGER("FEDERAL COURT · DISTRICT OF NEW JERSEY", [("Mark D'Amico", "27 months in prison", "Apr 2022"), ("Kate McClure", "1 year and 1 day in prison", "Jul 2022"), ("Johnny Bobbitt Jr.", "3 years probation · $25,000 restitution", "Oct 3, 2022")], hi=2, note="DOJ, Oct 3, 2022"), p=0.8)
seg(B, "Then New Jersey. These were separate cases, and the state sentences ran at the same time as the federal ones. They weren't stacked on top.",
    LEDGER("NEW JERSEY · BURLINGTON COUNTY", [("Mark D'Amico", "5 years state prison", "Aug 2022 · concurrent"), ("Kate McClure", "3 years state prison", "Jan 2023 · concurrent"), ("Johnny Bobbitt Jr.", "Probationary state term", "")], hi=None, note="Run concurrently with federal terms — do not add · NPR/AP, Jan 2023 · Inquirer, Aug 2022"))
seg(B, "Mark had pleaded guilty in state court back in twenty nineteen, to misapplying entrusted property. In August twenty twenty-two, he got five years in state prison.",
    LEDGER("NEW JERSEY · BURLINGTON COUNTY", [("Mark D'Amico", "5 years state prison", "Aug 2022 · concurrent"), ("Kate McClure", "3 years state prison", "Jan 2023 · concurrent"), ("Johnny Bobbitt Jr.", "Probationary state term", "")], hi=0, note="Run concurrently with federal terms — do not add · NPR/AP, Jan 2023 · Inquirer, Aug 2022"))
seg(B, "In January twenty twenty-three, Kate got three years for theft by deception, while she was already serving her federal sentence in Connecticut. She was scheduled to leave federal custody that July. Johnny's state case ended in probation too.",
    LEDGER("NEW JERSEY · BURLINGTON COUNTY", [("Mark D'Amico", "5 years state prison", "Aug 2022 · concurrent"), ("Kate McClure", "3 years state prison", "Jan 2023 · concurrent"), ("Johnny Bobbitt Jr.", "Probationary state term", "")], hi=1, note="Run concurrently with federal terms — do not add · NPR/AP, Jan 2023 · Inquirer, Aug 2022"), p=0.6)
seg(B, "Kate, who had worked for the state transportation department, was also barred from ever holding a public job again. And she and Mark were both ordered to fully reimburse GoFundMe.",
    CARD("STATE ORDERS", "Full reimbursement\nto GoFundMe", "Ordered for Kate McClure and Mark D'Amico", "NPR/AP, Jan 2023"), p=0.8)
seg(B, "Which brings us to the people this was all supposedly about. Not Johnny. The donors.",
    P("phl_skyline_flag", .5, .5, "in", PHL), m="human", p=0.5)
seg(B, "In December twenty eighteen, GoFundMe said every person who gave to the campaign had been fully refunded.",
    CARD("DEC 2018 · GOFUNDME", "All donors\nfully refunded", "Statement by spokesman Bobby Whithorne", "CBS Philadelphia / AP, Dec 2018", accent="lime"))
seg(B, "Its spokesman described it as policy. If fraud happens, donors get their money back, and the company works with law enforcement to recover it.",
    CARD("DEC 2018 · GOFUNDME", "All donors\nfully refunded", "If fraud occurs, donors are refunded and GoFundMe works with law enforcement to recover the money", "CBS Philadelphia / AP, Dec 2018", accent="lime"), p=0.6)
seg(B, "So those are two separate things. The refund came first, and it came from GoFundMe. Getting money back from the people who spent it is a different process. The court orders say what's owed. They don't tell you how much has actually been paid back.",
    VS(("THE REFUND", ["From GoFundMe", "Announced Dec 2018", "Every donor"]), ("THE RECOVERY", ["From the defendants", "Ordered by courts", "Amount repaid: not in these records"]), "CBS/AP Dec 2018 · NPR/AP Jan 2023 · DOJ Oct 2022", hi=None), p=1.5)

# 10 — PAYING IT FORWARD (24:10–25:00) ------------------------------------
B = 10
seg(B, "Twenty dollars. That's where all of this started.",
    NUM("$20", "", None, accent="white"), m="end", p=0.8)
seg(B, "Fourteen thousand, three hundred and forty-seven people decided it deserved an answer.",
    DOTS(1), p=1.0)
seg(B, "Most of the early donors gave somewhere between five dollars and a hundred.",
    DOTS(2), p=1.5)
seg(B, "The twenty-dollar favor never happened. More than fourteen thousand people tried to return it.",
    DOTS(3), p=3.0)

# ============================================================================
# REAL-MATERIAL PASS — replaces generic visuals with the actual filings, the real places and official handouts.
# Key = start of the narration line. Value = (new narration or None, new visual).
C = cred
REAL = {
 "A New Jersey couple raised": (None, CP("phl_cars_kk", "Philadelphia", C("phl_cars_kk"), .55, .45, "in", over="$400,000+", sub="raised for Johnny Bobbitt Jr.")),
 "Kate said she'd run out": (None, CP("I95_EXIT23", "I-95 southbound near the Girard Ave exit, Philadelphia", C("I95_EXIT23"), over="\"Out of gas on I-95\"", sub="Her story, as posted")),
 "Johnny had spent his last twenty": (None, CP("CITGO", "A Citgo station in Pennsylvania · not the one in the story", C("CITGO"), over="$20", sub="His last twenty, in her telling")),
 "November tenth, twenty seventeen. A Friday.": (None, DP("FED_PDF", 12, ["5:42 pm, slightly before"], "FBI affidavit ¶15(a) · photo metadata", above=.075, below=.11)),
 "We know the minute because": ("We know the minute because of the file data. Mark texted those pictures to Kate, and the photos still carried their timestamps. State investigators even pinned down the spot: an off-ramp at Girard Avenue, on I ninety-five in Philadelphia.",
     DP("PC_PDF", 1, ["Girard Avenue off-ramp"], "State affidavit · introduction", above=.04, below=.035)),
 "Six minutes later, Mark opened": ("Six minutes later, Mark opened a fundraiser of his own. He called it Paying it Forward. He asked for ten thousand dollars. According to the complaint, his page had the photo, the title, and no other text at all.",
     DP("FED_PDF", 7, ["5:48", "other than the"], "FBI affidavit ¶7 · fundraiser #1", above=.012, below=.015)),
 "Nine minutes after that, Kate opened hers.": ("Nine minutes after that, Kate opened hers. Same goal. The same, or nearly the same, photo of her and Johnny by the side of the highway.",
     DP("FED_PDF", 8, ["5:57", "nearly the same"], "FBI affidavit ¶8 · fundraiser #2", above=.012, below=.03)),
 "So what was different? The complaint describes": ("So what was different? Mark's page had a picture and a title. Kate's page had the part people would actually repeat.", None),
 "A stranded woman. A highway at night.": (None, CP("I95_4K", "I-95, Philadelphia", C("I95_4K"), .6, .5, "pl")),
 "Here's the version that got told": ("Here's the story on the page, as prosecutors later quoted it.", DP("PC_PDF", 1, ["make it all the way down I-95"], "The campaign text · quoted in the state affidavit", above=.02, below=.085)),
 "Kate was driving into Philadelphia": (None, CP("I95_EXIT22", "I-95 southbound, Philadelphia", C("I95_EXIT22"), over="~11 PM", sub="Her account: an exit ramp off I-95 southbound")),
 "In her telling, a homeless man": ("In her telling, Johnny saw her pull over, told her to get back in the car and lock the doors, and a few minutes later came back with a red gas can. Bought, she wrote, with his last twenty dollars.",
     DP("PC_PDF", 1, ["red gas can."], "The campaign text · quoted in the state affidavit", above=.035, below=.025)),
 "On the page, Kate wrote that Johnny never asked": (None, CP("GIRARD", "Girard Avenue, Fishtown, Philadelphia", C("GIRARD"), over="\"His spot\"", sub="Kate's campaign text, as quoted in 2018 coverage")),
 "It's a good story. It's specific.": (None, CP("phl_skyline_traffic", "Philadelphia", C("phl_skyline_traffic"), .5, .6, "pl")),
 "What the photo couldn't show": (None, CP("I95_EXIT23", "Near the Girard Ave exit of I-95, Philadelphia", C("I95_EXIT23"))),
 "According to investigators, that guy was Johnny.": (None, CP("SUGARHOUSE", "SugarHouse Casino (now Rivers Casino), Philadelphia", C("SUGARHOUSE"), over="At least a month", sub="How long the couple had known Johnny")),
 "By midday on November fourteenth": (None, DP("FED_PDF", 8, ["$769"], "FBI affidavit ¶9", above=.01, below=.06)),
 "That same day, a friend texted Kate a warning.": (None, DP("FED_PDF", 13, ["backfire"], "FBI affidavit ¶15(c) · Nov 15, 2017", above=.06, below=.07)),
 "That night, Kate and Mark sat with Johnny": (None, CP("phl_night_dm", "Philadelphia", C("phl_night_dm"), .5, .5, "in", over="NOV 15 · NIGHT", sub="The couple films Johnny reading the article")),
 "It's not hard to see why people shared it.": (None, NUM("$20", "an amount everybody understands", None, accent="lime")),
 "And the ending was built in.": (None, CP("phl_cityhall_night", "Philadelphia City Hall", C("phl_cityhall_night"), .5, .4, "out")),
 "The donate button stopped feeling": (None, CP("phl_skyline_flag", "Philadelphia", C("phl_skyline_flag"))),
 "The paper sent a photographer, Elizabeth Robertson.": (None, CP("CITGO", "A Citgo station in Pennsylvania · not the one in the case", C("CITGO"), over="A posed press photo", sub="The Inquirer · Elizabeth Robertson · not shown (rights)")),
 "Two days later, Kate and Johnny were on Good Morning America.": (None, CP("GMA", "Times Square Studios, New York · home of Good Morning America", C("GMA"), over="NOV 26, 2017", sub="Kate and Johnny on national TV")),
 "On the page itself, the updates kept coming.": (None, DP("FED_PDF", 9, ["Hey guys, just to clear it up"], "FBI affidavit ¶10 · an update posted to the campaign", above=.012, below=.2)),
 "By the time donations stopped in December": (None, DP("PC_PDF", 2, ["14,347 compassionate and trusting donors", "contributed a total of $402,706"], "State affidavit · the total", above=.012, below=.03)),
 "And here's where the payouts went.": (None, DP("FED_PDF", 10, ["$347,567"], "FBI affidavit ¶12–13 · disposition of funds", above=.17, below=.04)),
 "There was no house. And Mark would later admit": (None, DP("PC_PDF", 2, ["no trust was ever"], "State affidavit", above=.03, below=.03)),
 "On paper, the answer was simple. Kate.": (None, DP("FED_PDF", 13, ["trust you with any money"], "FBI affidavit ¶15(d) · Nov 17, 2017", above=.03, below=.11)),
 "Thirteen days later, Mark suggested": (None, DP("FED_PDF", 14, ["card each"], "FBI affidavit ¶15(g) · Nov 30, 2017", above=.06, below=.1)),
 "And on December sixth, Kate sent Mark": (None, DP("FED_PDF", 15, ["$1,000"], "FBI affidavit ¶15(i) · Dec 6, 2017", above=.02, below=.12)),
 "December second. Johnny texts Kate.": (None, DP("FED_PDF", 15, ["money situation"], "FBI affidavit ¶15(h) · Dec 2, 2017", above=.07, below=.08)),
 "He's not asking for a car.": (None, DP("FED_PDF", 15, ["money situation"], "FBI affidavit ¶15(h) · Dec 2, 2017", above=.07, below=.08)),
 "Picture the two screens.": (None, CP("phl_skyline_flag", "Philadelphia", C("phl_skyline_flag"), .4, .5, "pr")),
 "On December eleventh, Mark told Kate": (None, DP("FED_PDF", 15, ["stopped accepting"], "FBI affidavit ¶15(j) · Dec 11, 2017", above=.04, below=.02)),
 "Sixteen days later, on December twenty-seventh": (None, DP("FED_PDF", 11, ["$25,000"], "FBI affidavit ¶13(d) · Dec 27, 2017", above=.03, below=.05)),
 "Meanwhile, the couple's own account": (None, DP("FED_PDF", 16, ["car because"], "FBI affidavit ¶15(m)–(n) · February 2018", above=.03, below=.25)),
 "March third, twenty eighteen. Johnny texts": (None, DP("FED_PDF", 17, ["hate asking"], "FBI affidavit ¶15(q) · Mar 3, 2018", above=.02, below=.08)),
 "He says he hates asking again.": (None, DP("FED_PDF", 17, ["hate asking"], "FBI affidavit ¶15(q) · Mar 3, 2018", above=.02, below=.08)),
 "Later that same day, Kate tells him": (None, DP("FED_PDF", 17, ["hate asking", "playing cards"], "FBI affidavit ¶15(q) · Mar 3, 2018", above=.02, below=.03)),
 "By spring, things were coming apart.": (None, CP("I95_LINDEN", "I-95, Philadelphia", C("I95_LINDEN"), .5, .5, "pr")),
 "On March twentieth, Mark admitted": (None, DP("FED_PDF", 17, ["blew hundreds"], "FBI affidavit ¶15(r)–(s) · March 2018", above=.02, below=.06)),
 "In June, Kate sold the camper": (None, LEDGER("THE CAMPER", [("Bought · titled to Kate", "$18,350", "Dec 4, 2017"), ("Sold · check to Kate", "$10,000", "June 11, 2018")], hi=1, note="State affidavit pp. 2, 9 · Inquirer timeline")),
 "By late August, Johnny was homeless again": (None, CP("I95_SOUTH", "I-95, Philadelphia", C("I95_SOUTH"), over="AUG 2018", sub="Johnny is homeless again")),
 "Here's what did happen. On December fourth": (None, DP("PC_PDF", 2, ["purchased a travel trailer"], "State affidavit · the trailer", above=.03, below=.04)),
 "Three days. A TV interview": (None, CP("COURT_BURL", "Burlington County Courthouse, Mount Holly, N.J. · 1936 survey photo", C("COURT_BURL"))),
 "Which one was true? The bank records": (None, DP("PC_PDF", 2, ["Paula"], "State affidavit · the civil case", above=.03, below=.05)),
 "So where did it go?": (None, DP("FED_PDF", 10, ["DISPOSITION"], "FBI affidavit · disposition of funds", above=.01, below=.25)),
 "And some of it went on trips.": (None, CP("LV", "Las Vegas Strip", C("LV"), over="DEC 2017", sub="Las Vegas · Disneyland · Disney World · New York City")),
 "According to the federal complaint, about a hundred and fifty thousand": (None, DP("FED_PDF", 11, ["$150,000"], "FBI affidavit ¶14", above=.02, below=.11)),
 "So by the time of the TV interview": (None, CP("SUGARHOUSE", "SugarHouse Casino, Philadelphia", C("SUGARHOUSE"), .4, .5)),
 "But investigators were about to find": (None, CP("FLORENCE", "Florence Township municipal building, N.J.", C("FLORENCE"))),
 "Investigators would end up going through": (None, DP("FED_PDF", 11, ["seized"], "FBI affidavit ¶15 · electronic evidence", above=.06, below=.04)),
 "Here's what was around it.": (None, DP("FED_PDF", 12, ["lying part"], "FBI affidavit ¶15(b) · Nov 13, 2017", above=.1, below=.2)),
 "According to the complaint, Mark's answer": ("According to the complaint, Kate tells Mark she's just worried about the lying part. Mark answers that it'll be a tiny little lie, that everything else is true, and that the two of them texted about it over a month ago.",
     DP("FED_PDF", 12, ["tiny little lie", "over a month ago"], "FBI affidavit ¶15(b) · Nov 13, 2017", above=.1, below=.12)),
 "The same paragraph quotes another line from Mark.": ("And his last message on the subject has a line worth reading slowly.", DP("FED_PDF", 12, ["little thing"], "FBI affidavit ¶15(b) · Nov 13, 2017", above=.15, below=.04)),
 "Three days earlier, on the night the page went up": (None, DP("PC_PDF", 3, ["make something up"], "State affidavit · Nov 10, 2017, about 7:25 PM", above=.11, below=.02)),
 "So, the gas. Kate never ran out of gas": (None, CP("I95_4K", "I-95, Philadelphia", C("I95_4K"), .4, .5, "in", over="It didn't happen", sub="Admitted in Kate's federal guilty plea")),
 "When the three were charged in New Jersey": (None, CP("MUGS", "Charged Nov 2018 · L–R: Mark D'Amico, Johnny Bobbitt Jr., Kate McClure", C("MUGS"))),
 "Johnny's part, as prosecutors describe it": (None, DP("FED_PDF", 18, ["Bobbitt admitted that the story"], "FBI affidavit ¶16 · Johnny's plea", above=.02, below=.09)),
 "Here's how it ended in court.": (None, CP("COURT_BURL", "Burlington County Courthouse, Mount Holly, N.J.", C("COURT_BURL"), .5, .5, "out")),
 "In January twenty twenty-three, Kate got three years": (None, CP("FCI", "FCI Danbury, Connecticut · federal prison", C("FCI"))),
 "Which brings us to the people": (None, CP("phl_skyline_flag", "Philadelphia", C("phl_skyline_flag"))),
}
for s_ in S:
    for k, (vo, vis) in REAL.items():
        if s_['vo'].startswith(k):
            if vo: s_['vo'] = vo
            if vis: s_['v'] = vis
            s_['_real'] = True
# photos that could not be downloaded this run fall back to credited Philadelphia photos
import os as _os, json as _json
_rp = _os.path.join(_os.path.dirname(__file__), '.cache', 'work', 'report.json')
_ok = _json.load(open(_rp)) if _os.path.exists(_rp) else {}
_FB = ["phl_skyline_flag", "phl_skyline_traffic", "phl_night_dm", "phl_cars_kk"]
for n_, s_ in enumerate(S):
    v = s_['v']
    if v['t'] == 'photo' and v['img'] in _ok and not _ok[v['img']]['ok']:
        fb = _FB[n_ % len(_FB)]; s_['v'] = CP(fb, "Philadelphia", C(fb), .5, .5, v['mv'], v.get('over'), v.get('sub'))
# remaining generic photos fall back to Philadelphia photos (all real places)
for s_ in S:
    v = s_['v']
    if v['t'] == 'photo' and v['img'] not in A:
        s_['v'] = CP("phl_cityhall_night", "Philadelphia", C("phl_cityhall_night"))


# ============================================================================
# PHOTO PASS — ~90 % of the screen time carries a real photo. Every graphic scene gets a matching photo:
# document pages sit on top of it, other graphics share the frame with it (graphic left, photo right).
# Rules are checked in order against the narration; the first match wins. Pools rotate so photos don't repeat back-to-back.
RULES = [
    (("Megyn Kelly", "on TV", "TV interview", "national TV audience"), ["MEGYN"]),
    (("Paula Dow", "judge stepped", "escrow", "deadline passed", "Nothing moved", "the lawyers' word", "court order"), ["DOW_HEARING", "COURT_VULTURE"]),
    (("lawsuit", "sued", "filed suit", "plaintiff"), ["DOW_HEARING", "JOHNNY_STREET", "COURT_VULTURE"]),
    (("search warrant", "took Kate's phone", "sixty thousand messages"), ["DAMICO_SEARCH", "FLORENCE"]),
    (("arrested and charged", "were charged", "county prosecutor", "Prosecutors, it says"), ["BCPO_PRESSER", "MUGS"]),
    (("Camden", "pleaded guilty", "guilty plea", "her lawyer"), ["KATE_CAMDEN", "KATE_MTHOLLY"]),
    (("twenty-seven months", "five years in state prison", "Mark had pleaded"), ["DAMICO_SENT", "DAMICO_ARRAIGN", "DAMICO_AP"]),
    (("a year and a day", "theft by deception", "Kate, who had worked"), ["KATE_MTHOLLY", "KATE_CAMDEN"]),
    (("three years of probation", "One person. Three roles", "man the money is for", "plaintiff, saying", "defendant, admitting"), ["JOHNNY_STREET", "TRIO_DEC5", "MUGS"]),
    (("camper", "trailer"), ["JOHNNY_CAMPER", "JOHNNY_CAMPER2"]),
    (("homeless again", "back on the street", "Johnny's side", "five hundred", "hates asking", "addiction", "treatment"), ["JOHNNY_STREET", "JOHNNY_CAMPER2", "JOHNNY_CAMPER"]),
    (("Good Morning America", "Inquirer", "photographer", "Citgo", "posed"), ["CITGO_POSE", "CITGO_POSE3", "CITGO_POSE2", "CITGO"]),
    (("casino", "SugarHouse", "card games", "poker", "gambling", "cash"), ["SUGARHOUSE", "AC_BALLYS", "LV", "AC_RESORTS", "AC_BOARDWALK"]),
    (("BMW", "bags", "crypto", "trips", "Las Vegas"), ["LV", "TSQ", "AC_BOARDWALK", "TRIO_DEC5", "TSQ2"]),
    (("mom", "lie", "made up", "make something up", "texted her boyfriend", "best friend"), ["GFM_PHOTO", "JOHNNY_KATE2", "JOHNNY_KATE"]),
    (("photo", "picture", "5:42", "five forty-two", "shutter"), ["GFM_PHOTO", "I95_EXIT23"]),
    (("I ninety-five", "gas", "ramp", "highway"), ["I95_EXIT23", "I95_4K", "I95_EXIT22"]),
    (("donor", "fourteen thousand", "refund", "GoFundMe said"), ["phl_skyline_flag", "phl_cityhall_night", "phl_cars_kk"]),
]
BLOCK_POOL = {
    0: ["GFM_PHOTO", "CITGO_POSE", "I95_EXIT23", "JOHNNY_KATE2", "TRIO_DEC5"],
    1: ["GFM_PHOTO", "I95_EXIT23", "JOHNNY_KATE", "SUGARHOUSE", "I95_EXIT22", "GIRARD", "JOHNNY_KATE2", "I95_4K"],
    2: ["CITGO_POSE", "TRIO_DEC5", "CITGO_POSE2", "JOHNNY_KATE2", "CITGO_POSE3", "GMA", "phl_cars_kk"],
    3: ["TRIO_DEC5", "JOHNNY_KATE", "JOHNNY_CAMPER", "JOHNNY_KATE2", "CITGO_POSE3", "JOHNNY_CAMPER2"],
    4: ["JOHNNY_KATE", "JOHNNY_CAMPER", "TRIO_DEC5", "JOHNNY_CAMPER2", "JOHNNY_KATE2", "SUGARHOUSE"],
    5: ["JOHNNY_STREET", "MEGYN", "DOW_HEARING", "COURT_BURL", "COURT_VULTURE", "JOHNNY_CAMPER2"],
    6: ["SUGARHOUSE", "LV", "AC_BALLYS", "TRIO_DEC5", "TSQ", "AC_RESORTS", "DAMICO_SEARCH"],
    7: ["GFM_PHOTO", "CITGO_POSE2", "JOHNNY_KATE", "JOHNNY_KATE2", "I95_EXIT23", "CITGO_POSE3"],
    8: ["MUGS", "BCPO_PRESSER", "JOHNNY_STREET", "KATE_CAMDEN", "CITGO_POSE", "COURT_VULTURE", "DAMICO_AP"],
    9: ["DAMICO_SENT", "KATE_MTHOLLY", "COURT_VULTURE", "KATE_CAMDEN", "DAMICO_ARRAIGN", "COURT_BURL", "phl_skyline_flag"],
    10: ["phl_skyline_flag", "phl_cityhall_night", "phl_cars_kk"],
}
def _pick(s_, last):
    for keys, pool in RULES:
        if any(k.lower() in s_['vo'].lower() for k in keys):
            c = [p for p in pool if p != last] or pool; return c[0]
    pool = BLOCK_POOL[s_['block']]; c = [p for p in pool if p != last] or pool
    return c[_pick.n % len(c)]
_pick.n = 0
_last = None
for s_ in S:
    v = s_['v']
    if v['t'] == 'photo':
        _last = v['img']; continue
    if v['t'] == 'dots' or (not s_['vo'] and v['t'] == 'msg' and False):
        continue
    _pick.n += 1
    k = _pick(s_, _last)
    if _ok and k in _ok and not _ok[k]['ok']:
        k = "phl_skyline_flag"
    v['side'] = k; v['side_credit'] = C(k) if A[k]['kind'] != 'case_img' else A[k]['credit']
    v['side_caption'] = A[k].get('caption') and f"{A[k]['caption']} · {A[k]['date']}"
    _last = k


# ============================================================================
# ROTATION — no photo stays on screen longer than 5 s. build.py calls rotate(scenes) once frame counts are known.
MAX_HOLD_F = 120   # 5 s at 24 fps
def meta(k):
    a = A[k]
    if a['kind'] == 'case_img':
        cap = a.get('caption', "Burlington County Prosecutor's Office handout") + (f" · {a['date']}" if a.get('date') else '')
        return dict(key=k, credit=a['credit'], caption=cap, tag=cap)
    return dict(key=k, credit=C(k), caption=PLACE.get(k), tag=PLACE.get(k, "Philadelphia"))
PLACE = dict(I95_EXIT23="I-95 near the Girard Ave exit, Philadelphia", I95_EXIT22="I-95 southbound, Philadelphia", I95_4K="I-95, Philadelphia",
             I95_LINDEN="I-95, Philadelphia", I95_SOUTH="I-95, South Philadelphia", SUGARHOUSE="SugarHouse Casino (now Rivers), Philadelphia",
             GIRARD="Girard Avenue, Fishtown, Philadelphia", COURT_BURL="Burlington County Courthouse, Mount Holly (1936)", CITGO="A Citgo station in Pennsylvania",
             LV="Las Vegas Strip", GMA="Times Square Studios, home of Good Morning America", FLORENCE="Florence Township municipal building, N.J.",
             BORDENTOWN="Bordentown City Hall, N.J.", FCI="FCI Danbury, Connecticut", AC_BALLYS="Bally's, Atlantic City boardwalk",
             AC_BOARDWALK="Atlantic City boardwalk", AC_RESORTS="Resorts casino, Atlantic City", TSQ="Times Square, New York", TSQ2="Times Square, New York",
             phl_cars_kk="Philadelphia", phl_cityhall_night="Philadelphia City Hall", phl_skyline_flag="Philadelphia", phl_night_dm="Philadelphia",
             phl_skyline_traffic="Philadelphia")
def _pool_for(s_):
    out = []
    for keys, pool in RULES:
        if any(k.lower() in s_['vo'].lower() for k in keys): out += pool
    out += BLOCK_POOL[s_['block']]
    seen = set(); res = []
    for k in out:
        if k not in seen and (not _ok or k not in _ok or _ok[k]['ok']): seen.add(k); res.append(k)
    return res
def rotate(scenes):
    from collections import Counter
    used = Counter()
    for sc in scenes:
        v = sc['v']
        first = v.get('side') or (v.get('img') if v['t'] == 'photo' else None)
        if not first: continue
        n = -(-sc['frames'] // MAX_HOLD_F)
        keys = [first]; used[first] += 1
        pool = _pool_for(sc)
        for j in range(1, n):
            cand = [k for k in pool if k != keys[-1] and k not in keys[-2:]] or [k for k in pool if k != keys[-1]] or pool
            k = min(cand, key=lambda k: (used[k], cand.index(k))); keys.append(k); used[k] += 1
        v['rot'] = [meta(k) for k in keys]; v['rot_len'] = -(-sc['frames'] // n)
    return used
