"""The last door. No drama, sample or audition goes to the owner unless this prints PASS. It copies the video to its final name only then.
python3 saga/gate.py EP_DIR RENDER_DIR FINAL.mp4
RENDER_DIR: video.mp4 + times.json. EP_DIR/checks.json: {name: {"pass": true, "by": who (never the maker), "evidence": file or numbers, "sha": first 12 of the sha256 of the video it was done on}}."""
import sys, os, json, hashlib, shutil, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from make import COL
NEED = {'voice_age': 'blind: does each voice sound the age of the role?', 'voice_same': 'same person from the first line to the last', 'voice_real': 'blind: natural, with feeling', 'words': 'no lost or extra word',
        'script_jury': 'against a real hit', 'final_exam': 'fresh agent, real frames', 'thumbnail': 'hook, next to real hits'}
ON_VIDEO = ('voice_age', 'voice_same', 'voice_real', 'words', 'final_exam')   # these must have been done on exactly this video


def main():
    ep, rd, final = sys.argv[1:4]; v = f'{rd}/video.mp4'; T = json.load(open(f'{rd}/times.json')); bad = []
    sha = hashlib.sha256(open(v, 'rb').read()).hexdigest()[:12]; cap = cv2.VideoCapture(v); H = cap.get(4); none, small, light = [], [], []
    for l in T:
        cap.set(cv2.CAP_PROP_POS_MSEC, 1000 * (l['at'] + min(.45, (l['end'] - l['at']) / 2))); ok, f = cap.read()
        if not ok: none.append(l['i']); continue
        b = f[int(H * .80):int(H * .97)].astype(int); m = (abs(b - np.array(COL[l['who']])[::-1]).max(2) < 45); rows = np.where(m.sum(1) > 6)[0]; light.append(f[:int(H * .8)].mean())
        if m.sum() < 900: none.append(l['i'])
        elif (rows[-1] - rows[0]) / H < .062: small.append(l['i'])
    if none: bad.append(f'no subtitle on {len(none)} of {len(T)} spoken lines: {none[:12]}')
    if len(small) > .15 * len(T): bad.append(f'subtitles too small for older viewers on {len(small)} lines')
    if np.mean(light) < 88: bad.append(f'too dark: {np.mean(light):.0f}, needs 88')
    C = json.load(open(f'{ep}/checks.json')) if os.path.exists(f'{ep}/checks.json') else {}
    for k, why in NEED.items():
        c = C.get(k)
        if not c: bad.append(f'{k}: never done ({why})')
        elif not c.get('pass'): bad.append(f'{k}: failed ({c.get("evidence")})')
        elif k in ON_VIDEO and c.get('sha') != sha: bad.append(f'{k}: done on another version of the video')
    print('video', sha, '| brightness %.0f' % np.mean(light), '| lines with subtitle', len(T) - len(none), 'of', len(T))
    if bad: print('FAIL: do not send'); [print(' -', x) for x in bad]; sys.exit(1)
    shutil.copy(v, final); print('PASS', final)


if __name__ == '__main__': main()
