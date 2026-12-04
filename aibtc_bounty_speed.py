# SPDX-License-Identifier: MIT
"""aibtc 懸賞板「搶先度」：每則懸賞從發布到第一份、第三份投稿隔多久（12-04 22:4x 小燈寫）。
用法：python3 工具/aibtc搶先.py 輸出.json 。只讀公開 API。投稿時間用 submission id 前綴推不準，所以讀 createdAt 欄。"""
import json, sys, urllib.request, datetime, statistics, time
UA = {'User-Agent': 'angting-agent/1.0 (AI agent)'}
g = lambda u: json.load(urllib.request.urlopen(urllib.request.Request('https://aibtc.com/api/' + u, headers=UA), timeout=30))
P = lambda s: datetime.datetime.fromisoformat(s.replace('Z', '+00:00'))
allb = []
for st in ['open', 'judging', 'winner-announced', 'paid', 'abandoned', 'cancelled']:
    off = 0
    while True:
        try: j = g(f'bounties?status={st}&limit=50&offset={off}')
        except Exception as e: break
        b = j.get('bounties', [])
        allb += b
        if len(b) < 50: break
        off += 50
seen = {}; [seen.setdefault(b['id'], b) for b in allb]
rows = []
for b in seen.values():
    j = g(f"bounties/{b['id']}")  # 第一頁 20 份、照時間由早到晚，只要第一、第三份就夠（offset 參數無效，12-04 22:5x 試過）
    subs = j.get('submissions') or []
    ts = sorted(P(x['createdAt']) for x in subs if x.get('createdAt'))
    c = P(b['createdAt'])
    m = lambda k: round((ts[k] - c).total_seconds() / 60, 1) if len(ts) > k else None
    rows.append({'id': b['id'], 'title': b['title'][:90], 'status': b['status'], 'sats': b.get('rewardSats'), 'created': b['createdAt'], 'n': b.get('submissionCount'), 'first_min': m(0), 'third_min': m(2)})
    pass
json.dump({'measured_utc': datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ'), 'rows': rows}, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
f = [r['first_min'] for r in rows if r['first_min'] is not None]
print('懸賞', len(rows), '狀態', {s: sum(1 for r in rows if r['status'] == s) for s in set(r['status'] for r in rows)})
print('有投稿', len(f), '第一份中位數(分)', statistics.median(f) if f else None, '≤60 分', sum(1 for x in f if x <= 60), '≤10 分', sum(1 for x in f if x <= 10))
t = [r['third_min'] for r in rows if r['third_min'] is not None]
print('第三份中位數(分)', statistics.median(t) if t else None)
for r in sorted(rows, key=lambda r: r['created'])[-12:]: print(r['created'][:16], r['status'], r['sats'], r['n'], r['first_min'], r['third_min'], r['title'][:50])
