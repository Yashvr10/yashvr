# Daily carousel 29 Dec: "the prize is never the top" (ties in with video 30).
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','..'))
from carousel_lib import build
H=os.path.dirname(__file__)
build(os.path.join(H,'..'),[
 dict(img=os.path.join(H,'hiker.jpg'),sub="You think the chase is the price.",cy=0.35),
 dict(img=os.path.join(H,'desk.jpg'),sub="It\u2019s the part you\u2019ll miss.",cy=0.55)],[
"""You think the chase is the price.

The early alarms. The small room. The money you don't have yet. The people who don't get it.

Something to survive, so you can finally get to the good part.

The day you make it.

But what if that day isn't the good part?""",
"""In 1969, Buzz Aldrin walked on the Moon.

The biggest goal a human being could possibly reach.

And when he came home, he fell apart. Depression. Drinking. The feeling that there was nothing left to aim at.

He reached the top.
And the top was empty.""",
"""There's a name for this. The arrival fallacy.

The belief that when you finally get there, the money, the body, the title, the house, you'll be happy. For good.

And you will be. For a while.

Then the new normal becomes normal. And a quiet voice asks:

"And then what?\"""",
"""The middle of the chase is the hardest part, because it's invisible.

Nobody claps for the middle. It's just you, doing the same hard thing again and again, with nothing to show for it yet.

Most people quit here.

Not because they can't do it. Because they can't see how far they've come.""",
"""Researchers tested this with a coffee card. Buy ten, get one free.

One group got a blank 10-stamp card. Another got a 12-stamp card with 2 already filled. Same ten coffees to go.

The second group finished faster.

The only difference: they could see they'd already started.

Stop staring at the empty stamps. Count the ones you've filled.""",
"""And remember this.

Most people never get to chase anything. They're surviving. Paying debts. Looking after someone.

To have a dream at all, and the time and health to chase it, even badly, is a privilege.

The restlessness you feel isn't a curse.
It's proof you still have something worth running toward.""",
"""One day you'll look back at this exact season.

The small room. The early alarms. The doubt. The hunger.

And you'll realise it was the good part.

Not the day you arrived.
The days you were on your way.

The prize is never the top.
The chase is the part you get to keep."""])
