"""Find the last clean take of each line in the raw clip. Writes out/beats.json: [{id, text, a, b, words:[[w,s,e]..]}]"""
import json, difflib, sys, os
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = [w for s in json.load(open(f"{S}/out/1725.json")) for w in s["w"]]
norm = lambda t: "".join(c for c in t.lower() if c.isalnum())
N = [norm(w[0]) for w in W]
LINES = [
 ("H0", "These two things are what holds back 99% of fencing companies. If I own a fencing company in 2026 going into 2027, this is exactly what I would do."),
 ("H1", "You didn't lose that fence job to another fence company. You lost at the kitchen table that you weren't even sitting at."),
 ("H2", "Why do homeowners pick the fence that's going to be leaning in two winters?"),
 ("H3", "Fence company owners. If your estimate ends with, I'll shoot you over a quote, you already lost that job."),
 ("01", "Picture it, three fence quotes are all in the fridge, the wife asks why is this one $1800 more?"),
 ("02", "He says no idea, they're all six foot cedar."),
 ("03", "Nobody at that table knows that they're setting posts 18 inches deep."),
 ("04", "You didn't lose that on price, you lost because you showed up as a stranger and a stranger only has one thing to compare, the price."),
 ("05", "them it's just all the same fence just three different prices"),
 ("06", "I have two fixes and the second one is one that closes"),
 ("07", "so fix number one the second that someone books they get a two-minute video from you automatically"),
 ("08", "who you are what you do at the visit and what you do before you get there"),
 ("09", "make sure you know the property lines check the HOA rules and have both the decision makers there"),
 ("10", "then go ahead and visually show them the three mistakes that most owners make when picking a fencing company"),
 ("11", "for example picking the cheapest company that doesn't even focus on post depth"),
 ("12", "never checking permits or property lines"),
 ("13", "and the biggest telltale giveaway is they have no warranty"),
 ("14", "now every other quote that comes up gets graded against the standard that you just set before you even show up"),
 ("15", "but that only gets you through the door"),
 ("16", "fix two is where the money is made so before you leave take your phone out and record a 60 second walkthrough"),
 ("17", "for example like here's where the gate goes and why here's the materials I would use if I had a dog and here's exactly what is included in your price"),
 ("18", "and make sure you text this all to them with the quote in an itemized PDF"),
 ("19", "now when the person that wasn't home asks why are they more then you are answering not your price"),
 ("20", "listen you guys already paying for these leads"),
 ("21", "so closing more of the estimates that you already ran is the cheapest growth there is"),
 ("22", "it is literally just the same exact ad spend but way more book jobs"),
 ("23", "comment close and I'll send you both video scripts word for word"),
]
out = []; floor = 0
for lid, text in LINES:
    T = [norm(x) for x in text.split()]; T = [t for t in T if t]; best = (0, None)
    for i in range(len(N)):
        for L in range(max(2, len(T) - 3), len(T) + 4):
            if i + L > len(N): break
            if N[i] != T[0] and N[i + 1] != T[0] if i + 1 < len(N) else True: 
                if difflib.SequenceMatcher(None, N[i:i + 2], T[:2]).ratio() < 0.5: continue
            r = difflib.SequenceMatcher(None, N[i:i + L], T, autojunk=False).ratio()
            if r > best[0] + 1e-9 or (abs(r - best[0]) < 1e-9 and best[1] and i > best[1][0]): best = (r, (i, L))
    # prefer the latest take within 0.03 of the best score
    cands = []
    for i in range(len(N)):
        for L in (best[1][1] - 1, best[1][1], best[1][1] + 1):
            if L < 2 or i + L > len(N): continue
            r = difflib.SequenceMatcher(None, N[i:i + L], T, autojunk=False).ratio()
            if r >= best[0] - 0.03: cands.append((i, L, r))
    i, L, r = max(cands, key=lambda c: (c[0], c[2]))
    ws = W[i:i + L]; out.append({"id": lid, "text": " ".join(w[0] for w in ws), "a": ws[0][1], "b": ws[-1][2], "score": round(r, 2), "words": ws})
    print(f"{lid} {r:.2f} [{ws[0][1]:7.2f}-{ws[-1][2]:7.2f}] {ws[-1][2]-ws[0][1]:5.2f}s  {' '.join(w[0] for w in ws)}")
json.dump(out, open(f"{S}/out/beats.json", "w"), indent=1)
body = sum(b["b"] - b["a"] for b in out if b["id"][0] != "H"); print("body seconds", round(body, 1))
