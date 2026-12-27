import re, sys, json
import balbharati as B, upper
DEV = "०-९"
def norm(s): return re.sub(r"[0-9०-९]+", "#", s)
T = set()
for seed in (5,):
    for c in B.build(seed):
        for it in c["items"]:
            for s in (it["q"], it["h"], it["a"], *it["o"]):
                if re.search(r"[\u0900-\u0963\u0970-\u097f]", s): T.add(norm(s))
T = sorted(T)
if __name__ == "__main__":
    print(len(T), sum(map(len, T)))
    for i, t in enumerate(T): print(i, t)
