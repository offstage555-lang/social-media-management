---
name: cm-ffmpeg-format
description: Reformat an already finished, owner-approved clip for another platform with the pinned ffmpeg-skill CLI - aspect ratio (9:16, 1:1, 4:5, 16:9), size, file size, platform loudness - and pull one still frame for a cover reference. Formatting only, never cutting, joining, speeding up or captioning (D-21). Use only in CUE's session when a finished clip must fit another platform's spec.
---

# cm-ffmpeg-format (common skill, our own; uses ffmpeg-skill by kajisho5, MIT)

The owner's own model cuts and finishes every clip (D-21). This skill only changes the **shape** of a finished file so it
fits another platform's spec. It never changes what is in the clip.

Who runs it: CUE in the owner's interactive session (headless agents cannot run node tools; they ask through their
manager). The CLI is installed by setup, pinned (`02_Common_Teams/third_party/skills.lock.json`, `ffmpeg-skill-cli`):

    ~/.offstage/third_party/node/node_modules/.bin/ffmpeg-skill      (Windows: ffmpeg-skill.cmd in the same folder)

Never `npx -y ffmpeg-skill` (that would fetch an unpinned version). The upstream SKILL.md of ffmpeg-skill is not installed
on purpose: it also cuts, joins and makes shorts, which D-21 forbids for us.

## Allowed (one input file, one output file)

| Job | Command |
| --- | --- |
| Another frame, following the face | `ffmpeg-skill edit IN.mp4 -o OUT.mp4 --frame 9:16` (or `1:1`, `4:5`, `16:9`) |
| Show all of it with bars | `ffmpeg-skill edit IN.mp4 -o OUT.mp4 --frame 9:16 --bars` |
| Platform preset (frame + loudness) | `ffmpeg-skill edit IN.mp4 -o OUT.mp4 --for shorts` (`reels`, `linkedin`, `x`, `youtube`, `tiktok`) |
| Size or file size | `--size 1080x1920`, `720p`, `--max-mb 100`, `--smaller` |
| Loudness only | `--lufs -14` |
| One still for a cover reference | `ffmpeg-skill edit IN.mp4 -o frame.jpg --at 12` |

Put everything into one call. Write the output next to the input in the platform's Drive folder
`INPUT/02_EDITED/<platform>/` with the platform in the name (`<name>_shorts.mp4`), then run our own spec check
(`smm.media_spec`, through the publisher's prepare step). The finished file still needs the owner's yes
like any post (D-14, D-17); a reformatted file is a new version with its own sha256.

## Never

- Cutting or trimming: `--from`, `--to`, `--first`, `--last`, `--cut`, `--only`, `--trim`, `--no-pauses`, `--no-ums`.
- Joining (more than one input, `a.mp4@5-12`), `--crossfade`, `make short`, `--speed`.
- Changing the content: `--captions`, `--text`, `--title`, `--logo`, `--music`, `--audio`, `--behind`, `--mute`, `--clean`.
- Its MCP server, `setup` (it would write skills into other agents' folders), `setup speech`, or any upload.
- Faces: never replace or alter a face; covers use the real frame (owner preference).

If a job needs any of these, stop and tell the owner: it belongs to his own model (D-21).
