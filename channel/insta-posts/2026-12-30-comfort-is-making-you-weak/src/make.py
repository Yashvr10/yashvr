# Daily carousel 30 Dec: comfort makes you fragile; Stoic voluntary discomfort.
# Seneca, Letters 18 ("Is this the condition that I feared?"); Cato the Younger's training (Plutarch, Life of Cato).
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','..'))
import carousel_lib as C
H=os.path.dirname(__file__); OUT=os.path.join(H,'..')
SLIDES=[
"""Your life is more comfortable than any king's in history.

Hot water on demand. Food delivered to your door. Every song, film and person in your pocket.

And yet you've never felt weaker.

A cold room ruins your mood. A slow reply ruins your day. One bad comment ruins your week.""",
"""Here's why.

Comfort doesn't make you happy. It makes you fragile.

Every discomfort you avoid lowers the bar for what you can handle.

Until the smallest inconvenience feels like a crisis.""",
"""Seneca was one of the richest men in Rome. And he gave a friend strange advice.

Set aside a few days. Eat the cheapest food. Wear the roughest clothes.

Then ask yourself: "Is this the condition that I feared?"

Not to punish yourself. To find out that the comfort you're afraid of losing was never what held you up.""",
"""What kills me about comfortable people:

They want a strong body without the burn. A sharp mind without the boredom. A big life without the risk.

They want the result, minus the one thing that creates it.

Discomfort isn't the obstacle in the way.
It is the way.""",
"""Cato the Younger trained himself on purpose.

He walked bareheaded through heat and rain. He travelled on foot while others rode.

Not because he had to.

Because he knew the day would come when he'd have to.

And he wanted that day to feel familiar.""",
"""So choose your discomfort before life chooses it for you.

Take the cold shower. Leave the phone in another room. Walk instead of driving. Sit in silence for ten minutes. Do the hard thing first.

Small doses. Every day.

You're not torturing yourself. You're raising the floor.""",
"""Life will hit you either way.

The only question is whether it finds you soft, or ready.

Comfort is a slow thief.
Discomfort is a quiet teacher."""]
C.N=1+len(SLIDES)
for i,t in enumerate(SLIDES,2): C.text_slide(i,t).save(os.path.join(OUT,f'{i:02d}.jpg'),quality=93)
