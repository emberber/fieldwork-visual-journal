---
name: fieldwork-visual-journal
description: Create a documentary Fieldwork Visual Journal from 1–100 original research, interview or community photos, with paired portraits, careful composition, compact looping GIF and preview. Use for photographic journals rather than AI-generated scenes or UI animations.
---

# Fieldwork Visual Journal

## Route by user

For people who want a clickable tool, direct them to double-click index.html after extracting the whole folder. It runs offline in desktop Chrome/Edge with no installation. Read README.md for selection, multi-photo dragging, crop/rotate/tone editing, pairing and exports. Do not tell ordinary users to install Python. Browser edits live only in the current page and are not synchronized to CLI plans.

The following workflow is for agent-assisted/CLI use.

Read references/design.md for composition and privacy guidance.

1. Use local originals in a dedicated folder. Install requirements in an isolated environment if needed. The renderer makes no network calls.
2. Run `python scripts/journal.py INPUT INSPECTION --inspect`. Visually inspect the numbered contact sheet. IDs follow lexicographic filename order.
3. Edit plan.json: each slide contains one or two objects with id and optional normalized crop [left, top, right, bottom]. Include every ID exactly once. Pair related portraits or details with their corresponding activity. Automatic planning only pairs adjacent portraits; it does not understand subjects.
4. Review proposed crops at larger resolution. Preserve faces, gestures, devices, mobility aids, notes and context. When uncertain retain the complete foreground image. Never redraw or invent scenes.
5. Run `python scripts/journal.py INPUT NEW_OUTPUT --plan INSPECTION/plan.json`. Default: 640px, 16:9, warm neutral framing, short dissolves, 10 MB target. See README.md for controls.
6. Inspect preview.jpg and decode the GIF. Check all frames, looping, and that every source ID occurs exactly once. Report actual bytes, elapsed time, photo count and whether the byte target was met. Never discard photos to meet performance targets.
7. Deliver GIF and preview via local links. Public repository packages exclude personal images, generated journals, contact sheets, source names, local paths and account details. Preparing a package does not authorize publishing.

Aim for a 240-second render budget, leaving review time inside five minutes. Deadline checks occur between operations; one decoder or filesystem operation may exceed it. Use an external 280-second process timeout for a strict wall-clock limit. Upload speed, first dependency installation, hardware and manual review cannot be guaranteed. Detailed review of 100 photos can exceed five minutes: offer a safe uncropped automatic draft first.

Frames stream to disk, but thumbnails and browser playback still consume memory. Keep default width for large sets; do not equate compressed byte size with playback RAM.

The CLI additionally enforces a 280-second wall-clock process timeout. On timeout it stops with an error; inspect or remove partial outputs before retrying into a new directory. This bounds execution time, not guaranteed successful completion.
