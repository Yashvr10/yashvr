# Standing orders from the channel owner

- Format: every video is 16:9, 1920x1080. (29 Nov 2026)
- Scripts: write one, show it to the owner, and only send it to OpenFilm after approval. (29 Nov 2026)
- Uploading: from 30 Nov 2026, upload every finished OpenFilm video to YouTube as soon as it's done,
  without waiting for permission (owner's words: "Upload the old self video once it's done don't
  wait for my permission from now on for every video").
  - Route: Metricool (brand 8442588), createScheduledPost, a few minutes ahead.
  - File: the best public copy OpenFilm provides (1080p if linked, else 720p).
  - Settings: public, category EDUCATION, madeForKids false, isAiGeneratedContent true (generated voice).
  - Title / description / tags: from the video's package.md. Paste OpenFilm's music (CC BY) and
    art credits into the description; final chapter timestamps from OpenFilm.
  - Thumbnail: the owner's, if one has been supplied for that video; otherwise upload without one and
    tell the owner to add it in YouTube Studio.
  - After posting: confirm it published, record the link in package.md, tell the owner.
