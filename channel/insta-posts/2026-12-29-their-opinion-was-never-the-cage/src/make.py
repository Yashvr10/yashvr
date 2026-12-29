# Daily carousel 29 Dec (replaces the video-30 tie-in: owner wants topics different from the YT videos).
# Topic: caring what people think. Stoic angle. Slide 1 = the owner's own image, edited (sent separately).
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','..'))
import carousel_lib as C
H=os.path.dirname(__file__); OUT=os.path.join(H,'..')
SLIDES=[
"""Marcus Aurelius ruled the most powerful empire on earth. And he still wrote this to himself:

"We all love ourselves more than other people, but care more about their opinion than our own."

Two thousand years later, nothing has changed.

You still check who viewed your story. You still rewrite a text five times. You still don't post the thing, start the thing, say the thing.

Because of what they might think.""",
"""Here's what nobody tells you.

They're not thinking about you.

Researchers once made students walk into a room wearing an embarrassing T-shirt. The students guessed half the room noticed.

Fewer than a quarter did.

Everyone is too busy worrying about what you think of them.""",
"""So look at what you're actually doing.

You're shrinking your whole life for an audience that isn't watching.

You're not living. You're performing.

For people who won't remember your name in ten years.""",
"""What kills me about people who live for approval:

They have the ideas. The talent. The fire.

But every decision goes through a committee in their head. Parents. Friends. The ex. Strangers online.

And the committee always votes for safe.

So they die with their best life still waiting for permission.""",
"""The Stoics had a simple test.

Is it in your control, or not?

Your effort. Your words. Your character. Yours.

What people say about it. Not yours.

Epictetus put it bluntly: "If you want to improve, be content to be thought foolish and stupid."

Not as a punishment. As the price of growth.""",
"""So start paying it.

Post the thing. Wear the thing. Say no without writing an essay about why.

Be the beginner who looks stupid for a while.

The embarrassment lasts a week.
The regret of never trying lasts a lifetime.""",
"""One day you'll realise the people you were so afraid of were never really watching.

They were busy being afraid of you.

Their opinion was never the cage.
Your need for it was."""]
C.N=1+len(SLIDES)
for i,t in enumerate(SLIDES,2): C.text_slide(i,t).save(os.path.join(OUT,f'{i:02d}.jpg'),quality=93)
