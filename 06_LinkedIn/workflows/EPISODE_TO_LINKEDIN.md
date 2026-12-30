# One episode on LinkedIn (LD-01, LD-04)

1. The raw episode lands in INPUT/01_VIDEO. `transcribe` copies the Instagram, YouTube or Facebook transcript and their clip lists.
2. `clips` (li-clip-finder, LI-13/LI-09): 2-4 clips of 45-120 s for 4:5, 2-3 exact quotes, the crosspost plan (which moment becomes a HOST text post, a document carousel, a clip or a PAGE quote card).
3. The owner's model cuts the times in 4:5 with burned-in captions into INPUT/02_EDITED/linkedin (D-21).
4. `cover-frames` (Python) -> `cover-briefs` (LI-22, real frames only); CUE renders quote cards and the carousel PDF locally (designs/<folder>/carousel.pdf).
5. `packaging` (LI-14..LI-20, LI-23): one post file per item, each `Author: HOST` or `Author: PAGE`, at most one per author a day (LD-02).
6. `pack` (LI Manager) -> CUE's combined list (ONE CPK id) -> the owner's yes (+ the host's own yes for HOST items when he is not the owner, LD-03).
7. The post's ONE sender: `publish-due` hands it to Postiz (`linkedin` or `linkedin-page`) about 90 minutes before its slot; or `api-publish` creates it in the hour before the slot; or `hand-due` lists it for the owner, who posts it and answers posted or drop.
8. After publish: the owner tags the guest and sends a Collaborative Post invite by hand, only with the guest's recorded yes (LC-10).
9. Comments: Page comments by API, comments on the host's posts by the owner's hand-in; replies as the post's author after the yes.
