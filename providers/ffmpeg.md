# ffmpeg

**Status: allowed, in use.** Free, local. Every film, sound mix and check needs `ffmpeg` and `ffprobe`. (EXP-02-W-002, EXP-01-W-005)

- Version tested in this repository: 6.1.1 on Linux. The version on the user's PC is not recorded.
- It must be on the PATH, or give the full path as `ffmpeg` and `ffprobe` in `studio/pipeline/machine.local.json`.
- Film: x264, crf 14, bt709, AAC 256k. Phone copy: 2600k, under 30 MB. Do not change these to save time.
- Loudness is measured with `ebur128=peak=true`: target -14 LUFS, true peak at most -1 dBTP.
- Subtitles are drawn with Pillow, not with ffmpeg's subtitle filter. If that filter is ever used on Windows, give it a plain file name and start it in that folder. (EXP-04-K-044)
- Useful by hand: `blackdetect=d=0.1:pix_th=0.05` for black, `freezedetect=n=0.0005:d=1.2` for frozen pictures.
- sox is not on the PC. Do not depend on it.
- Average picture rate may read 24.006: shots are joined with times rounded to 1 ms. The frames are all there.

Used by: `studio/pipeline/README.md`.
