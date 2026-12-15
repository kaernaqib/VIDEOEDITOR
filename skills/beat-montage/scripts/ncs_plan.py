"""Retime reel plan (0.5 s grid) to a song's BPM, cut the song so its drop lands on a chosen video moment.
usage: ncs_plan.py in_plan.json song.mp3 BPM DROP_SONG_S DROP_VIDEO_S out_dir"""
import json, sys, subprocess, os
src, song, bpm, drop_s, drop_v, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
f = (60.0 / bpm) / 0.5                       # one 0.5 s grid step -> one song beat
P = json.load(open(src)); os.makedirs(out, exist_ok=True)
for sh in P["shots"]:
    sh["d"] = round(sh["d"] * f, 4)
for t in P["texts"]:
    t["t0"] = round(t["t0"] * f, 3); t["t1"] = round(t["t1"] * f, 3)
tot = sum(sh["d"] for sh in P["shots"])
start = drop_s - drop_v * f
assert start >= 0, f"song start negative: {start}"
P["music"] = f"{out}/music.wav"; P["music_vol"] = 1.0
P["out"] = f"{out}/" + os.path.basename(P["out"])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-t", f"{tot:.3f}", "-i", song,
                "-af", f"afade=t=in:d=0.25,afade=t=out:st={tot-1.5:.3f}:d=1.5", "-ar", "48000", "-ac", "2", P["music"]], check=True)
json.dump(P, open(f"{out}/plan.json", "w"), ensure_ascii=False, indent=1)
print(os.path.basename(out), "factor", round(f, 4), "dur", round(tot, 2), "song start", round(start, 2))
