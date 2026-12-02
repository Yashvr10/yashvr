# Speeches and monologues library

The owner sends movie/TV clips of monologues and speeches. Each one is downloaded here (clips/, kept out of git: they are
copyrighted footage), with its sound, and indexed in src/index.json:

    "S001": {"url": ..., "sent": "2026-12-02", "duration": s, "source": "film/series, if known",
             "speaker": "...", "transcript": "what is said (Whisper, checked)", "themes": [...], "notes": "usable stretch, captions etc."}

When the owner asks for a script, check the index for any speech that fits the topic and, if one does, write it into the
script as a quoted clip (marked with its id and in/out times) so the film plays it with its own sound. Using one is not
mandatory: only where it genuinely fits. Clips used in a video are recorded in that video's notes and are not reused in
another video (the owner's rule for clips).

- Download: src/fetch.sh (slow, for Instagram's limit), from src/queue.txt lines "S001 reel/ID".
- Transcribe and index: src/index.py (Whisper word timings, so in/out points can be cut on word boundaries).
