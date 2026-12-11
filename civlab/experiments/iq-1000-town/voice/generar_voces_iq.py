# -*- coding: utf-8 -*-
"""
IQ 1000 TOWN (SHORT) - Generador de la voz del narrador con ElevenLabs (se ejecuta en TU ordenador).
La clave se lee de la variable ELEVENLABS_API_KEY que pide GENERAR_VOCES_GENIUSES.bat. No la escribas en este archivo.
Crea la carpeta "voces_iq_v1" con 001.mp3, 002.mp3... Si se corta, vuelve a ejecutarlo: sigue donde lo dejo.
Para repetir una frase concreta: borra su mp3 y vuelve a ejecutarlo.
"""
import os, sys, json, time, builtins
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "voces_iq_v1"); os.makedirs(OUT, exist_ok=True)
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
[1, "narrator", "[excited] In this town, everyone has an IQ of one thousand."],
[2, "narrator", "They built the entire city in a single weekend."],
[3, "narrator", "Traffic jams? Solved. With flying cars."],
[4, "narrator", "Every disease? Cured before breakfast."],
[5, "narrator", "Even the kids do rocket science for fun."],
[6, "narrator", "Life was perfect..."],
[7, "narrator", "[ominous] until the sky turned red."],
[8, "narrator", "A meteor the size of a mountain, heading straight for them."],
[9, "narrator", "Ninety seconds to impact."],
[10, "narrator", "Normal people would panic."],
[11, "narrator", "They held a meeting... that lasted four seconds."],
[12, "narrator", "Then everyone grabbed a screwdriver."],
[13, "narrator", "In one minute, they built a rocket out of microwaves and garden hoses."],
[14, "narrator", "[whispers] Three... two... one..."],
[15, "narrator", "[shouting] Direct hit!"],
[16, "narrator", "[excited] The meteor turned into the biggest fireworks show in history."],
[17, "narrator", "Now they're working on the hardest problem of all: getting their kids to clean their rooms."]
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
