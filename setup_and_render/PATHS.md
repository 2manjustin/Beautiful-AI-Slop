# Fixed paths in the code

Much of the code was written on one PC and names its folders directly. This list shows every place: 576 places in 186 files.
Folders searched: `.claude`, `blender-kit`, `characters_and_sets`, `code_review`, `docs`, `knowledge`, `new_episode`, `pipeline`, `providers`, `quality`, `setup_and_render`, `sound_and_captions`, `story_and_publishing`, `studio`, `tests`, `voice`. Made by `python find_paths.py`; run it again after changes.

## How to use this list

1. You do not have to repair everything. Repair the file you want to run.
2. Find the file below. The key in the last column tells you what to put there.
3. Write paths with `/`, also on Windows. Put quotes around paths with spaces.
4. Files under `shot_examples` are examples to read. They will not run on another computer without more work: they also expect neighbour folders of the old episodes.

## What each key means

| Key | Places | Points to | Change it to |
|---|---|---|---|
| VENV | 39 | The Python with Blender inside, on the old PC | The Python of your own venv (SETUP.md step 3). In Python code: `sys.executable` |
| MODELS | 11 | Folder of voice or listening models. Not in this repository | Where you keep the models. Kokoro: set the environment variable `BRICK_MODELS`. Not needed for pictures |
| EXAMPLE | 7 | Only an example in the instructions | Your own folder |
| TEMP | 46 | Old work folder in the temporary folder of drive C. Windows may delete it; a new computer does not have it | Your own work folder. For kit files: `blender-kit/E4/shots/kit`; for `gpu.sh`/`cpu.sh`: `setup_and_render/queue`; for `studio_farm`: `setup_and_render/studio_farm` |
| FONT | 55 | A Windows or Mac system font | On Windows leave it. On a Mac first run `setup_and_render/mac_fonts.py`; it solves this for most files. Otherwise: `/System/Library/Fonts/Supplemental/` (`Arial Bold.ttf`, `Georgia Bold.ttf`, `Times New Roman Bold.ttf`, `Comic Sans MS Bold.ttf`). Microsoft YaHei and Segoe UI are not on a Mac: choose another font and look at the result |
| FRAMES | 149 | Finished pictures of an old episode. Not in this repository on purpose | The `finals/SHOT/graded` folder of your own new episode |
| VOICE | 72 | A voice file of an old episode. Not in this repository on purpose | The voice files of your own new episode |
| BENCH | 6 | The minimum-quality picture | `blender-kit/quality_benchmark` in this repository |
| WORK | 136 | Work folder of an old episode on drive D | Your own work folder. The matching code is in `blender-kit/scripts/beauty`, `render_farm3` or `shot_examples` |
| PROJECT | 14 | The old project folder | The folder of this repository, or your own project folder |
| PROGRAM | 12 | A program at its normal Windows place | Leave it if the program is there, otherwise its place on your computer |
| MACBLENDER | 7 | The Blender app at its normal Mac place | Leave it (version 5.3.1) |
| SSHKEY | 3 | The normal place of a login key. Only a text, no key is in the repository | Leave it |
| DRIVE | 5 | Only the drive, used to measure free space | The drive you work on |
| OTHER | 14 | Something else | Look at the line and choose your own folder |

## Which files matter first

| File | Places |
|---|---|
| `blender-kit/scripts/studio/config/ep04.json` | 71 |
| `blender-kit/scripts/studio/config/ep02.json` | 48 |
| `sound_and_captions/examples/ep02.json` | 48 |
| `blender-kit/scripts/studio/config/ep03.json` | 35 |
| `blender-kit/E4/shots/kit/skill/scripts/set_ep5.py` | 6 |
| `studio/pipeline/machine.example.json` | 5 |
| `studio/render/tools/still_mac.sh` | 5 |
| `voice/originals/voicestudio/check_acted.py` | 5 |
| `blender-kit/E4/shots/kit/skill/scripts/cast_outfits.py` | 4 |
| `blender-kit/scripts/render_farm3/final3.py` | 4 |
| `blender-kit/scripts/render_farm3/final3_before_turn.py` | 4 |
| `blender-kit/scripts/studio/scripts/build_audio.py` | 4 |
| `sound_and_captions/scripts/build_audio.py` | 4 |
| `studio/render/tools/final3.py` | 4 |
| `voice/originals/voicestudio/check2.py` | 4 |
| `blender-kit/E4/cast/all.sh` | 3 |
| `blender-kit/E4/cast/go.sh` | 3 |
| `blender-kit/E4/shots/kit/finish_kit.py` | 3 |
| `blender-kit/E4/shots/kit/skill/scripts/set_ep4.py` | 3 |
| `blender-kit/E4/shots/kit/skill/scripts/setup.sh` | 3 |
| `blender-kit/scripts/render_farm/farm.py` | 3 |
| `blender-kit/scripts/render_farm3/fin.sh` | 3 |
| `blender-kit/scripts/render_farm3/st4.sh` | 3 |
| `blender-kit/scripts/render_farm3/workers.json` | 3 |
| `blender-kit/scripts/studio/scripts/lib/finish_kit.py` | 3 |
| `new_episode/shot_template.py` | 3 |
| `quality/originals/second_reviewer_example.sh` | 3 |
| `quality/originals/six_frames_sheet.py` | 3 |
| `setup_and_render/queue/gpu.sh` | 3 |
| `setup_and_render/studio_farm/config.example.json` | 3 |
| `sound_and_captions/scripts/lib/finish_kit.py` | 3 |
| `studio/render/kits/finish_kit.py` | 3 |
| `studio/render/tools/farm.py` | 3 |
| `studio/render/tools/gpu.sh` | 3 |
| `voice/originals/REJECTED_high_pitched_shouting/clone.py` | 3 |
| `voice/originals/shouting_ep3/ownvc3.py` | 3 |
| `voice/originals/shouting_ep3/ownvc4.py` | 3 |
| `voice/originals/shouting_ep3/vc.py` | 3 |
| `voice/originals/shouting_ep3_mix/build_mad.py` | 3 |
| `blender-kit/E4/cast/cast_ep4.py` | 2 |
| `blender-kit/E4/places/sheet.py` | 2 |
| `blender-kit/E4/places/sheet2.py` | 2 |
| `blender-kit/E4/places/sheet3.py` | 2 |
| `blender-kit/E4/shots/kit/skill/scripts/brick_engine.py` | 2 |
| `blender-kit/E4/shots/kit/skill/scripts/dual.py` | 2 |
| `blender-kit/E4/shots/kit/skill/scripts/set_ep2.py` | 2 |
| `blender-kit/E4/shots/kit/skill/scripts/texb.py` | 2 |
| `blender-kit/E4/shots/kit/skill/scripts/texb_approved.py` | 2 |
| `blender-kit/scripts/beauty/dress.py` | 2 |
| `blender-kit/scripts/render_farm3/restart3.sh` | 2 |
| `blender-kit/scripts/render_farm3/restart4.sh` | 2 |
| `blender-kit/scripts/render_farm3/serve3.sh` | 2 |
| `new_episode/look_template.py` | 2 |
| `new_episode/motion_template.py` | 2 |
| `pipeline/render/farm.local.example.json` | 2 |
| `quality/originals/captions_on_stills.py` | 2 |
| `quality/originals/lip_shut_frames.py` | 2 |
| `quality/originals/sound_words_ep2.py` | 2 |
| `quality/originals/voice_takes_words.py` | 2 |
| `setup_and_render/queue/cpu.sh` | 2 |
| `story_and_publishing/covers/code/cover_first_style.py` | 2 |
| `studio/pipeline/lib/finish_kit.py` | 2 |
| `studio/render/base_older/brick_engine.py` | 2 |
| `studio/render/covers/cover.py` | 2 |
| `studio/render/kits/texb.py` | 2 |
| `studio/render/tools/cpu.sh` | 2 |
| `studio/render/tools/to_d.py` | 2 |
| `studio/voice/tests/run_tests.py` | 2 |
| `voice/originals/REJECTED_high_pitched_shouting/angry_refs.py` | 2 |
| `voice/originals/REJECTED_high_pitched_shouting/design.py` | 2 |
| `voice/originals/REJECTED_high_pitched_shouting/fast.py` | 2 |
| `voice/originals/REJECTED_high_pitched_shouting/mix.py` | 2 |
| `voice/originals/REJECTED_high_pitched_shouting/s5.py` | 2 |
| `voice/originals/shouting_ep3/alt.py` | 2 |
| `voice/originals/shouting_ep3/alt5.py` | 2 |
| `voice/originals/shouting_ep3/own.py` | 2 |
| `voice/originals/shouting_ep3/own2.py` | 2 |
| `voice/originals/shouting_ep3/ownvc.py` | 2 |
| `voice/originals/shouting_ep3/ownvc2.py` | 2 |
| `voice/originals/shouting_ep3/ownx.py` | 2 |
| `voice/originals/shouting_ep3/vc_grid.py` | 2 |
| `voice/originals/shouting_ep3_mix/lock.py` | 2 |
| `voice/originals/shouting_ep4_UNREVIEWED/ep4leo.py` | 2 |
| `voice/originals/shouting_ep4_UNREVIEWED/ep4leo2.py` | 2 |
| `voice/originals/shouting_ep4_UNREVIEWED/refs.py` | 2 |
| `voice/originals/voicestudio/check_lines.py` | 2 |
| `blender-kit/E4/cast/hold2.sh` | 1 |
| `blender-kit/E4/cast/pics.sh` | 1 |
| `blender-kit/E4/cast/rooms.sh` | 1 |
| `blender-kit/E4/cast/sheet.py` | 1 |
| `blender-kit/E4/cast/sheet2.py` | 1 |
| `blender-kit/E4/places/build.sh` | 1 |
| `blender-kit/E4/places/places_ep4.py` | 1 |
| `blender-kit/E4/shots/kit/props_kit.py` | 1 |
| `blender-kit/E4/shots/kit/set_tex.py` | 1 |
| `blender-kit/E4/shots/kit/studio.py` | 1 |
| `blender-kit/E4/shots/kit/skill/scripts/set_ep3.py` | 1 |
| `blender-kit/E4/shots/kit/skill/scripts/voices.py` | 1 |
| `blender-kit/scripts/beauty/cmp3.py` | 1 |
| `blender-kit/scripts/beauty/pair3.py` | 1 |
| `blender-kit/scripts/beauty/post.py` | 1 |
| `blender-kit/scripts/beauty/shoot.py` | 1 |
| `blender-kit/scripts/render_farm3/burn.py` | 1 |
| `blender-kit/scripts/render_farm3/farm3.py` | 1 |
| `blender-kit/scripts/render_farm3/farm3_before_awake.py` | 1 |
| `blender-kit/scripts/render_farm3/make.py` | 1 |
| `blender-kit/scripts/render_farm3/make_before_turn.py` | 1 |
| `blender-kit/scripts/render_farm3/post_soft.py` | 1 |
| `blender-kit/scripts/render_farm3/probe.py` | 1 |
| `blender-kit/scripts/render_farm3/st.sh` | 1 |
| `blender-kit/scripts/studio/scripts/_import_ep02.py` | 1 |
| `blender-kit/scripts/studio/scripts/bank.py` | 1 |
| `blender-kit/scripts/studio/scripts/lib/tts_local.py` | 1 |
| `pipeline/tests/render/test_parts.py` | 1 |
| `quality/originals/cmp_hide.py` | 1 |
| `quality/originals/final_beside_test.py` | 1 |
| `quality/originals/listen_angry_or_calm.py` | 1 |
| `quality/originals/second_reviewer_check.py` | 1 |
| `quality/originals/sound_words_ep3.py` | 1 |
| `quality/originals/verify_assembly_ep1.py` | 1 |
| `sound_and_captions/scripts/lib/tts_local.py` | 1 |
| `story_and_publishing/covers/code/cover_scene2.py` | 1 |
| `story_and_publishing/covers/code/text.py` | 1 |
| `studio/pipeline/lib/machine.py` | 1 |
| `studio/pipeline/tests/run_tests.py` | 1 |
| `studio/render/covers/crop.py` | 1 |
| `studio/render/kits/props_kit.py` | 1 |
| `studio/render/kits/set_tex.py` | 1 |
| `studio/render/look/ep3.py` | 1 |
| `studio/voice/act_line.py` | 1 |
| `studio/voice/voicelib.py` | 1 |
| `voice/originals/listen.py` | 1 |
| `voice/originals/tts_local.py` | 1 |
| `voice/originals/shouting_ep3/clar.py` | 1 |
| `voice/originals/shouting_ep3/cmp.py` | 1 |
| `voice/originals/shouting_ep3/cut_samples.py` | 1 |
| `voice/originals/shouting_ep3/hybkit.py` | 1 |
| `voice/originals/shouting_ep3/loud.py` | 1 |
| `voice/originals/shouting_ep3/pre.py` | 1 |
| `voice/originals/shouting_ep3/vc_cb.py` | 1 |
| `voice/originals/shouting_ep3/vc_gpu.py` | 1 |
| `voice/originals/shouting_ep3_mix/lines1.py` | 1 |
| `voice/originals/voicestudio/check_any.py` | 1 |
| `voice/originals/voicestudio/check_mom.py` | 1 |
| `voice/originals/voicestudio/common.py` | 1 |
| `voice/originals/voicestudio/env.sh` | 1 |
| `voice/originals/voicestudio/like.py` | 1 |
| `voice/originals/voicestudio/vc.py` | 1 |

## Every place

| File | Line | Path in the code | Key |
|---|---|---|---|
| `blender-kit/E4/cast/all.sh` | 1 | `/tmp/claude/s/005653541762/scratchpad/swarm/look4/E4/cast` | TEMP |
| `blender-kit/E4/cast/all.sh` | 1 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/E4/cast/all.sh` | 1 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/E4/cast/cast_ep4.py` | 393 | `C:/Windows/Fonts/` | FONT |
| `blender-kit/E4/cast/cast_ep4.py` | 420 | `C:/Windows/Fonts/` | FONT |
| `blender-kit/E4/cast/go.sh` | 2 | `/tmp/claude/s/005653541762/scratchpad/swarm/look4/E4/cast` | TEMP |
| `blender-kit/E4/cast/go.sh` | 2 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/E4/cast/go.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/E4/cast/hold2.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/E4/cast/pics.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/E4/cast/rooms.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/E4/cast/sheet.py` | 3 | `C:/Windows/Fonts/arialbd.ttf` | FONT |
| `blender-kit/E4/cast/sheet2.py` | 2 | `C:/Windows/Fonts/arialbd.ttf` | FONT |
| `blender-kit/E4/places/build.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/E4/places/places_ep4.py` | 59 | `C:/Windows/Fonts/` | FONT |
| `blender-kit/E4/places/sheet.py` | 4 | `C:/Users/justi/OneDrive/Desktop/AI slop for claude/quality_benchmark/` | BENCH |
| `blender-kit/E4/places/sheet.py` | 7 | `C:/Windows/Fonts/arialbd.ttf` | FONT |
| `blender-kit/E4/places/sheet2.py` | 4 | `C:/Users/justi/OneDrive/Desktop/AI slop for claude/quality_benchmark/` | BENCH |
| `blender-kit/E4/places/sheet2.py` | 7 | `C:/Windows/Fonts/arialbd.ttf` | FONT |
| `blender-kit/E4/places/sheet3.py` | 4 | `C:/Users/justi/OneDrive/Desktop/AI slop for claude/quality_benchmark/` | BENCH |
| `blender-kit/E4/places/sheet3.py` | 6 | `C:/Windows/Fonts/arialbd.ttf` | FONT |
| `blender-kit/E4/shots/kit/finish_kit.py` | 24 | `C:/Users/justi/OneDrive/Desktop/AI slop for claude/quality_benchmark` | BENCH |
| `blender-kit/E4/shots/kit/finish_kit.py` | 76 | `C:/Windows/Fonts/` | FONT |
| `blender-kit/E4/shots/kit/finish_kit.py` | 76 | `/System/Library/Fonts/Supplemental/` | FONT |
| `blender-kit/E4/shots/kit/props_kit.py` | 15 | `C:/Windows/Fonts/` | FONT |
| `blender-kit/E4/shots/kit/set_tex.py` | 5 | `C:/Windows/Fonts/` | FONT |
| `blender-kit/E4/shots/kit/studio.py` | 17 | `C:/Program Files/Git/bin/bash.exe` | PROGRAM |
| `blender-kit/E4/shots/kit/skill/scripts/brick_engine.py` | 722 | `C:/Windows/Fonts/georgiab.ttf` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/brick_engine.py` | 722 | `C:/Windows/Fonts/timesbd.ttf` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/cast_outfits.py` | 115 | `C:/Windows/Fonts/arialbd.ttf` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/cast_outfits.py` | 116 | `C:/Windows/Fonts/arialbd.ttf` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/cast_outfits.py` | 136 | `C:/Windows/Fonts/arialbd.ttf` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/cast_outfits.py` | 169 | `C:/Windows/Fonts/arialbd.ttf` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/dual.py` | 9 | `~/brick-sitcom` | OTHER |
| `blender-kit/E4/shots/kit/skill/scripts/dual.py` | 224 | `~/Downloads/` | OTHER |
| `blender-kit/E4/shots/kit/skill/scripts/set_ep2.py` | 366 | `C:/Windows/Fonts/arialbd.ttf` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/set_ep2.py` | 366 | `C:/Windows/Fonts/segoeuib.ttf` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/set_ep3.py` | 24 | `C:/Windows/Fonts` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/set_ep4.py` | 34 | `C:/Windows/Fonts/arialbd.ttf` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/set_ep4.py` | 34 | `C:/Windows/Fonts/arial.ttf` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/set_ep4.py` | 35 | `C:/Windows/Fonts/segoeui.ttf` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/set_ep5.py` | 55 | `C:/Windows/Fonts/georgiab.ttf` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/set_ep5.py` | 55 | `C:/Windows/Fonts/timesbd.ttf` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/set_ep5.py` | 71 | `C:/Windows/Fonts/msyhbd.ttc` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/set_ep5.py` | 71 | `C:/Windows/Fonts/msyh.ttc` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/set_ep5.py` | 71 | `C:/Windows/Fonts/simhei.ttf` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/set_ep5.py` | 71 | `C:/Windows/Fonts/simsun.ttc` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/setup.sh` | 4 | `~/.cache/brick-sitcom/venv` | VENV |
| `blender-kit/E4/shots/kit/skill/scripts/setup.sh` | 6 | `$HOME/.cache/brick-sitcom/venv` | VENV |
| `blender-kit/E4/shots/kit/skill/scripts/setup.sh` | 7 | `$HOME/.cache/brick-sitcom/models` | MODELS |
| `blender-kit/E4/shots/kit/skill/scripts/texb.py` | 10 | `C:/Windows/Fonts/` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/texb.py` | 160 | `C:/Windows/Fonts/comicbd.ttf` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/texb_approved.py` | 10 | `C:/Windows/Fonts/` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/texb_approved.py` | 152 | `C:/Windows/Fonts/comicbd.ttf` | FONT |
| `blender-kit/E4/shots/kit/skill/scripts/voices.py` | 19 | `~/.cache/brick-sitcom/models` | MODELS |
| `blender-kit/scripts/beauty/cmp3.py` | 2 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/E2` | TEMP |
| `blender-kit/scripts/beauty/dress.py` | 28 | `C:/Windows/Fonts/arialbd.ttf` | FONT |
| `blender-kit/scripts/beauty/dress.py` | 28 | `C:/Windows/Fonts/segoeuib.ttf` | FONT |
| `blender-kit/scripts/beauty/pair3.py` | 3 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/E3/final_motion` | TEMP |
| `blender-kit/scripts/beauty/post.py` | 23 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/E2` | TEMP |
| `blender-kit/scripts/beauty/shoot.py` | 7 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/S5` | TEMP |
| `blender-kit/scripts/render_farm/farm.py` | 4 | `C:/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/render_farm/farm.py` | 4 | `C:/Windows/System32/OpenSSH/` | PROGRAM |
| `blender-kit/scripts/render_farm/farm.py` | 17 | `/Applications/Blender.app/Contents/MacOS/Blender` | MACBLENDER |
| `blender-kit/scripts/render_farm3/burn.py` | 4 | `D:/AI slop for claude/render_work/swarm/look4/E{os.environ.get(` | WORK |
| `blender-kit/scripts/render_farm3/farm3.py` | 3 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/render_farm3/farm3_before_awake.py` | 3 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/render_farm3/fin.sh` | 2 | `/d/AI slop for claude/render_work/swarm/look4/farm3` | WORK |
| `blender-kit/scripts/render_farm3/fin.sh` | 2 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/render_farm3/fin.sh` | 4 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/cpu.sh` | TEMP |
| `blender-kit/scripts/render_farm3/final3.py` | 7 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/render_farm3/final3.py` | 8 | `D:/AI slop for claude/render_work/tmp` | WORK |
| `blender-kit/scripts/render_farm3/final3.py` | 57 | `D:/` | DRIVE |
| `blender-kit/scripts/render_farm3/final3.py` | 146 | `C:/Program Files/Git/bin/bash.exe` | PROGRAM |
| `blender-kit/scripts/render_farm3/final3_before_turn.py` | 7 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/render_farm3/final3_before_turn.py` | 8 | `D:/AI slop for claude/render_work/tmp` | WORK |
| `blender-kit/scripts/render_farm3/final3_before_turn.py` | 45 | `D:/` | DRIVE |
| `blender-kit/scripts/render_farm3/final3_before_turn.py` | 130 | `C:/Program Files/Git/bin/bash.exe` | PROGRAM |
| `blender-kit/scripts/render_farm3/make.py` | 26 | `D:/` | DRIVE |
| `blender-kit/scripts/render_farm3/make_before_turn.py` | 26 | `D:/` | DRIVE |
| `blender-kit/scripts/render_farm3/post_soft.py` | 4 | `D:/AI slop for claude/render_work/swarm/look4/BEAUTY` | WORK |
| `blender-kit/scripts/render_farm3/probe.py` | 5 | `D:/AI slop for claude/render_work/swarm/look4/E{os.environ.get(` | WORK |
| `blender-kit/scripts/render_farm3/restart3.sh` | 2 | `/d/AI slop for claude/render_work/swarm/look4/farm3` | WORK |
| `blender-kit/scripts/render_farm3/restart3.sh` | 2 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/render_farm3/restart4.sh` | 2 | `/d/AI slop for claude/render_work/swarm/look4/farm3` | WORK |
| `blender-kit/scripts/render_farm3/restart4.sh` | 2 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/render_farm3/serve3.sh` | 2 | `/d/AI slop for claude/render_work/swarm/look4/farm3` | WORK |
| `blender-kit/scripts/render_farm3/serve3.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/render_farm3/st.sh` | 1 | `/d/AI slop for claude/render_work/swarm/look4/E3_v3/finals` | FRAMES |
| `blender-kit/scripts/render_farm3/st4.sh` | 1 | `/d/AI slop for claude/render_work/swarm/look4/E4_v3/finals` | FRAMES |
| `blender-kit/scripts/render_farm3/st4.sh` | 1 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/render_farm3/st4.sh` | 1 | `/d/AI slop for claude/render_work/swarm/look4/farm3/probe.py` | WORK |
| `blender-kit/scripts/render_farm3/workers.json` | 2 | `~/.ssh/id_ed25519` | SSHKEY |
| `blender-kit/scripts/render_farm3/workers.json` | 2 | `~/.ssh/authorized_keys` | SSHKEY |
| `blender-kit/scripts/render_farm3/workers.json` | 23 | `/Applications/Blender.app/Contents/MacOS/Blender` | MACBLENDER |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/after.sh` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3` | WORK |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/after.sh` | 3 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/after.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/after2.sh` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3` | WORK |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/after2.sh` | 3 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/after2.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/after3.sh` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3` | WORK |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/after3.sh` | 3 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/after3.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/after4.sh` | 3 | `/d/AI slop for claude/render_work/swarm/look4/E2_v3` | WORK |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/b.sh` | 3 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/b.sh` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3` | WORK |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/b.sh` | 4 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/b7.sh` | 3 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/b7.sh` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3` | WORK |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/b7.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/bd.sh` | 3 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/bd.sh` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3` | WORK |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/bd.sh` | 4 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/be.sh` | 3 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/be.sh` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3` | WORK |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/be.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/full.sh` | 3 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/full.sh` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3` | WORK |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/full.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/run3.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4` | WORK |
| `blender-kit/scripts/shot_examples/E2_v3/b7c/run7.py` | 2 | `D:/AI slop for claude/render_work/swarm/look4` | WORK |
| `blender-kit/scripts/shot_examples/episode2_modules/ep1_clips.py` | 69 | `C:/Users/justi/OneDrive/Desktop/AI slop for claude/story_research/voices/Booth` | VOICE |
| `blender-kit/scripts/shot_examples/episode2_modules/ep2_motion.py` | 6 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/episode2_modules/timing.json` | 131 | `D:/AI slop for claude/VoiceStudio/out/ep2_v3/mom_1_t3.wav` | VOICE |
| `blender-kit/scripts/shot_examples/episode2_modules/timing.json` | 132 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/sound/voices/1_mom_5e0741.wav` | VOICE |
| `blender-kit/scripts/shot_examples/episode2_modules/timing.json` | 238 | `D:/AI slop for claude/VoiceStudio/out/ep2_v3/leo_1_t4.wav` | VOICE |
| `blender-kit/scripts/shot_examples/episode2_modules/timing.json` | 239 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/sound/voices/2_leo_0d4219.wav` | VOICE |
| `blender-kit/scripts/shot_examples/episode2_modules/timing.json` | 403 | `D:/AI slop for claude/VoiceStudio/out/ep2_v3/mom_2_t4.wav` | VOICE |
| `blender-kit/scripts/shot_examples/episode2_modules/timing.json` | 404 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/sound/voices/3_mom_c28c47.wav` | VOICE |
| `blender-kit/scripts/shot_examples/episode2_modules/timing.json` | 545 | `D:/AI slop for claude/VoiceStudio/out/ep2_v3/mom_3_MANDARIN_t7.wav` | VOICE |
| `blender-kit/scripts/shot_examples/episode2_modules/timing.json` | 609 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/sound/voices/4_mom_fcc99f.wav` | VOICE |
| `blender-kit/scripts/shot_examples/episode2_modules/timing.json` | 778 | `D:/AI slop for claude/VoiceStudio/out/ep2_v3/mom_3_MANDARIN_t7.wav` | VOICE |
| `blender-kit/scripts/shot_examples/episode2_modules/timing.json` | 811 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/sound/voices/4_mom_fcc99f.wav` | VOICE |
| `blender-kit/scripts/shot_examples/episode2_modules/timing.json` | 926 | `D:/AI slop for claude/VoiceStudio/out/ep2_v3/mom_3_MANDARIN_t7.wav` | VOICE |
| `blender-kit/scripts/shot_examples/episode2_modules/timing.json` | 969 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/sound/voices/4_mom_fcc99f.wav` | VOICE |
| `blender-kit/scripts/shot_examples/episode2_modules/timing.json` | 1104 | `D:/AI slop for claude/VoiceStudio/out/ep2_v3/leo_2_t1.wav` | VOICE |
| `blender-kit/scripts/shot_examples/episode2_modules/timing.json` | 1105 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/sound/voices/5_leo_e98cce.wav` | VOICE |
| `blender-kit/scripts/shot_examples/episode2_modules/timing.json` | 1352 | `D:/AI slop for claude/VoiceStudio/out/ep2_v3/mom_4_t8.wav` | VOICE |
| `blender-kit/scripts/shot_examples/episode2_modules/timing.json` | 1353 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/sound/voices/6_mom_298963.wav` | VOICE |
| `blender-kit/scripts/shot_examples/episode3/ep3.py` | 3 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/episode3/m7/after.sh` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3` | WORK |
| `blender-kit/scripts/shot_examples/episode3/m7/after.sh` | 4 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/cpu.sh` | TEMP |
| `blender-kit/scripts/shot_examples/episode3/m7/after.sh` | 4 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/episode3/m7/b.sh` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3` | WORK |
| `blender-kit/scripts/shot_examples/episode3/m7/b.sh` | 3 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/episode3/m7/b.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/episode3/m7/bib.py` | 4 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/` | WORK |
| `blender-kit/scripts/shot_examples/episode3/m7/bo.sh` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3` | WORK |
| `blender-kit/scripts/shot_examples/episode3/m7/bo.sh` | 3 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/episode3/m7/bo.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/episode3/m7/bun.sh` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3` | WORK |
| `blender-kit/scripts/shot_examples/episode3/m7/bun.sh` | 3 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/episode3/m7/bun.sh` | 4 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/episode3/m7/bundle.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3` | WORK |
| `blender-kit/scripts/shot_examples/episode3/m7/cpupic.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/` | WORK |
| `blender-kit/scripts/shot_examples/episode3/m7/cues3.json` | 101 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/sound/voices/7_mom_t1.wav` | VOICE |
| `blender-kit/scripts/shot_examples/episode3/m7/prep2.py` | 4 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/sound/voices/7_mom_t1.wav` | VOICE |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/a.sh` | 3 | `/c/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/a.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/a.sh` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3` | WORK |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/c.sh` | 3 | `/c/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/c.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/c.sh` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3` | WORK |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/c2.sh` | 3 | `/c/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/c2.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/c2.sh` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3` | WORK |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/c2.sh` | 3 | `/d/AI slop for claude/render_work/swarm/look4/E4_v3/m8` | WORK |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/cardA.sh` | 2 | `/c/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/cardA.sh` | 2 | `/d/AI slop for claude/render_work/swarm/look4/E4_v3/m8` | WORK |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/cardA.sh` | 2 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/cardA.sh` | 2 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/m8` | WORK |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/crop8.py` | 2 | `D:/AI slop for claude/render_work/swarm/look4/BEAUTY` | WORK |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/ep4.py` | 3 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/E4` | TEMP |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/films8.sh` | 3 | `/c/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/films8.sh` | 3 | `/d/AI slop for claude/render_work/swarm/look4/E4_v3/m8` | WORK |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/films8.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/films8.sh` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/m8/film8.py` | WORK |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/measure.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/b7c` | WORK |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_m8/wrist.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/b7c` | WORK |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_n3/ep4.py` | 3 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/E4` | TEMP |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_n3/film.sh` | 3 | `/d/AI slop for claude/render_work/swarm/look4/E4_v3` | WORK |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_n3/film.sh` | 3 | `/c/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_n3/film.sh` | 4 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_n3/go.sh` | 3 | `/c/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_n3/go.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_n3/go.sh` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3` | WORK |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_n3/go.sh` | 3 | `/d/AI slop for claude/render_work/swarm/look4/E4_v3/n3` | WORK |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_n3/keys_cpu.sh` | 3 | `/d/AI slop for claude/render_work/swarm/look4/E4_v3` | WORK |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_n3/keys_cpu.sh` | 3 | `/c/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `blender-kit/scripts/shot_examples/episode4_newest_unreviewed_n3/keys_cpu.sh` | 3 | `/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` | VENV |
| `blender-kit/scripts/shot_examples/episode4_shared/rest_hand.py` | 4 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/shared` | WORK |
| `blender-kit/scripts/studio/config/ep02.json` | 43 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s1/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 45 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s1/` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 46 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s1_` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 62 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s2/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 64 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s2/` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 65 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s2_` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 82 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s3/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 84 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s3/` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 85 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s3_` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 103 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s4a/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 105 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s4a/` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 106 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s4a_` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 121 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s4b/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 123 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s4b/` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 124 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s4b_` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 140 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s4c/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 142 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s4c/` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 143 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s4c_` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 158 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s5a/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 160 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s5a/` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 161 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s5a_` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 178 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s5b/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 180 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s5b/` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 181 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s5b_` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 195 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s5c/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 197 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s5c/` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 198 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s5c_` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 216 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s6/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 218 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s6/` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 219 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s6_` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 234 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s7a/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 236 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s7a/` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 237 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s7a_` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 255 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s7b/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 257 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s7b/` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 258 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s7b_` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 276 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s7c/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 278 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s7c/` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 279 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s7c_` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 300 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s8/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 302 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s8/` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 303 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s8_` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 321 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s9a/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 323 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s9a/` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 324 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s9a_` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 341 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s9b/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 343 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s9b/` | FRAMES |
| `blender-kit/scripts/studio/config/ep02.json` | 344 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s9b_` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 55 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/finals/s1/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 57 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/s1/` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 71 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/finals/s2a/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 73 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/s2a/` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 88 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/finals/s2b/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 90 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/s2/` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 107 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/finals/s3/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 109 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/s3/` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 124 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/finals/s4/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 126 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/s4/` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 143 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/finals/s5a/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 145 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/s5a/` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 161 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/finals/s5b/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 163 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/s5b/` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 179 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/finals/s6/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 181 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/s6/` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 199 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/finals/s7/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 201 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/s7/` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 217 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/finals/s8a/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 219 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/s8a/` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 234 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/finals/s8b/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 236 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/s8b/` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 250 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/finals/s8c/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 252 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/s8c/` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 267 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/finals/s9/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 269 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/s9/` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 283 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/finals/s10/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 285 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/s10/` | FRAMES |
| `blender-kit/scripts/studio/config/ep03.json` | 304 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/mad_mix/v4/1_leo_v4.wav` | VOICE |
| `blender-kit/scripts/studio/config/ep03.json` | 326 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/sound/voices/2_leo_t4.wav` | VOICE |
| `blender-kit/scripts/studio/config/ep03.json` | 341 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/sound/voices/3_leo_t1.wav` | VOICE |
| `blender-kit/scripts/studio/config/ep03.json` | 357 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/mad_mix/v4/4_leo_v4.wav` | VOICE |
| `blender-kit/scripts/studio/config/ep03.json` | 379 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/sound/voices/5_leo_t2.wav` | VOICE |
| `blender-kit/scripts/studio/config/ep03.json` | 394 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/mad_mix/v4/6_leo_v4.wav` | VOICE |
| `blender-kit/scripts/studio/config/ep03.json` | 416 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/sound/voices/7_mom_t1.wav` | VOICE |
| `blender-kit/scripts/studio/config/ep04.json` | 43 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/h1/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 45 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/h1/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 46 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/h1_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 61 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/h2/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 63 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/h2/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 64 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/h2_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 78 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/h3a/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 80 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/h3a/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 81 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/h3a_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 95 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/h3b/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 97 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/h3b/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 98 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/h3b_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 112 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/h3c/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 114 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/h3c/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 115 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/h3c_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 129 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/c3a/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 131 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c3a/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 132 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c3a_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 149 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/c3b/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 151 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c3b/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 152 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c3b_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 166 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/c4b/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 168 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c4b/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 169 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c4b_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 183 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/c4c/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 185 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c4c/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 186 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c4c_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 200 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/c4d/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 202 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c4d/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 203 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c4d_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 218 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/c5a/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 220 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c5a/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 221 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c5a_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 236 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/c5b/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 238 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c5b/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 239 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c5b_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 253 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/c6a/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 255 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c6a/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 256 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c6a_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 270 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/c6b/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 272 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c6b/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 273 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c6b_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 288 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/c6c/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 290 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c6c/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 291 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c6c_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 305 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/c7a/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 307 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c7a/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 308 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c7a_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 323 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/c7b/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 325 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c7b/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 326 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c7b_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 340 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/c7c/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 342 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c7c/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 343 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c7c_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 357 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/c7d/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 359 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c7d/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 360 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c7d_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 374 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/c7e/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 376 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c7e/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 377 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c7e_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 391 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/c8a/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 393 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c8a/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 394 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c8a_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 408 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/c8c/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 410 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c8c/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 411 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c8c_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 431 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/c9/graded` | FRAMES |
| `blender-kit/scripts/studio/config/ep04.json` | 433 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c9/` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 434 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/c9_` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 926 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/graphic/lab_passed_crop.png` | WORK |
| `blender-kit/scripts/studio/config/ep04.json` | 936 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/graphic/felony_crop.png` | WORK |
| `blender-kit/scripts/studio/scripts/_import_ep02.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3` | WORK |
| `blender-kit/scripts/studio/scripts/bank.py` | 2 | `D:/AI slop for claude/studio/assets/bank/reactions/NAME` | PROJECT |
| `blender-kit/scripts/studio/scripts/build_audio.py` | 12 | `D:/AI slop for claude/VoiceStudio` | VOICE |
| `blender-kit/scripts/studio/scripts/build_audio.py` | 12 | `C:/Program Files/Git/bin/bash.exe` | PROGRAM |
| `blender-kit/scripts/studio/scripts/build_audio.py` | 12 | `C:/Users/justi/AppData/Local/Programs/Python/Python313/python.exe` | VENV |
| `blender-kit/scripts/studio/scripts/build_audio.py` | 42 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/gpu.sh` | TEMP |
| `blender-kit/scripts/studio/scripts/lib/finish_kit.py` | 24 | `C:/Users/justi/OneDrive/Desktop/AI slop for claude/quality_benchmark` | BENCH |
| `blender-kit/scripts/studio/scripts/lib/finish_kit.py` | 76 | `C:/Windows/Fonts/` | FONT |
| `blender-kit/scripts/studio/scripts/lib/finish_kit.py` | 76 | `/System/Library/Fonts/Supplemental/` | FONT |
| `blender-kit/scripts/studio/scripts/lib/tts_local.py` | 3 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `new_episode/look_template.py` | 2 | `D:/my_episode/s3/s3_motion.blend` | EXAMPLE |
| `new_episode/look_template.py` | 2 | `D:/my_episode/s3/look_a` | EXAMPLE |
| `new_episode/motion_template.py` | 2 | `D:/my_episode/s3` | EXAMPLE |
| `new_episode/motion_template.py` | 3 | `D:/my_episode/s3/s3_motion.blend` | EXAMPLE |
| `new_episode/shot_template.py` | 2 | `D:/my_episode/s3` | EXAMPLE |
| `new_episode/shot_template.py` | 2 | `D:/my_episode/s3/s3_staged.blend` | EXAMPLE |
| `new_episode/shot_template.py` | 8 | `C:/Windows/Fonts` | FONT |
| `pipeline/render/farm.local.example.json` | 2 | `~/.ssh/authorized_keys` | SSHKEY |
| `pipeline/render/farm.local.example.json` | 9 | `/Applications/Blender.app/Contents/MacOS/Blender` | MACBLENDER |
| `pipeline/tests/render/test_parts.py` | 165 | `/Applications/Blender.app/x` | MACBLENDER |
| `quality/originals/captions_on_stills.py` | 2 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `quality/originals/captions_on_stills.py` | 5 | `D:/AI slop for claude/samples/ep2_stills/clip_{k}.png` | PROJECT |
| `quality/originals/cmp_hide.py` | 2 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/` | WORK |
| `quality/originals/final_beside_test.py` | 5 | `D:/AI slop for claude/render_work/` | WORK |
| `quality/originals/lip_shut_frames.py` | 1 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/S5/skill/scripts` | TEMP |
| `quality/originals/lip_shut_frames.py` | 3 | `D:/AI slop for claude/VoiceStudio/out/ep2/` | VOICE |
| `quality/originals/listen_angry_or_calm.py` | 4 | `D:/AI slop for claude/render_work/tools` | WORK |
| `quality/originals/second_reviewer_check.py` | 177 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/S5` | TEMP |
| `quality/originals/second_reviewer_example.sh` | 2 | `D:/AI slop for claude` | PROJECT |
| `quality/originals/second_reviewer_example.sh` | 2 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4` | TEMP |
| `quality/originals/second_reviewer_example.sh` | 2 | `/c/Users/justi/AppData/Local/Programs/Python/Python313/python.exe` | VENV |
| `quality/originals/six_frames_sheet.py` | 6 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/final` | TEMP |
| `quality/originals/six_frames_sheet.py` | 6 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/final_B` | TEMP |
| `quality/originals/six_frames_sheet.py` | 12 | `C:/Windows/Fonts/segoeuib.ttf` | FONT |
| `quality/originals/sound_words_ep2.py` | 29 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/S7/v2/ep1_full_mix.wav` | TEMP |
| `quality/originals/sound_words_ep2.py` | 29 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/S7/v2/ep1_music_sfx.wav` | TEMP |
| `quality/originals/sound_words_ep3.py` | 3 | `D:/AI slop for claude/studio/build/ep03/audio/` | PROJECT |
| `quality/originals/verify_assembly_ep1.py` | 4 | `D:/AI slop for claude/samples/ep1_clips_v3` | PROJECT |
| `quality/originals/voice_takes_words.py` | 4 | `D:/AI slop for claude/VoiceStudio/out/` | VOICE |
| `quality/originals/voice_takes_words.py` | 4 | `D:/AI slop for claude/VoiceStudio/cache/whisper` | VOICE |
| `setup_and_render/queue/cpu.sh` | 2 | `D:/AI slop for claude/render_work/tmp` | WORK |
| `setup_and_render/queue/cpu.sh` | 2 | `D:/AI slop for claude/render_work/tmp` | WORK |
| `setup_and_render/queue/gpu.sh` | 2 | `D:/AI slop for claude/render_work/tmp` | WORK |
| `setup_and_render/queue/gpu.sh` | 2 | `D:/AI slop for claude/render_work/tmp` | WORK |
| `setup_and_render/queue/gpu.sh` | 4 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4}` | TEMP |
| `setup_and_render/studio_farm/config.example.json` | 2 | `D:/brick/venv/Scripts/python.exe` | EXAMPLE |
| `setup_and_render/studio_farm/config.example.json` | 3 | `C:/Windows/System32/OpenSSH/` | PROGRAM |
| `setup_and_render/studio_farm/config.example.json` | 6 | `/Applications/Blender.app/Contents/MacOS/Blender` | MACBLENDER |
| `sound_and_captions/examples/ep02.json` | 43 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s1/graded` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 45 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s1/` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 46 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s1_` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 62 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s2/graded` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 64 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s2/` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 65 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s2_` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 82 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s3/graded` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 84 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s3/` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 85 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s3_` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 103 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s4a/graded` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 105 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s4a/` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 106 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s4a_` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 121 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s4b/graded` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 123 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s4b/` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 124 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s4b_` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 140 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s4c/graded` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 142 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s4c/` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 143 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s4c_` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 158 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s5a/graded` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 160 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s5a/` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 161 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s5a_` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 178 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s5b/graded` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 180 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s5b/` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 181 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s5b_` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 195 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s5c/graded` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 197 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s5c/` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 198 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s5c_` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 216 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s6/graded` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 218 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s6/` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 219 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s6_` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 234 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s7a/graded` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 236 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s7a/` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 237 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s7a_` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 255 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s7b/graded` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 257 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s7b/` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 258 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s7b_` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 276 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s7c/graded` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 278 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s7c/` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 279 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s7c_` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 300 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s8/graded` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 302 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s8/` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 303 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s8_` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 321 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s9a/graded` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 323 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s9a/` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 324 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s9a_` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 341 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals/s9b/graded` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 343 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s9b/` | FRAMES |
| `sound_and_captions/examples/ep02.json` | 344 | `D:/AI slop for claude/render_work/swarm/look4/E2_v3/s9b_` | FRAMES |
| `sound_and_captions/scripts/build_audio.py` | 12 | `D:/AI slop for claude/VoiceStudio` | VOICE |
| `sound_and_captions/scripts/build_audio.py` | 12 | `C:/Program Files/Git/bin/bash.exe` | PROGRAM |
| `sound_and_captions/scripts/build_audio.py` | 12 | `C:/Users/justi/AppData/Local/Programs/Python/Python313/python.exe` | VENV |
| `sound_and_captions/scripts/build_audio.py` | 42 | `C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/gpu.sh` | TEMP |
| `sound_and_captions/scripts/lib/finish_kit.py` | 24 | `C:/Users/justi/OneDrive/Desktop/AI slop for claude/quality_benchmark` | BENCH |
| `sound_and_captions/scripts/lib/finish_kit.py` | 76 | `C:/Windows/Fonts/` | FONT |
| `sound_and_captions/scripts/lib/finish_kit.py` | 76 | `/System/Library/Fonts/Supplemental/` | FONT |
| `sound_and_captions/scripts/lib/tts_local.py` | 3 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `story_and_publishing/covers/code/cover_first_style.py` | 3 | `C:/Users/justi/OneDrive/Desktop/AI slop for claude/samples/thumbnails` | PROJECT |
| `story_and_publishing/covers/code/cover_first_style.py` | 4 | `C:/Windows/Fonts/impact.ttf` | FONT |
| `story_and_publishing/covers/code/cover_scene2.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4` | WORK |
| `story_and_publishing/covers/code/text.py` | 3 | `C:/Windows/Fonts/impact.ttf` | FONT |
| `studio/pipeline/machine.example.json` | 13 | `D:/AI slop for claude` | PROJECT |
| `studio/pipeline/machine.example.json` | 13 | `D:/AI slop for claude` | PROJECT |
| `studio/pipeline/machine.example.json` | 25 | `D:/AI slop for claude/VoiceStudio` | VOICE |
| `studio/pipeline/machine.example.json` | 26 | `D:/AI slop for claude/VoiceStudio/venv/Scripts/python.exe` | VOICE |
| `studio/pipeline/machine.example.json` | 29 | `C:/Program Files/Git/bin/bash.exe` | PROGRAM |
| `studio/pipeline/lib/finish_kit.py` | 76 | `C:/Windows/Fonts/` | FONT |
| `studio/pipeline/lib/finish_kit.py` | 76 | `/System/Library/Fonts/Supplemental/` | FONT |
| `studio/pipeline/lib/machine.py` | 40 | `D:/old` | OTHER |
| `studio/pipeline/tests/run_tests.py` | 153 | `D:/AI slop for claude` | PROJECT |
| `studio/render/base_older/brick_engine.py` | 722 | `C:/Windows/Fonts/georgiab.ttf` | FONT |
| `studio/render/base_older/brick_engine.py` | 722 | `C:/Windows/Fonts/timesbd.ttf` | FONT |
| `studio/render/covers/cover.py` | 3 | `C:/Users/` | OTHER |
| `studio/render/covers/cover.py` | 4 | `C:/Windows/Fonts/impact.ttf` | FONT |
| `studio/render/covers/crop.py` | 3 | `C:/Users/` | OTHER |
| `studio/render/kits/finish_kit.py` | 24 | `C:/Users/` | OTHER |
| `studio/render/kits/finish_kit.py` | 76 | `C:/Windows/Fonts/` | FONT |
| `studio/render/kits/finish_kit.py` | 76 | `/System/Library/Fonts/Supplemental/` | FONT |
| `studio/render/kits/props_kit.py` | 15 | `C:/Windows/Fonts/` | FONT |
| `studio/render/kits/set_tex.py` | 5 | `C:/Windows/Fonts/` | FONT |
| `studio/render/kits/texb.py` | 10 | `C:/Windows/Fonts/` | FONT |
| `studio/render/kits/texb.py` | 160 | `C:/Windows/Fonts/comicbd.ttf` | FONT |
| `studio/render/look/ep3.py` | 3 | `C:/Users/` | OTHER |
| `studio/render/tools/cpu.sh` | 2 | `D:/AI slop for claude/render_work/tmp` | WORK |
| `studio/render/tools/cpu.sh` | 2 | `D:/AI slop for claude/render_work/tmp` | WORK |
| `studio/render/tools/farm.py` | 4 | `C:/Users/` | OTHER |
| `studio/render/tools/farm.py` | 4 | `C:/Windows/System32/OpenSSH/` | PROGRAM |
| `studio/render/tools/farm.py` | 17 | `/Applications/Blender.app/Contents/MacOS/Blender` | MACBLENDER |
| `studio/render/tools/final3.py` | 7 | `C:/Users/` | OTHER |
| `studio/render/tools/final3.py` | 8 | `D:/AI slop for claude/render_work/tmp` | WORK |
| `studio/render/tools/final3.py` | 57 | `D:/` | DRIVE |
| `studio/render/tools/final3.py` | 146 | `C:/Program Files/Git/bin/bash.exe` | PROGRAM |
| `studio/render/tools/gpu.sh` | 2 | `D:/AI slop for claude/render_work/tmp` | WORK |
| `studio/render/tools/gpu.sh` | 2 | `D:/AI slop for claude/render_work/tmp` | WORK |
| `studio/render/tools/gpu.sh` | 4 | `C:/Users/` | OTHER |
| `studio/render/tools/still_mac.sh` | 4 | `/c/Users/` | OTHER |
| `studio/render/tools/still_mac.sh` | 4 | `/c/Windows/System32/OpenSSH` | PROGRAM |
| `studio/render/tools/still_mac.sh` | 8 | `/Applications/Blender.app/Contents/MacOS/Blender` | MACBLENDER |
| `studio/render/tools/still_mac.sh` | 8 | `$HOME/$W/$id.blend` | OTHER |
| `studio/render/tools/still_mac.sh` | 8 | `$HOME/$W/$id.png` | OTHER |
| `studio/render/tools/to_d.py` | 5 | `C:/Users/` | OTHER |
| `studio/render/tools/to_d.py` | 5 | `D:/AI slop for claude/render_work/swarm` | WORK |
| `studio/voice/act_line.py` | 4 | `D:/private/angry.wav` | VOICE |
| `studio/voice/voicelib.py` | 193 | `C:/Program Files/Git/bin/bash.exe` | PROGRAM |
| `studio/voice/tests/run_tests.py` | 141 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `studio/voice/tests/run_tests.py` | 141 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream` | WORK |
| `voice/originals/listen.py` | 4 | `D:/AI slop for claude/render_work/tools` | WORK |
| `voice/originals/tts_local.py` | 3 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `voice/originals/REJECTED_high_pitched_shouting/angry_refs.py` | 2 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `voice/originals/REJECTED_high_pitched_shouting/angry_refs.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream` | WORK |
| `voice/originals/REJECTED_high_pitched_shouting/clone.py` | 2 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `voice/originals/REJECTED_high_pitched_shouting/clone.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream` | WORK |
| `voice/originals/REJECTED_high_pitched_shouting/clone.py` | 28 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/sound/voices/{x}.wav` | VOICE |
| `voice/originals/REJECTED_high_pitched_shouting/design.py` | 2 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `voice/originals/REJECTED_high_pitched_shouting/design.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream` | WORK |
| `voice/originals/REJECTED_high_pitched_shouting/fast.py` | 2 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `voice/originals/REJECTED_high_pitched_shouting/fast.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream` | WORK |
| `voice/originals/REJECTED_high_pitched_shouting/mix.py` | 2 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `voice/originals/REJECTED_high_pitched_shouting/mix.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream` | WORK |
| `voice/originals/REJECTED_high_pitched_shouting/s5.py` | 2 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `voice/originals/REJECTED_high_pitched_shouting/s5.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream` | WORK |
| `voice/originals/shouting_ep3/alt.py` | 2 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `voice/originals/shouting_ep3/alt.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream` | WORK |
| `voice/originals/shouting_ep3/alt5.py` | 2 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `voice/originals/shouting_ep3/alt5.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream` | WORK |
| `voice/originals/shouting_ep3/clar.py` | 2 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3` | WORK |
| `voice/originals/shouting_ep3/cmp.py` | 2 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3` | WORK |
| `voice/originals/shouting_ep3/cut_samples.py` | 2 | `D:/AI slop for claude/samples/ep3_mad_voice/` | PROJECT |
| `voice/originals/shouting_ep3/hybkit.py` | 1 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/` | WORK |
| `voice/originals/shouting_ep3/loud.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3` | WORK |
| `voice/originals/shouting_ep3/own.py` | 2 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `voice/originals/shouting_ep3/own.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream` | WORK |
| `voice/originals/shouting_ep3/own2.py` | 2 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `voice/originals/shouting_ep3/own2.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream` | WORK |
| `voice/originals/shouting_ep3/ownvc.py` | 2 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `voice/originals/shouting_ep3/ownvc.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream` | WORK |
| `voice/originals/shouting_ep3/ownvc2.py` | 2 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `voice/originals/shouting_ep3/ownvc2.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream` | WORK |
| `voice/originals/shouting_ep3/ownvc3.py` | 2 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `voice/originals/shouting_ep3/ownvc3.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream` | WORK |
| `voice/originals/shouting_ep3/ownvc3.py` | 7 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/mad_vc/cbg/` | WORK |
| `voice/originals/shouting_ep3/ownvc4.py` | 2 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `voice/originals/shouting_ep3/ownvc4.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream` | WORK |
| `voice/originals/shouting_ep3/ownvc4.py` | 7 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/mad_vc/` | WORK |
| `voice/originals/shouting_ep3/ownx.py` | 2 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `voice/originals/shouting_ep3/ownx.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream` | WORK |
| `voice/originals/shouting_ep3/pre.py` | 5 | `~/.cache/brick-sitcom/chatterbox/venv/Lib/site-packages` | MODELS |
| `voice/originals/shouting_ep3/vc.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream` | WORK |
| `voice/originals/shouting_ep3/vc.py` | 3 | `~/.cache/brick-sitcom/chatterbox/model` | MODELS |
| `voice/originals/shouting_ep3/vc.py` | 4 | `D:/AI slop for claude/VoiceStudio/voices/leo/voice.wav` | VOICE |
| `voice/originals/shouting_ep3/vc_cb.py` | 4 | `~/.cache/brick-sitcom/chatterbox/model` | MODELS |
| `voice/originals/shouting_ep3/vc_gpu.py` | 4 | `~/.cache/brick-sitcom/chatterbox/model` | MODELS |
| `voice/originals/shouting_ep3/vc_grid.py` | 3 | `~/.cache/brick-sitcom/chatterbox/model` | MODELS |
| `voice/originals/shouting_ep3/vc_grid.py` | 3 | `D:/AI slop for claude/VoiceStudio/voices/leo/voice.wav` | VOICE |
| `voice/originals/shouting_ep3_mix/build_mad.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/mad_mix` | VOICE |
| `voice/originals/shouting_ep3_mix/build_mad.py` | 3 | `D:/AI slop for claude/studio/scripts` | PROJECT |
| `voice/originals/shouting_ep3_mix/build_mad.py` | 3 | `D:/AI slop for claude/studio/scripts/lib` | PROJECT |
| `voice/originals/shouting_ep3_mix/lines1.py` | 2 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3` | WORK |
| `voice/originals/shouting_ep3_mix/lock.py` | 2 | `D:/AI slop for claude/studio` | PROJECT |
| `voice/originals/shouting_ep3_mix/lock.py` | 2 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/mad_mix` | VOICE |
| `voice/originals/shouting_ep4_UNREVIEWED/ep4leo.py` | 2 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `voice/originals/shouting_ep4_UNREVIEWED/ep4leo.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/leo_voice` | WORK |
| `voice/originals/shouting_ep4_UNREVIEWED/ep4leo2.py` | 2 | `D:/AI slop for claude/VoiceStudio/scripts` | VOICE |
| `voice/originals/shouting_ep4_UNREVIEWED/ep4leo2.py` | 3 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/leo_voice` | WORK |
| `voice/originals/shouting_ep4_UNREVIEWED/refs.py` | 1 | `D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream` | WORK |
| `voice/originals/shouting_ep4_UNREVIEWED/refs.py` | 2 | `D:/AI slop for claude/render_work/swarm/look4/E4_v3/leo_voice/` | WORK |
| `voice/originals/voicestudio/check2.py` | 3 | `D:/AI slop for claude/VoiceStudio/scripts/common.py` | VOICE |
| `voice/originals/voicestudio/check2.py` | 3 | `D:/AI slop for claude/VoiceStudio/scripts/common.py` | VOICE |
| `voice/originals/voicestudio/check2.py` | 4 | `D:/AI slop for claude/VoiceStudio/cache/whisper` | VOICE |
| `voice/originals/voicestudio/check2.py` | 7 | `D:/AI slop for claude/VoiceStudio/takes/{t}.wav` | VOICE |
| `voice/originals/voicestudio/check_acted.py` | 3 | `D:/AI slop for claude/VoiceStudio/cache/whisper` | VOICE |
| `voice/originals/voicestudio/check_acted.py` | 4 | `~/.cache/whisper` | MODELS |
| `voice/originals/voicestudio/check_acted.py` | 4 | `~/.cache/whisper` | MODELS |
| `voice/originals/voicestudio/check_acted.py` | 5 | `D:/AI slop for claude/story_research/voices/Booth` | VOICE |
| `voice/originals/voicestudio/check_acted.py` | 6 | `D:/AI slop for claude/VoiceStudio/takes/acted/` | VOICE |
| `voice/originals/voicestudio/check_any.py` | 3 | `D:/AI slop for claude/VoiceStudio/cache/whisper` | VOICE |
| `voice/originals/voicestudio/check_lines.py` | 4 | `D:/AI slop for claude/VoiceStudio/out/` | VOICE |
| `voice/originals/voicestudio/check_lines.py` | 4 | `D:/AI slop for claude/VoiceStudio/cache/whisper` | VOICE |
| `voice/originals/voicestudio/check_mom.py` | 3 | `D:/AI slop for claude/VoiceStudio/out/ep1/3b_mom` | VOICE |
| `voice/originals/voicestudio/common.py` | 3 | `D:/AI slop for claude/voice_check` | PROJECT |
| `voice/originals/voicestudio/env.sh` | 2 | `D:/AI slop for claude/VoiceStudio` | VOICE |
| `voice/originals/voicestudio/like.py` | 6 | `~/.cache/brick-sitcom/chatterbox/model/ve.safetensors` | MODELS |
| `voice/originals/voicestudio/vc.py` | 5 | `~/.cache/brick-sitcom/chatterbox/model` | MODELS |
