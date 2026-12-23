# GRANDMA (GRANDMA): character forge pack

Do the stages in order. Approve each one before the next, because each stage uses the images approved before it:
`python scripts/character_forge.py add GRANDMA <stage> <downloaded file>`

The images to attach are copied into `refs_in/` each time this pack is written. If `refs_in/` is missing (e.g. after unzipping), run `python scripts/character_forge.py pack GRANDMA` again.

## 01 hero (approved)
- Model: nano_banana_pro  aspect_ratio=3:4 resolution=2k
- Attach: sheet_A.png
- Prompt: `01_hero.txt`
- Check before approving:
  - [ ] Matches the lineup sheet design (hair shape, every colour, every garment)
  - [ ] C-claw hands, printed face, no nose unless the DNA says so
  - [ ] Clean beige background, whole body in frame, nothing cropped

## 02 turnaround (approved)
- Model: nano_banana_pro  aspect_ratio=21:9 resolution=4k
- Attach: hero.png, sheet_A.png
- Prompt: `02_turnaround.txt`
- Check before approving:
  - [ ] All 5 views are the same figure (count the buttons, stripes, hair locks)
  - [ ] Back of the hair and clothing look intentional
  - [ ] Same height in every view; feet on one line

## 03 expressions (approved)
- Model: nano_banana_pro  aspect_ratio=1:1 resolution=4k
- Attach: hero.png, turnaround.png
- Prompt: `03_expressions.txt`
- Check before approving:
  - [ ] Only the face print changes between cells
  - [ ] Every expression reads at thumbnail size
  - [ ] Glasses/moustache/blush stay where the DNA says

## 04 actions (approved)
- Model: nano_banana_pro  aspect_ratio=16:9 resolution=4k
- Attach: hero.png, turnaround.png
- Prompt: `04_actions.txt`
- Check before approving:
  - [ ] Limbs move like a toy (shoulder/hip only)
  - [ ] Props held in the C-claw, not with fingers
  - [ ] Outfit identical in all 6 cells

## 05 details (approved)
- Model: nano_banana_pro  aspect_ratio=1:1 resolution=4k
- Attach: hero.png, turnaround.png
- Prompt: `05_details.txt`
- Check before approving:
  - [ ] Materials read correctly (denim / knit / tweed / glossy plastic)
  - [ ] Small parts match: buttons, stripes, ties, buttons count

## 06 lineup
- Model: nano_banana_pro  aspect_ratio=21:9 resolution=4k
- Attach: hero.png, turnaround.png, sheet_A.png, sheet_B.png
- Prompt: `06_lineup.txt`
- Check before approving:
  - [ ] Height matches the DNA build.height
  - [ ] Style matches the existing cast (no one looks like a different toy line)

## 07 test_clip
- Model: seedance_2_5  mode=omni_reference duration=8 aspect_ratio=16:9 resolution=480p (draft; finalize only if it passes) generate_audio=True
- Attach: turnaround.png, expressions.png, hero.png, details.png + audio voice.wav
- Prompt: `07_test_clip.txt`
- Check before approving:
  - [ ] Back view during the turn still matches the turnaround
  - [ ] Face print stays printed (no realistic mouth)
  - [ ] Voice fits; mouth moves with speech
  - [ ] No drift into anything in the Never list

## 08 voice (approved)
- Model: none (local file)  
- Attach: sheet_A.png
- Prompt: `08_voice.txt`
- Check before approving:
  - [ ] 5-10 s, one speaker, no music, no room noise
