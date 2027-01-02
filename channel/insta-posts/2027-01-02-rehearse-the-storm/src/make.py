# Daily carousel 2 Jan: premeditatio malorum, rehearsing the worst so it can't break you.
# Seneca, Letters 91: the city of Lugdunum (Lyon) burned down in a single night; he writes to his grieving friend Liberalis:
# "Nothing ought to be unexpected by us." (Gummere translation, 91.4)
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','..'))
import carousel_lib as C
H=os.path.dirname(__file__); OUT=os.path.join(H,'..')
SLIDES=[
"""Around 2,000 years ago, a whole Roman city burned down in a single night.

Lyon. Gone by morning.

Seneca's friend Liberalis was from there. He was devastated.

Seneca wrote him a letter. It wasn't what he expected.""",
"""Seneca didn't tell him everything happens for a reason.

He told him this:

"Nothing ought to be unexpected by us."

Not as a cold line.
As a way to never be broken the same way twice.""",
"""The Stoics had a practice for it. Premeditatio malorum.

Every morning, they'd picture what could go wrong that day.

The plan that fails. The friend who lets you down. The loss you don't see coming.

Not to be scared.
To be ready.""",
"""What kills me about people who refuse to think about the worst:

They call it staying positive.

Then life does what life does, and they're not just hurt.

They're shocked. Lost. Asking "why me?"

The pain was never the worst part. The surprise was.""",
"""Rehearsing the storm changes how it hits.

When you've already walked through it in your head, it isn't a monster anymore.

It's something you've met.

You still feel it. But it doesn't knock you off your feet.""",
"""Try it tomorrow morning. Two minutes.

Ask: what could go wrong today?

Picture it happening. Then picture yourself handling it. Calm. Clear. Still standing.

Then go and live the day.

Most of it won't happen. And you'll be grateful for what does go right.""",
"""You can't stop the storm from coming.

But you can decide it won't be a surprise.

Expect the storm.
Then become the one it can't move."""]
C.N=1+len(SLIDES)
for i,t in enumerate(SLIDES,2): C.text_slide(i,t).save(os.path.join(OUT,f'{i:02d}.jpg'),quality=93)
