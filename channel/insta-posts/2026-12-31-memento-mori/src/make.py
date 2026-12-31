# Daily carousel 31 Dec: memento mori. The Roman triumph "remember you are mortal" (as told by Tertullian, named as a story);
# Marcus Aurelius, Meditations 2.11 ("You could leave life right now...", Hays translation).
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','..'))
import carousel_lib as C
H=os.path.dirname(__file__); OUT=os.path.join(H,'..')
SLIDES=[
"""When a Roman general rode through the city in triumph, the story goes that someone stood behind him in the chariot.

The whole city cheering. The gold. The glory.

And that person had one job. To keep whispering:

"Remember, you are mortal.\"""",
"""The Stoics took that seriously.

Marcus Aurelius, emperor of Rome, wrote to himself:

"You could leave life right now. Let that determine what you do and say and think."

Not to be dark.
To be clear.""",
"""Because you live like you have forever.

You'll call them next week. You'll start next year. You'll forgive him eventually. You'll tell her how you feel when the time is right.

You treat your life like a rehearsal.

It's the only show.""",
"""What kills me about people who think they have time:

They spend years angry about things that won't matter in a month.

They save the good clothes, the big trip, the honest conversation for "someday".

And someday never sends a reminder.""",
"""Remembering death doesn't make life smaller.

It makes everything that matters louder.

The argument you're about to win. Does it matter?

The opinion of that stranger. Does it matter?

The person waiting for you to call. That matters.""",
"""So tonight, as the year ends, ask the one question that cuts through everything:

If this were my last year, what would I stop doing?

What would I finally start?

Who would I call?

Then don't wait for midnight. Do one of them now.""",
"""You've been told life is short.

That's not the problem.

The problem is you keep living it like it's long.

Remember you will die.
Then go and live like you know it."""]
C.N=1+len(SLIDES)
for i,t in enumerate(SLIDES,2): C.text_slide(i,t).save(os.path.join(OUT,f'{i:02d}.jpg'),quality=93)
