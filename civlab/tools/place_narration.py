"""Places narration clips (001.mp3, 002.mp3...) on the episode timeline.

Usage: python civlab/tools/place_narration.py <experiment folder> <clips folder>
- Reads <experiment>/narration.json  ([{n, t, text}], t = intended start in seconds).
- Copies the clips to <experiment>/voice/NNN.mp3 (trimmed of leading/trailing silence).
- Each clip starts at its intended time, or right after the previous clip if that one runs long
  (0.15 s gap). Writes audio.narrationClips into episode.json and reports every line that slipped
  more than 0.6 s, so camera/texts can be retimed where needed.
"""
import json, os, subprocess, sys

exp, src = sys.argv[1], sys.argv[2]
lines = json.load(open(os.path.join(exp, 'narration.json')))
out = os.path.join(exp, 'voice'); os.makedirs(out, exist_ok=True)

def dur(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True)
    return float(r.stdout.strip())

clips, prev_end, report = [], 0.0, []
for l in lines:
    s = os.path.join(src, '%03d.mp3' % l['n'])
    if not os.path.exists(s): report.append('MISSING %03d' % l['n']); continue
    d = os.path.join(out, '%03d.mp3' % l['n'])
    # trim silence at both ends (keeps natural breaths inside)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', s, '-af',
                    'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,'
                    'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.12,areverse',
                    '-ar', '48000', '-b:a', '160k', d], check=True)
    L = dur(d); t = max(l['t'], prev_end + 0.15)
    if t - l['t'] > 0.6: report.append('%03d slips %.1fs (wanted %.1f, starts %.1f, %.1fs long)' % (l['n'], t - l['t'], l['t'], t, L))
    clips.append({'t': round(t, 2), 'file': 'voice/%03d.mp3' % l['n'], 'n': l['n'], 'len': round(L, 2)})
    prev_end = t + L

ep_path = os.path.join(exp, 'episode.json'); ep = json.load(open(ep_path))
ep.setdefault('audio', {})['narrationClips'] = clips
json.dump(ep, open(ep_path, 'w'), indent=1)
print('%d clips placed, narration ends at %.1fs (episode %.1fs)' % (len(clips), prev_end, ep.get('duration', 0)))
print('\n'.join(report) or 'no slips')
