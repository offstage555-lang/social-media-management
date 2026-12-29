# One episode on Facebook (FD-02, FD-03)

1. The raw episode lands in INPUT/01_VIDEO. `transcribe` copies the Instagram or YouTube transcript and their clip lists.
2. `clips` (fb-clip-finder, FB-13/FB-09): reels 15-90 s, one 60-90 s cut, the full episode row, the crosspost days.
3. The owner's model cuts the times into INPUT/02_EDITED/facebook (D-21); the full episode file has "full" in its name.
4. `cover-frames` (Python) -> `cover-briefs` (FB-19, real frames only).
5. `packaging` (FB-14/16/17/20/21): one post file per cut, at most the ramp's cap a day; the full episode as Kind video.
6. `pack` (FB Manager) -> CUE's combined list (ONE CPK id) -> the owner's yes.
7. `publish-due` hands each post to Postiz about 90 minutes before its slot; Postiz posts it.
8. A guest post with the guest's recorded permission: `collab-invite` sends the invite once it is live; the guest's Page accepts.
9. Groups: the owner shares the episode in his Groups by hand (no API, FF-07).
