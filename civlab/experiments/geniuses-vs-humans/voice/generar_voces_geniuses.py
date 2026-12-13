# -*- coding: utf-8 -*-
"""
2 GENIUSES VS 1,000 HUMANS - Generador de la voz del narrador con ElevenLabs (se ejecuta en TU ordenador).
La clave se lee de la variable ELEVENLABS_API_KEY que pide GENERAR_VOCES_GENIUSES.bat. No la escribas en este archivo.
Crea la carpeta "voces_geniuses_v1" con 001.mp3, 002.mp3... Si se corta, vuelve a ejecutarlo: sigue donde lo dejo.
Para repetir una frase concreta: borra su mp3 y vuelve a ejecutarlo.
"""
import os, sys, json, time, builtins
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "voces_geniuses_v1"); os.makedirs(OUT, exist_ok=True)
LOGF = os.path.join(OUT, "log.txt")
_print = builtins.print
def print(*a, **k):
    _print(*a, **k)
    with open(LOGF, "a", encoding="utf-8") as f: f.write(" ".join(str(x) for x in a) + "\n")
print("==== inicio", time.strftime("%H:%M:%S"))
try:
    import requests
except Exception as e:
    print("Falta la libreria requests:", e); sys.exit(1)
KEY = (os.environ.get("ELEVENLABS_API_KEY") or "").strip()
if not KEY: print("Falta la clave. Ejecuta GENERAR_VOCES_GENIUSES.bat"); sys.exit(1)
if not KEY.startswith("sk_"): print("Esa no es la clave: la clave buena empieza por sk_. Crea una clave nueva y copia la que empieza por sk_."); sys.exit(1)
API = "https://api.elevenlabs.io/v1"; H = {"xi-api-key": KEY}
VJ = os.path.join(OUT, "voices.json")

DESC = ("Charismatic American male narrator in his mid 30s, General American accent, energetic YouTube storyteller, "
        "warm and expressive, dynamic intonation with dramatic pauses, natural conversational pacing, clear diction, a smile in the voice.")
SAMPLE = ("Two geniuses versus one thousand humans. Both start with absolutely nothing. "
          "But in exactly one hundred years, the barrier will disappear, and only one civilization will survive. Let's find out!")

LINES = [
[1, "narrator", "[dramatic] Two geniuses... versus one thousand humans. Who will win after one hundred years?"],
[2, "narrator", "No weapons. No buildings. No technology. Both civilizations start with absolutely nothing."],
[3, "narrator", "But in exactly one hundred years, the barrier will disappear... and only one civilization will emerge victorious."],
[4, "narrator", "[excited] Can intelligence defeat numbers? Let's find out!"],
[5, "narrator", "Year zero. On the left, Leo and Ada: two of the smartest people who ever lived. On the right: one thousand completely ordinary humans."],
[6, "narrator", "And Leo and Ada waste absolutely no time..."],
[7, "narrator", "[excited] Year four: their first baby is born! The genius family just grew by fifty percent."],
[8, "narrator", "Then they dig up something strange... a glowing purple rock. They call it Aetherium."],
[9, "narrator", "The humans make stone tools. The geniuses make fire... and another baby."],
[10, "narrator", "[laughs] At this rate, the geniuses will outnumber the humans in... about four hundred years."],
[11, "narrator", "Year ten. Hunger killed over a hundred humans, but there are still eight hundred and eighty-nine of them. The geniuses? A family of four."],
[12, "narrator", "The humans just invented farming. No more chasing rabbits through the forest."],
[13, "narrator", "And look: they found the same glowing rock."],
[14, "narrator", "Baby number four for the geniuses... and optimized farming. Crop rotation, solved in one afternoon."],
[15, "narrator", "Here's the thing. A thousand people can try a thousand ideas at once. The geniuses can only try a few..."],
[16, "narrator", "[whispers] but every one of those ideas is brilliant."],
[17, "narrator", "Herbal medicine! Fewer deaths, longer lives."],
[18, "narrator", "Year twenty. Four discoveries each. It's a tie... between seven people and nine hundred thirty-one."],
[19, "narrator", "And the geniuses keep having babies. Lots of babies."],
[20, "narrator", "[excited] Bronze! The humans just forged their first metal weapons."],
[21, "narrator", "The geniuses answer with writing and mathematics. Their knowledge can finally outlive them."],
[22, "narrator", "[ominous] But then... the rain stops."],
[23, "narrator", "Famine! When your whole civilization fits in one house, every single life counts."],
[24, "narrator", "Year thirty. The geniuses survived the famine... and still pulled off metallurgy AND engineering in the same year."],
[25, "narrator", "Sixteen geniuses now. And for the first time, they're ahead in technology."],
[26, "narrator", "The humans? They're enjoying golden age after golden age."],
[27, "narrator", "[excited] Then: electricity! The first light bulbs on this entire continent."],
[28, "narrator", "The humans answer with stone walls... and iron swords. A lot of iron swords."],
[29, "narrator", "[shouting] An earthquake hits the genius town!"],
[30, "narrator", "And the humans have no idea what's happening on the other side of that wall."],
[31, "narrator", "Year forty, and this is where things get absolutely insane."],
[32, "narrator", "[excited] Computers. Robotics. Artificial intelligence. All in the same year!"],
[33, "narrator", "Thirty-four geniuses... and now, robots building robots."],
[34, "narrator", "Fusion power! Unlimited energy."],
[35, "narrator", "[ominous] Then a fire breaks out in the genius city."],
[36, "narrator", "And the geniuses make a decision that changes everything: combat robots... and energy shields."],
[37, "narrator", "Wait... why would a peaceful family of geniuses build an army?"],
[38, "narrator", "Because they know exactly what happens in year one hundred."],
[39, "narrator", "Year fifty. Halfway there. Eighty-one geniuses, eighty-eight robots... against more than eleven hundred humans."],
[40, "narrator", "Fourteen technologies against seven. The humans are stuck in the Middle Ages."],
[41, "narrator", "Big town, lots of farms... but new ideas are getting harder to find."],
[42, "narrator", "Irrigation! Now they can feed even more people."],
[43, "narrator", "[whispers] The humans have absolutely no idea what's coming."],
[44, "narrator", "On the other side, the robot army grows every single day."],
[45, "narrator", "[laughs] And then... a riot. Turns out even geniuses argue about who does the dishes."],
[46, "narrator", "Year sixty. A hundred and seventy-seven geniuses, and almost six hundred robots doing all the work."],
[47, "narrator", "The humans, meanwhile, are still plowing fields by hand."],
[48, "narrator", "Not a single new discovery in years. It's like time stopped."],
[49, "narrator", "But the humans still have one thing the geniuses don't: numbers. Fourteen hundred of them."],
[50, "narrator", "For now."],
[51, "narrator", "The genius city keeps growing... floor after floor, dome after dome."],
[52, "narrator", "And Leo and Ada are getting old."],
[53, "narrator", "Year seventy. And this is the saddest moment of the whole experiment."],
[54, "narrator", "[sad] Leo has died. The man who started it all, with nothing but his bare hands."],
[55, "narrator", "Four hundred and sixty people carry his genes now. Most of them inherited his brain."],
[56, "narrator", "[excited] Plasma weapons!"],
[57, "narrator", "On the human side, the town keeps growing... but still no new ideas."],
[58, "narrator", "[ominous] Then a mystery fever hits the genius city..."],
[59, "narrator", "[sad] and Ada is gone too. The founders are dead. Can their children finish what they started?"],
[60, "narrator", "Year eighty. Twenty years left. The humans start training soldiers."],
[61, "narrator", "A thousand geniuses now. Twenty-five hundred robots."],
[62, "narrator", "And another famine. Seriously."],
[63, "narrator", "[excited] But then, the humans finally break through! Writing, gunpowder AND the steam engine, all at once!"],
[64, "narrator", "Twenty-eight years of nothing... then three discoveries in a single year."],
[65, "narrator", "Factories, cannons, smoke everywhere. Could this be the comeback?"],
[66, "narrator", "But look at the population. For the first time ever... the geniuses outnumber the humans."],
[67, "narrator", "Year ninety. Ten years left. Look at military power: the geniuses are fourteen times stronger."],
[68, "narrator", "But the humans have something else: courage. And in a war, courage can do crazy things."],
[69, "narrator", "Both sides are getting ready. Robot factories on one side... musket drills on the other."],
[70, "narrator", "And a golden age for the geniuses, right on time."],
[71, "narrator", "When the countdown hits zero: three hundred eighty-five human soldiers..."],
[72, "narrator", "against three hundred four genius soldiers and fifty-nine combat robots."],
[73, "narrator", "[whispers] This is it. The barrier is about to fall."],
[74, "narrator", "[shouting] Year one hundred! The barrier is gone!"],
[75, "narrator", "And the geniuses attack first!"],
[76, "narrator", "Battle one: plasma against muskets. Three hundred sixty-four against three hundred eighty-five. Almost even."],
[77, "narrator", "But plasma goes straight through wooden shields. Three hundred and seventy humans fall."],
[78, "narrator", "The humans pull back and draft more men."],
[79, "narrator", "[excited] And the geniuses? They reprogram their worker robots into soldiers. Over a thousand of them, in a single night!"],
[80, "narrator", "Battle two: sixteen hundred troops against a hundred and fifty defenders."],
[81, "narrator", "The front line moves deep into human territory."],
[82, "narrator", "[dramatic] Final battle. The human capital."],
[83, "narrator", "Twenty-six hundred against a hundred and twelve. The last humans fight street by street..."],
[84, "narrator", "but it's not enough."],
[85, "narrator", "[dramatic] The capital has fallen."],
[86, "narrator", "The winners: the geniuses. Two people became almost seven thousand, plus seven thousand robots. And the surviving humans? Citizens of the genius republic now."],
[87, "narrator", "Numbers won the start. Science won the rest. Who would you bet on?"]
]

def post(path, body, tries=4):
    for i in range(tries):
        r = requests.post(API + path, headers=H, json=body, timeout=180)
        if r.status_code == 429 or r.status_code >= 500: time.sleep(5 * (i + 1)); continue
        return r
    return r
def get(path, params=None): return requests.get(API + path, headers=H, params=params, timeout=60)
def err(r): return "%s %s" % (r.status_code, r.text[:300])

def design():
    gid = None
    for path, body in [("/text-to-voice/design", {"voice_description": DESC, "text": SAMPLE, "model_id": "eleven_ttv_v3"}),
                       ("/text-to-voice/design", {"voice_description": DESC, "text": SAMPLE, "model_id": "eleven_multilingual_ttv_v2"}),
                       ("/text-to-voice/create-previews", {"voice_description": DESC, "text": SAMPLE})]:
        r = post(path, body)
        if r.status_code == 200 and r.json().get("previews"):
            gid = r.json()["previews"][0]["generated_voice_id"]; break
        print("   (diseno no disponible:", err(r), ")")
    if gid:
        body = {"voice_name": "Civilization Lab - Narrator", "voice_description": DESC, "generated_voice_id": gid}
        for path in ("/text-to-voice", "/text-to-voice/create-voice-from-preview"):
            r = post(path, body)
            if r.status_code == 200: return r.json()["voice_id"]
            print("   (no se pudo guardar:", err(r), ")")
    return biblioteca()

def biblioteca():
    for params in ({"page_size": 40, "language": "en", "gender": "male", "accent": "american", "use_cases": "narrative_story", "sort": "usage_character_count_1y"},
                   {"page_size": 40, "language": "en", "gender": "male", "accent": "american", "sort": "usage_character_count_1y"}):
        r = get("/shared-voices", params)
        if r.status_code != 200: print("   (biblioteca:", err(r), ")"); continue
        for v in r.json().get("voices", []):
            print("   voz de biblioteca: %s" % v.get("name"))
            r2 = post("/voices/add/%s/%s" % (v["public_owner_id"], v["voice_id"]), {"new_name": "Civilization Lab - Narrator"})
            if r2.status_code == 200: return r2.json()["voice_id"]
            return v["voice_id"]
    sys.exit("No encontre voz de narrador")

s_ = get("/user/subscription")
if s_.status_code == 200:
    j = s_.json(); print("Plan: %s | caracteres usados %s de %s" % (j.get("tier"), j.get("character_count"), j.get("character_limit")))
voices = json.load(open(VJ)) if os.path.exists(VJ) else {}
if "narrator" not in voices:
    # reuse the channel narrator if it was already created (same voice in every video)
    r = get("/voices")
    if r.status_code == 200:
        for v in r.json().get("voices", []):
            if v.get("name") == "Civilization Lab - Narrator": voices["narrator"] = v["voice_id"]; print("Usando la voz del narrador que ya existe"); break
if "narrator" not in voices:
    print("Creando la voz del narrador..."); voices["narrator"] = design()
json.dump(voices, open(VJ, "w"), indent=1)
print("Voz lista:", voices["narrator"])

for n, who, text in LINES:
    f = os.path.join(OUT, "%03d.mp3" % n)
    if os.path.exists(f) and os.path.getsize(f) > 1000: continue
    print("%03d %s" % (n, text[:80]))
    r = post("/text-to-speech/%s?output_format=mp3_44100_128" % voices[who], {"text": text, "model_id": "eleven_v3", "language_code": "en"})
    if r.status_code != 200:
        print("   error", err(r))
        if r.status_code in (401, 402, 403) or "invalid_api_key" in r.text: print("Para: problema de clave, cuenta, permisos o creditos."); sys.exit(1)
        continue
    open(f, "wb").write(r.content)
print("Hecho. Audios en:", OUT)
