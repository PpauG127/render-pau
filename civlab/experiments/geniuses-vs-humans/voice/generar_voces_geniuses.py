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
[6, "narrator", "And the humans already have a problem. A thousand hungry mouths... and zero food."],
[7, "narrator", "[excited] Year four: the humans discover fire!"],
[8, "narrator", "Meanwhile, the geniuses dig up something way stranger. A glowing purple rock nobody has ever seen. They call it... Aetherium."],
[9, "narrator", "Stone tools, a golden age... the humans are on fire. And the geniuses?"],
[10, "narrator", "[laughs] Year eight. They finally make fire. Turns out a thousand people rubbing sticks together beats two geniuses rubbing sticks together."],
[11, "narrator", "Year ten. Hunger killed over a hundred humans... but there are still eight hundred and eighty-nine of them. The geniuses? A family of three."],
[12, "narrator", "Leo and Ada invent precision tools. Perfectly engineered... for exactly three people."],
[13, "narrator", "And look: the humans found the same glowing rock. Nobody knows what it does yet."],
[14, "narrator", "Here's the thing. A thousand people can try a thousand ideas at once. The geniuses can only try two..."],
[15, "narrator", "[whispers] but every one of those ideas is brilliant."],
[16, "narrator", "Optimized farming! The geniuses solved crop rotation in a single afternoon."],
[17, "narrator", "Year twenty, and the humans are winning the tech race: four discoveries to three. Population: nine hundred thirty-one... against four."],
[18, "narrator", "Leo and Ada don't look worried. Not even a little."],
[19, "narrator", "[excited] Bronze! The humans just forged their first metal weapons."],
[20, "narrator", "While Ada invents medicine. Fewer deaths, longer lives... and that is going to matter a lot later."],
[21, "narrator", "[ominous] But then... the rain stops."],
[22, "narrator", "Famine! The genius crops are dying. When your whole civilization is six people, every single life counts."],
[23, "narrator", "Year thirty. The geniuses survived. The humans? They're enjoying another golden age."],
[24, "narrator", "Now Leo and Ada invent writing and mathematics. Their knowledge can finally outlive them."],
[25, "narrator", "Remember that. It's going to be important."],
[26, "narrator", "On the other side, the humans build stone walls... and forge iron swords. A lot of iron swords."],
[27, "narrator", "And the geniuses get hit by another famine!"],
[28, "narrator", "[excited] But they strike back: metallurgy AND engineering, in the same year!"],
[29, "narrator", "Year forty. Seven discoveries each. It's a tie... between nine people and a thousand."],
[30, "narrator", "And the humans have no idea what's happening on the other side of that wall."],
[31, "narrator", "[ominous] Then... something falls from the sky."],
[32, "narrator", "[shouting] A meteor! Right on top of the genius town!"],
[33, "narrator", "But inside the crater... rare crystals."],
[34, "narrator", "Then a third famine. At this point, nature clearly hates the geniuses."],
[35, "narrator", "[excited] And they answer with... electricity! The first light bulbs on this entire continent."],
[36, "narrator", "Year fifty. Halfway there. Fourteen geniuses against more than eleven hundred humans."],
[37, "narrator", "The humans are stuck in the Middle Ages. Big town, lots of farms... but new ideas are getting harder to find."],
[38, "narrator", "Irrigation! Now they can feed even more people."],
[39, "narrator", "And on the other side... this is where things get absolutely insane."],
[40, "narrator", "[excited] Computers. Robotics. Artificial intelligence. All in the same year!"],
[41, "narrator", "The shock crashes their economy... but the robots don't care. They just keep working."],
[42, "narrator", "Year sixty. Twenty-three geniuses... and twenty-three robots. And now, the robots are building more robots."],
[43, "narrator", "Fusion power! Unlimited energy."],
[44, "narrator", "The humans, meanwhile, are still plowing fields by hand."],
[45, "narrator", "Then the geniuses make a decision that changes everything. Combat robots... and energy shields."],
[46, "narrator", "Wait... why would a peaceful family of geniuses build an army?"],
[47, "narrator", "Because they know exactly what happens in year one hundred."],
[48, "narrator", "[whispers] The humans have absolutely no idea what's coming."],
[49, "narrator", "Plasma weapons."],
[50, "narrator", "Year seventy. And this is the saddest moment of the whole experiment."],
[51, "narrator", "[sad] Leo has died. The man who needed eight years to make fire... and then built a fusion reactor."],
[52, "narrator", "Over sixty people carry his genes now. Most of them inherited his brain."],
[53, "narrator", "On the human side, the town keeps growing... but not a single new discovery in almost twenty years."],
[54, "narrator", "[ominous] Then a mystery fever hits the genius city..."],
[55, "narrator", "[sad] and Ada is gone too. The founders are dead. Can their children finish what they started?"],
[56, "narrator", "Year eighty. Twenty years left. The humans start training soldiers."],
[57, "narrator", "The geniuses? A fourth famine. Seriously."],
[58, "narrator", "[excited] But then, the humans finally break through! Writing, gunpowder AND the steam engine, all at once!"],
[59, "narrator", "Twenty years of nothing... then three discoveries in a single year."],
[60, "narrator", "Factories, cannons, smoke everywhere. Could this be the comeback?"],
[61, "narrator", "Over two thousand humans now... against three hundred geniuses and more than a thousand robots."],
[62, "narrator", "Year ninety. Ten years left. Look at military power: the geniuses are more than ten times stronger."],
[63, "narrator", "But the humans have numbers. And in a war, numbers can do crazy things."],
[64, "narrator", "Both sides are getting ready. Robot factories on one side... musket drills on the other."],
[65, "narrator", "And a golden age for the geniuses, right on time."],
[66, "narrator", "When the countdown hits zero: three hundred eighty-five human soldiers..."],
[67, "narrator", "against fifty-nine genius soldiers and ninety-six combat robots."],
[68, "narrator", "[whispers] This is it. The barrier is about to fall."],
[69, "narrator", "[shouting] Year one hundred! The barrier is gone!"],
[70, "narrator", "And the geniuses attack first!"],
[71, "narrator", "Battle one: plasma robots against musket lines. The geniuses are outnumbered more than two to one."],
[72, "narrator", "But plasma goes straight through wooden shields. Three hundred and seventy humans fall."],
[73, "narrator", "The humans pull back and draft more men."],
[74, "narrator", "[excited] And the geniuses? They reprogram their worker robots into soldiers. Over three hundred of them, in a single night!"],
[75, "narrator", "Battle two: over five hundred troops against a hundred and fifty defenders."],
[76, "narrator", "The front line moves deep into human territory."],
[77, "narrator", "[dramatic] Final battle. The human capital."],
[78, "narrator", "Eight hundred and forty-eight units against a hundred and thirteen. The last humans fight street by street..."],
[79, "narrator", "but it's not enough."],
[80, "narrator", "[dramatic] The capital has fallen."],
[81, "narrator", "The winners: the geniuses. Two people became nine hundred, plus nearly two thousand robots. And the surviving humans? Citizens of the genius republic now."],
[82, "narrator", "Numbers won the first forty years. Science won the rest. Who would you bet on?"]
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
