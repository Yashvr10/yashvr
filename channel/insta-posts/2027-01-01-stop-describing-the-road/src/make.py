# Daily carousel 1 Jan: stop complaining (your own complaining; video 02 covered complainers around you).
# Marcus Aurelius, Meditations 8.50 ("A cucumber is bitter. Throw it away. There are briars in the road. Turn aside from them.")
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','..'))
import carousel_lib as C
H=os.path.dirname(__file__); OUT=os.path.join(H,'..')
SLIDES=[
"""Listen to yourself for one day.

The traffic. The weather. Your boss. The economy. The people who don't text back. The gym being busy.

Count the complaints.

Most people never do. Because the number would scare them.""",
"""Marcus Aurelius ran an empire through war and plague. His advice on problems fit in one line:

"A cucumber is bitter? Throw it away. There are briars in the road? Turn aside."

That's it.

No speech about how unfair cucumbers are.""",
"""Complaining feels like doing something.

It isn't.

It's rehearsing the problem out loud. Over and over. Until you know it better than the solution.

You're not venting. You're training your brain to look for what's wrong.""",
"""What kills me about people who complain all day:

They have the energy to describe the problem in perfect detail.

Who caused it. How unfair it is. How long it's been going on.

And nothing left to fix it.

The complaint became the hobby.""",
"""Here's the Stoic filter.

Can you change it? Then stop talking and change it.

Can't you change it? Then stop talking and accept it.

Either way, complaining isn't on the list.

It's the one option that changes nothing, and still costs you your peace.""",
"""So try this for the first week of the year.

Every time you catch a complaint, stop mid-sentence.

Replace it with one of two words: "change" or "accept".

Then act on it.

You'll be surprised how quiet your head gets.""",
"""The world won't run out of bitter cucumbers.

The road won't run out of briars.

So stop describing the road.
Start walking it."""]
C.N=1+len(SLIDES)
for i,t in enumerate(SLIDES,2): C.text_slide(i,t).save(os.path.join(OUT,f'{i:02d}.jpg'),quality=93)
