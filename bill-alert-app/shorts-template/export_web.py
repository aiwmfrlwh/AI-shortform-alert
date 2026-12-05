"""완성된 쇼츠를 웹앱에 싣는다 (GitHub Pages 배포 때 자동 실행).

    python3 export_web.py

- `data/<id>.json` 중 `bill_meta.bill_no`가 있고 영상이 `../shorts/`에 있는 것만 싣는다.
- 영상 찾기: `<id>_쇼츠.mp4`, 아니면 파일 이름(`_쇼츠.mp4` 앞)이 `hook.bill_name`의 앞부분과 같은 것.
- 결과: `../web/data/shorts.json`, `../web/media/auto/<id>.mp4`, 표지 `../web/media/auto/<id>.jpg`(ffmpeg가 있을 때만).
- 웹앱은 `shorts.json`을 읽어 홈 대표 법안 목록(`BILLS`)에 없는 의안만 덧붙인다.
"""
import glob, json, os, re, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SHORTS = os.path.join(HERE, '..', 'shorts')
WEB = os.path.join(HERE, '..', 'web')
OUT_JSON = os.path.join(WEB, 'data', 'shorts.json')
OUT_MEDIA = os.path.join(WEB, 'media', 'auto')

norm = lambda s: re.sub(r'\s+', '', str(s or ''))
plain = lambda s: str(s or '').replace('**', '').strip()
nonempty = lambda xs: [plain(x) for x in (xs or []) if plain(x)]


def find_video(d):
    exact = os.path.join(SHORTS, f"{d['id']}_쇼츠.mp4")
    if os.path.exists(exact):
        return exact
    name = norm(d['hook']['bill_name'])
    hits = [p for p in glob.glob(os.path.join(SHORTS, '*_쇼츠.mp4'))
            if name.startswith(norm(os.path.basename(p)[:-len('_쇼츠.mp4')]))]
    return max(hits, key=len) if hits else None  # 여러 개면 가장 긴 이름


def entry(d):
    meta, what, st = d.get('bill_meta') or {}, d['what'], d['status']
    pro, con = d.get('pro') or {}, d.get('con') or {}
    analysis = '조문 분석' in (pro.get('who') or '')
    summary = [re.sub(r'(?<![.?!])$', '.', ' '.join(nonempty(what['summary_lines'])))]
    summary += [f"{plain(c.get('label'))}: {', '.join(nonempty(c.get('lines')))}" for c in what.get('cards') or []]
    pros = [', '.join(nonempty([c.get('value'), c.get('note')])) + (f" ({plain(c['label'])})" if plain(c.get('label')) else '')
            for c in pro.get('cards') or []]
    cons = [f"{plain(c.get('title'))}: {' '.join(nonempty(c.get('lines')))}" for c in con.get('cards') or []]
    if pros and not analysis:  # 기사 모드는 주체를 칸 제목 대신 첫 줄에 밝힌다
        pros.insert(0, f"{' '.join(nonempty(pro.get('quote_lines')))} ({plain(pro.get('who'))})")
        cons.insert(0, f"{' '.join(nonempty(con.get('quote_lines')))} ({plain(con.get('who'))})")
    if con.get('note'):
        cons.append(plain(con['note']))
    e = {
        'id': d['id'], 'bill_no': str(meta['bill_no']), 'cat': d['category'], 'short': plain(d['hook']['bill_name']),
        'title': meta.get('official_name') or plain(d['hook']['bill_name']),
        'cur': st['stage'], 'tag': st['chip'], 'status': plain(d['hook']['status']), 'date': d['as_of'],
        'subs': [plain(x) for x in (st.get('details') or [''] * 6)],
        'summary': summary, 'pro': pros, 'con': cons,
        'sources': [[s['outlet'], s.get('url', '')] for s in d['sources']],
        'video': f"media/auto/{d['id']}.mp4",
    }
    if meta.get('proposer'):
        e['proposer'], e['proposeDate'] = meta['proposer'], meta.get('proposed_date', '')
    if analysis:
        e['proLabel'], e['conLabel'] = plain(pro['who']), plain(con['who'])
        e['sideNote'] = '이 법안을 다룬 기사가 아직 없어, 법안 조문으로 예상한 효과와 우려를 정리했어요.'
    return e


def main():
    os.makedirs(OUT_MEDIA, exist_ok=True)
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    has_ffmpeg = shutil.which('ffmpeg') is not None
    out = []
    for f in sorted(glob.glob(os.path.join(HERE, 'data', '*.json'))):
        d = json.load(open(f, encoding='utf-8'))
        if not (d.get('bill_meta') or {}).get('bill_no'):
            print(f'건너뜀 {d.get("id")}: bill_meta.bill_no 없음')
            continue
        video = find_video(d)
        if not video:
            print(f'건너뜀 {d["id"]}: 영상 없음')
            continue
        e = entry(d)
        shutil.copyfile(video, os.path.join(OUT_MEDIA, f"{d['id']}.mp4"))
        poster = os.path.join(OUT_MEDIA, f"{d['id']}.jpg")
        if has_ffmpeg and subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '3', '-i', video, '-frames:v', '1',
                                          '-vf', 'scale=360:640', poster]).returncode == 0:
            e['poster'] = f"media/auto/{d['id']}.jpg"
        out.append(e)
        print(f'실음 {d["id"]}: {os.path.basename(video)}')
    with open(OUT_JSON, 'w', encoding='utf-8') as fp:
        json.dump(out, fp, ensure_ascii=False, indent=1)
    print(f'{OUT_JSON}: {len(out)}건')


if __name__ == '__main__':
    main()
