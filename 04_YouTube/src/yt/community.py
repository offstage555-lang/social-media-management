"""YouTube comments (platform.json hook "community").

YouTube comment replies are NOT sent by this system in v1: the Data API's comments.insert needs the owner's OAuth with
the youtube.force-ssl scope and every reply is public speech on the channel. The team drafts replies
(skill yt-30-comment-response, file community/YT_comment-drafts_<date>.md) and the owner posts the ones he likes in
YouTube Studio. So every sender function here is the engine's null hook: nothing is ever sent from code.
"""
from smm_core import null_hooks as _null

_c = _null.community
CRISIS = _c.CRISIS
new_items = _c.new_items
sent_shas = _c.sent_shas
handled_ids = _c.handled_ids
sources = _c.sources
parse_drafts = _c.parse_drafts
refused_replies = _c.refused_replies
stuck_sends = _c.stuck_sends
item_sha = _c.item_sha
check_item = _c.check_item
check_source = _c.check_source
recipient = _c.recipient
window_closed_src = _c.window_closed_src
replace_draft = _c.replace_draft
send = _c.send
