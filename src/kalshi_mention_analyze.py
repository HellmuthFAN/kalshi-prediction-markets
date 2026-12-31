import json, numpy as np, collections, bisect
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from utils.paths import work_path
from utils.speech import speech_start

words = json.load(open(work_path("kalshi_mention_raw.json")))
by_ev = collections.defaultdict(list)
for w in words: by_ev[w['event']].append(w)

def price_at(seq, q):
    ts = [p[0] for p in seq]
    i = bisect.bisect_right(ts, q) - 1
    return seq[i][1] if i >= 0 else None

points = []; nojump = 0; cov_drop = 0; contrib_events = set()
for ev, ws in by_ev.items():
    t = speech_start(ws)
    if t is None: nojump += 1; continue
    q = t - 600                                   # 10 min before the speech
    for w in ws:
        seq = w['seq']
        if not seq: continue
        if seq[0][0] > q: cov_drop += 1; continue  # market opened after t-10min
        px = price_at(seq, q)
        if px is None or not (0.0 < px < 1.0): continue
        points.append((px, w['win'], ev, w['vol'])); contrib_events.add(ev)

print(f"events: {len(by_ev)} | anchorable: {len(by_ev)-nojump} | contributing: {len(contrib_events)}")
print(f"word-points: {len(points)} | dropped (opened after t-10min): {cov_drop} | events with no speech start: {nojump}")

p = np.array([x[0] for x in points]); y = np.array([x[1] for x in points])
beta = np.cov(p, y, bias=True)[0,1]/p.var() - 1.0
alpha = (y-p).mean() - beta*p.mean()
cheap = [x for x in points if x[0] < 0.25]; dear = [x for x in points if x[0] > 0.75]
cr = np.mean([x[1]-x[0] for x in cheap]) if cheap else float('nan')
dr = np.mean([x[1]-x[0] for x in dear]) if dear else float('nan')
print(f"\nbias slope b = {beta:+.3f} | alpha {alpha:+.3f} | mean px {p.mean()*100:.0f}c | avg ret {(y-p).mean()*100:+.1f}%")
print(f"cheap<25c {cr*100:+.1f}% (n={len(cheap)}) | dear>75c {dr*100:+.1f}% (n={len(dear)})")

edges = np.linspace(0,1,11); xs, ws_, ns = [], [], []
for lo,hi in zip(edges[:-1], edges[1:]):
    m = (p>=lo)&(p<hi)
    if m.sum() >= 20: xs.append(p[m].mean()); ws_.append(y[m].mean()); ns.append(int(m.sum()))

fig, ax = plt.subplots(figsize=(9.5,8))
ax.plot([0,1],[0,1],'k--',lw=1.5,label='fair (45°)')
ax.plot(xs, ws_, '-o', color='#6a1b9a', lw=2.5, ms=7,
        label=f'actual ({len(points)} words, {len(contrib_events)} speeches)')
for x,w,n in zip(xs,ws_,ns): ax.annotate(str(n),(x,w),textcoords='offset points',xytext=(0,7),fontsize=8,ha='center')
ax.set_title(f"Politician MENTION markets — pre-speech (t-10min) odds vs actual\n"
             f"24h window | bias slope b = {beta:+.3f} | dear>75c ret {dr*100:+.1f}%  (below 45° = overpriced)",weight='bold')
ax.set_xlabel("pre-speech price = implied chance the word is said")
ax.set_ylabel("actual rate the word was said")
ax.set_xlim(0,1); ax.set_ylim(0,1); ax.legend(loc='upper left'); ax.grid(alpha=.3)
out = work_path("kalshi_mention_calibration.png")
fig.tight_layout(); fig.savefig(out, dpi=130); print("\nsaved", out)
