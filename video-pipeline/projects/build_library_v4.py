"""Builds VGV_Content_Library_v4.md. Part A is one skeleton filled per trade so all 8 stay in sync."""
A_TEMPLATE = '''### A{n}. {title}
**Environment:** {env}
**Frame 1:** white "{tag}" tag plus hook text, top third. {action} No breath.
**Trial text hooks:**
- 🔴 Warning: "{h_warn}"
- 🟢 Result: "{h_res}"
- 🟡 Curiosity: "{h_cur}"

**Spoken hook (pick one, shoot all three):**
1. Contrarian: "You didn't lose that {job} to a cheaper {trade}. You lost it at a kitchen table you weren't even sitting at."
2. Question: "{q_hook}"
3. Warning: "{trade_cap}s: if your estimate ends with 'I'll send you a quote', you already lost the {job}."

**Script:**
"[HOOK]

Picture it. {scene}

You didn't lose that on price. You lost it because you showed up as a stranger, and a stranger only has one thing to compare: the number. {ignorance}

Two fixes. The second one is the one that closes, so stay for it.

Fix one. The second somebody books, they get a two-minute video from you, automatically. Who you are, what happens at the {visit}, {prep}. Then the three mistakes people make hiring {a_trade}: {m1}, {m2}, and {m3}. Now every other quote gets graded against your standard before you even pull up.

But that only gets you in the door.

Fix two. Before you leave, pull out your phone and record sixty seconds. '{walk}' Text it with the quote and an itemized PDF. Now when the person who wasn't home asks 'why are they more?', you're the one answering. Not your price.

You're already paying for these leads. Closing more of the estimates you already ran is the cheapest growth there is. Same ad spend, {result}.

Comment 'CLOSE' and I'll send you both video scripts, word for word."

**On-screen:** "Fix #1" and "Fix #2" cards, the three mistakes as a list that builds, "CLOSE" on the last line. Cut within half a second of "word for word".
'''
TRADES = [
 dict(title="Painters (template, done)", tag="PAINTERS", trade="painter", trade_cap="Painter", a_trade="a painter", job="job",
      env="beside a crisp cut-in line or a finished exterior. A taped-off room makes a strong second shot.",
      action="Start mid-motion: pull a strip of tape off a finished line on your first word.",
      h_warn="YOUR QUOTE IS LOSING AT THE KITCHEN TABLE", h_res="SAME AD SPEND. WAY MORE PAINT JOBS.", h_cur="WHY DID THE $4,200 PAINTER BEAT YOUR $6,800?",
      q_hook="Why does the homeowner pick the $4,200 painter when you know he's skipping the prep?",
      scene="It's 8pm. The husband has three painting quotes open on his phone. His wife asks, 'why is this one two grand more?' He shrugs and says, 'I don't know, they all said two coats.' That's the whole conversation. Cheapest one wins.",
      ignorance="Nobody at that table knows why your prep, your paint or your crew is worth more.",
      visit="walkthrough", prep="how to prep the rooms, and to have both decision-makers home",
      m1="the cheapest bid usually means skipped prep", m2="no written scope means change-order surprises", m3="nobody asked for proof of insurance",
      walk="Here's the two coats I'd put on this south wall and why. Here's the trim that's included. Here's exactly what's in your price.",
      result="way more jobs"),
 dict(title="Auto detailers", tag="DETAILERS", trade="detailer", trade_cap="Detailer", a_trade="a detailer", job="car",
      env="beside a freshly detailed, glossy car in a driveway or shop bay. A half-corrected panel, swirls showing on one side, makes a strong second shot.",
      action="Start mid-motion: wipe a 50/50 line across the hood on your first word.",
      h_warn="THEY THINK YOUR CERAMIC IS A $99 SPRAY WAX", h_res="MORE REVENUE PER CAR. SAME AD SPEND.", h_cur="WHY DO THEY THINK EVERY CERAMIC COAT IS THE SAME?",
      q_hook="Why does the customer think your $1,400 ceramic and the $300 driveway special are the same thing?",
      scene="A guy messages four detailers the same line: 'how much for a ceramic coat?' Four numbers come back. He screenshots them, sends them to his buddy and says, 'this one's 300, that one's 1,400, same thing right?' His buddy says, 'yeah, go with the 300.'",
      ignorance="To him a ceramic coat is a ceramic coat. He has no idea your correction step exists.",
      visit="appointment", prep="how to prep the vehicle, and what to pull out of it",
      m1="chasing the cheapest 'ceramic' that's really a spray sealant", m2="never asking about paint correction", m3="no before-and-after documentation",
      walk="Here's the swirls we corrected on this panel. Here's the coating that went on and why it lasts. Here's exactly what's included.",
      result="way more revenue per car"),
 dict(title="Epoxy / concrete coatings", tag="EPOXY CONTRACTORS", trade="epoxy guy", trade_cap="Epoxy contractor", a_trade="an epoxy company", job="floor",
      env="a garage with a finished flake floor. Ideally split the shot: bare cracked slab on one side, coated floor on the other.",
      action="Start mid-motion: step from the bare slab onto the finished floor on your first word.",
      h_warn="YOU'RE LOSING FLOORS TO A $200 BIG-BOX KIT", h_res="SAME AD SPEND. WAY MORE FLOORS.", h_cur="WHO ACTUALLY PICKED THE QUOTE? THE SPOUSE WHO WASN'T HOME.",
      q_hook="Why does a homeowner pick the one-day roll-on that peels in a year over your polyaspartic system?",
      scene="You measured the garage on Tuesday. Thursday night the husband forwards three quotes to his wife with one line: 'which one?' She wasn't home for any of them. She texts back, 'the cheap one, it's just a garage floor.'",
      ignorance="She doesn't know the difference between a real polyaspartic system and a roll-on kit. Nobody told her.",
      visit="visit", prep="to clear what they can off the floor, and to have both decision-makers home",
      m1="taking the cheapest quote that's a single-layer big-box kit", m2="never asking about the grind and prep", m3="no warranty in writing",
      walk="Here's the crack we'll repair first. Here's the flake system I'd put down and the topcoat over it. Here's everything in your price.",
      result="way more floors"),
 dict(title="HVAC", tag="HVAC OWNERS", trade="HVAC company", trade_cap="HVAC owner", a_trade="an HVAC company", job="install",
      env="next to an outdoor condenser, or in a utility room by a furnace. A service van in the background helps.",
      action="Start mid-motion: slap the top of the condenser on your first word.",
      h_warn="A $12K SYSTEM JUST GOT PICKED ON PRICE ALONE", h_res="SAME AD SPEND. WAY MORE INSTALLS.", h_cur="WHY DID THE BUILDER-GRADE UNIT BEAT YOUR QUOTE?",
      q_hook="Why does a $12,000 system get picked the same way people pick a toaster?",
      scene="The AC died in July. Three companies came out in two days. Friday night the wife asks, 'which one are we going with?' He says, 'this one's two grand less and they're all 3-ton units.' Done. Nobody mentioned the load calc.",
      ignorance="He doesn't know a two-stage from a builder-grade single, or why install quality decides the next fifteen years.",
      visit="visit", prep="where to find the current system info, and to have both decision-makers home",
      m1="buying on price and getting a builder-grade unit that costs more to run", m2="skipping the load calc so the system is mis-sized", m3="no labor warranty",
      walk="Here's why I'm sizing it this way for your square footage. Here's the difference on your power bill. Here's what's in the price, labor warranty included.",
      result="way more installs"),
 dict(title="Electricians", tag="ELECTRICIANS", trade="electrician", trade_cap="Electrician", a_trade="an electrician", job="panel job",
      env="in front of an open electrical panel in a garage or basement, tool belt in frame. Stay clear of live parts.",
      action="Start mid-motion: close the panel door on your first word.",
      h_warn="YOU'RE LOSING PANEL JOBS TO A GUY WITH NO PERMIT", h_res="SAME AD SPEND. WAY MORE JOBS.", h_cur="WHY DID THE UNPERMITTED GUY WIN?",
      q_hook="Why is a homeowner picking the guy with no permit to rewire the box that can burn the house down?",
      scene="Two quotes for a panel upgrade. One is 2,800, permitted and inspected. One is 1,400, cash. The husband reads them out loud and his wife says, 'it's the same panel, isn't it?' And he says, 'yeah, basically.'",
      ignorance="Neither of them knows what a failed inspection or a denied insurance claim costs.",
      visit="visit", prep="where their panel is, and to have both decision-makers home",
      m1="going cheapest and getting unpermitted work that fails inspection or an insurance claim", m2="never checking the license", m3="no clear written scope",
      walk="Here's your panel. Here's why it needs the upgrade. Here's what's included, permit and inspection and all.",
      result="way more jobs"),
 dict(title="General contractors / remodelers", tag="REMODELERS", trade="contractor", trade_cap="Remodeler", a_trade="a contractor", job="remodel",
      env="inside a mid-remodel kitchen or bath: open studs, tools, plans on a counter.",
      action="Start mid-motion: drop the plans on the counter on your first word.",
      h_warn="A BID MISSING HALF THE SCOPE JUST BEAT YOURS", h_res="SAME AD SPEND. WAY MORE PROJECTS.", h_cur="WHY DID THE LOWEST BID WIN A $60K KITCHEN?",
      q_hook="Why does a bid that's missing half the scope keep beating yours?",
      scene="Three bids for the kitchen. 48, 61 and 74 thousand. The wife asks, 'why would we pay 26 grand more?' He flips through the pages and says, 'I honestly can't tell what's different.' So the 48 wins. The change orders start in week two.",
      ignorance="They can't see that the low bid left out half the scope. On paper it's just three numbers.",
      visit="consultation", prep="to gather inspiration photos and must-haves, and to have both decision-makers there",
      m1="picking the cheapest bid that's missing half the scope and turns into change orders", m2="never checking license and insurance", m3="no written timeline",
      walk="Here's the wall we'd take down and why. Here's what's included at this price. Here's how we'd phase it so you keep a working kitchen.",
      result="way more projects"),
 dict(title="Roofers", tag="ROOFERS", trade="roofer", trade_cap="Roofer", a_trade="a roofer", job="roof",
      env="in front of a house with a ladder against the roofline, or a tear-off in progress with a dumpster. Shoot from the ground, never on the roof.",
      action="Start mid-motion: point up at the roofline on your first word.",
      h_warn="YOU'RE LOSING ROOFS TO A LAYOVER THAT VOIDS THE WARRANTY", h_res="SAME AD SPEND. WAY MORE ROOFS.", h_cur="WHY DID THEY PICK THE ROOFER WHO VOIDS THEIR WARRANTY?",
      q_hook="Why do homeowners keep picking the roofer whose quote voids their warranty?",
      scene="Three roofers were up there this week. Saturday morning the husband lays the quotes on the counter. 14, 17 and 21 thousand. His wife asks, 'what's the difference?' He says, 'they're all architectural shingles.' The 14 wins. It's a layover.",
      ignorance="She has no idea one of those is a full tear-off with new underlayment and one is shingles nailed over a problem.",
      visit="inspection", prep="to pull the insurance info if it's a claim, and to have both decision-makers home",
      m1="chasing the cheapest bid that's a layover instead of a tear-off", m2="never verifying the license and manufacturer certification", m3="no written warranty",
      walk="Here's the damage I found, I'm showing you the photos. Here's the system I'd install and why. Here's exactly what's in your price, warranty included.",
      result="way more roofs"),
 dict(title="Fence companies", tag="FENCE COMPANIES", trade="fence company", trade_cap="Fence company owner", a_trade="a fence company", job="fence",
      env="walking along a new fence line in a backyard, gate in frame.",
      action="Start mid-motion: swing the gate open on your first word.",
      h_warn="YOUR FENCE QUOTE IS LOSING AT THE KITCHEN TABLE", h_res="SAME AD SPEND. WAY MORE FENCES.", h_cur="WHY DID THE 18-INCH POST GUY WIN?",
      q_hook="Why does the homeowner pick the fence that's going to lean in two winters?",
      scene="Three fence quotes on the fridge. The wife asks, 'why is this one 1,800 more?' He says, 'no idea, they're all six-foot cedar.' Nobody at that table knows one of them is setting posts 18 inches deep.",
      ignorance="To them it's the same fence at three prices.",
      visit="visit", prep="to know the property line and check the HOA rules, and to have both decision-makers home",
      m1="picking the cheapest quote that skips proper post depth", m2="never checking permits and property lines", m3="no written warranty",
      walk="Here's where the gate goes and why. Here's the material I'd use if you've got a dog. Here's exactly what's in your price.",
      result="way more fences"),
]
part_a = "\n".join(A_TEMPLATE.format(n=i + 1, **t) for i, t in enumerate(TRADES))
doc = open("library_v4_head.md").read() + "\n" + part_a + "\n" + open("library_v4_tail.md").read()
assert "—" not in doc, "no em-dashes"
open("VGV_Content_Library_v4.md", "w").write(doc); print(len(doc.split()), "words")
