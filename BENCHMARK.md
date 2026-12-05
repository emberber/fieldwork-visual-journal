# Validation results

Tested on Windows, 2026-12-05, using 100 synthetic noisy JPEG images (mixed portrait/landscape, 480×720 and 960×640). Synthetic tests do not establish performance on arbitrary camera originals.

- 100 inputs retained across 67 slides; 134 GIF frames decoded successfully.
- Final output: 560×315, 9,774,663 bytes (9.77 MB).
- Rendering: 20.31 seconds; complete test including checks: 21.91 seconds.
- The initial 640px attempt was 21.85 MB; automatic retry met the default 10 MB target.
- Duplicate IDs and invalid crop regions rejected; existing output directory protected.
- EXIF author sentinel absent from all output files; JPEG outputs have no EXIF.
- No real personal photographs are included in the tests or distribution.

The encoder streams GIF frames. Thumbnail storage scales with input count; peak memory and browser playback memory were not measured. The renderer is not a guarantee that arbitrary 100-image inputs complete successfully within five minutes. It has a 240-second soft budget and a 280-second hard timeout, which can stop incomplete work. Network upload and human review are outside these timings.

## Browser UI v2 — 2026-12-06

Windows desktop Edge, local file:// launch, 100 synthetic noisy JPEGs, default settings. Browser reported 6.9 seconds for rendering and preview export; test wall time including download was 8.27 seconds. Final GIF: 7,557,509 bytes, 560×315, 134 frames across 67 slides. Independently decoded every frame with Pillow; loop count 0 (infinite).

Passed multi-selection dragging, crop save, rotation, undo, manual pairing, preview playback, GIF download, cancellation and 390px responsive layout. No browser runtime errors and no HTTP requests observed. These synthetic measurements do not predict arbitrary camera files or low-memory devices. Peak RAM was not measured.

Final post-fix rerun: 6.8 seconds reported, same 7,557,509-byte GIF and 134 decodable frames.
