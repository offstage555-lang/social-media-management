# Incident Playbook (Instagram)

In every incident: `smm.runner pause` (no new posts or replies are sent; the posts already waiting in Postiz are listed for the owner to cancel with `tools/postiz_publish.py --account <a> cancel`), tell IG-00 at once, IG-00 tells CUE (main manager), CUE (main manager) tells the owner. Agents prepare facts and options; only the owner decides and acts in the account.

| Incident | Signs | First steps (prepared by the team, done by the owner) |
|---|---|---|
| Recommendation limit or originality warning | Account Status shows a limit; non-follower reach drops sharply across all posts | IG-07 lists the posts that could look unoriginal; owner removes or appeals in Account Status; IG-00 freezes any reposted or lightly edited material |
| Content removed or warning | Notification of removal | SD-02 reads the stated policy; owner decides appeal; similar planned posts are paused |
| Copyright or music claim | Muted audio, removed reel | IG-04 confirms the audio's availability; replace audio in drafts; owner appeals only with proof of rights |
| Login or security issue | Unknown login, password reset mail, posts not made by us | Owner secures the account (password, 2-step verification, sessions); agents stop all work in the account; no agent asks for or handles passwords (R31) |
| Negative wave or misinformation about the brand | Many angry comments or a viral critical post | IG-30 groups the comments by issue; IG-02 collects the facts; owner decides one public reply; no deleting of fair criticism |
| Scam or impersonation account | DMs or comments mention a fake account or offer | IG-31 collects links and screenshots; owner reports the account; a story warning is drafted for approval |
| Sudden reach crash | Reach −30% week on week (IG-18) | IG-12 checks causes (posting changes, format, topic, account status, platform news); no panic changes before the cause is known |
| Publishing API errors | Scheduled post failed | IG-29 checks the error and the publishing limit, reports; never retries more than twice (C9, C14) |

After every incident: a short note in `accounts/<a>/instagram/board/decisions.md` with what happened, what was done, and what rule or check changes so it does not happen again.
