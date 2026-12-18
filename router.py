import csv, io
DATA = """id,task,lang,tokens,small_ok,small_conf,large_ok
1,classify,en,300,1,0.95,1
2,classify,en,450,1,0.93,1
3,classify,hi,380,1,0.90,1
4,classify,en,2200,1,0.92,1
5,extract,en,900,1,0.88,1
6,extract,en,1400,1,0.85,1
7,extract,en,3100,0,0.62,1
8,extract,hi,1000,0,0.91,1
9,extract,hi,750,0,0.88,1
10,extract,en,600,1,0.90,1
11,summarise,en,2500,1,0.86,1
12,summarise,en,1800,1,0.80,1
13,summarise,hi,2000,0,0.55,1
14,summarise,en,3500,0,0.60,1
15,reason,en,700,0,0.70,1
16,reason,en,1200,1,0.72,1
17,reason,en,900,0,0.65,0
18,reason,hi,800,0,0.90,1
19,classify,en,250,1,0.90,0
20,classify,en,500,1,0.94,1
21,extract,en,700,1,0.89,1
22,summarise,en,1500,1,0.84,1
23,classify,hi,420,1,0.92,1
24,extract,hi,1100,0,0.93,1
"""
rows = [dict(r) for r in csv.DictReader(io.StringIO(DATA))]
for r in rows:
    for k in ("tokens","small_ok","large_ok"): r[k]=int(r[k])
    r["small_conf"]=float(r["small_conf"])
PS, PL, LS, LL = 0.20/1e6, 3.00/1e6, 0.4, 2.0

def route(task, lang, tokens, conf=None):
    """Pre-answer rule. Needs no confidence. Returns 'small' or 'large'."""
    if task not in ("classify", "extract", "summarise"): return "large"  # reason, or a task never seen
    if lang not in ("en", "hi"): return "large"                # language never seen
    if lang == "hi" and task != "classify": return "large"    # Hindi extract/summarise
    if tokens >= 3000: return "large"                          # very long inputs
    return "small"

def route_conf(r):  # adds the small model's confidence as a safety net
    d = route(r["task"], r["lang"], r["tokens"])
    return "large" if d == "small" and r["small_conf"] < 0.70 else d

def cascade(thr):   # small first, escalate if conf < thr (pays both calls)
    return lambda r: "cascade" if r["small_conf"] < thr else "small"

def evaluate(name, fn):
    ok = cost = lat = 0
    for r in rows:
        d = fn(r)
        if d == "small":   ok += r["small_ok"]; cost += r["tokens"]*PS; lat += LS
        elif d == "large": ok += r["large_ok"]; cost += r["tokens"]*PL; lat += LL
        else:  # small first, then large
            cost += r["tokens"]*(PS+PL); lat += LS+LL; ok += r["large_ok"]
    return name, ok, cost, lat/len(rows)

res = [evaluate("always-small", lambda r:"small"), evaluate("always-large", lambda r:"large"),
       evaluate("rule router (task/lang/tokens)", lambda r: route(r["task"],r["lang"],r["tokens"])),
       evaluate("rule + conf<0.70 override", route_conf)]
for t in (0.7,0.8,0.9): res.append(evaluate(f"cascade conf<{t}", cascade(t)))
large = res[1]
print(f"{'router':34}{'acc':>7}{'vs large':>10}{'cost $':>10}{'saving':>8}{'lat s':>7}")
for n,ok,c,l in res:
    print(f"{n:34}{ok/24:7.1%}{ok/large[1]:10.1%}{c:10.5f}{1-c/large[2]:8.0%}{l:7.2f}")
res2 = evaluate("rule without long-input test", lambda r: "small" if r["id"] in ("7","14") else route(r["task"],r["lang"],r["tokens"]))
print(f"{res2[0]:34}{res2[1]/24:7.1%}{res2[1]/large[1]:10.1%}{res2[2]:10.5f}{1-res2[2]/large[2]:8.0%}{res2[3]:7.2f}")
for a in [("translate","en",500),("classify","de",300),("extract","fr",800)]: assert route(*a)=="large", a
print("rule misroutes:", [(r['id'],r['task'],r['lang']) for r in rows
      if (lambda d:(r['small_ok'] if d=='small' else r['large_ok']))(route(r['task'],r['lang'],r['tokens'])) < r['large_ok']])
