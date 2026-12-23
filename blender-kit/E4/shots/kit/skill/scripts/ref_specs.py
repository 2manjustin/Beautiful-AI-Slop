"""ref_specs.py — where every body part sits on the approved lineup sheets (approach C: reference-textured figures).

All numbers are SHEET PIXELS on the 1344x756 lineup sheets (assets/sheet_A.png, assets/sheet_B.png).
figure_ref.py builds each part at exactly that size/position (K world units per pixel, feet at `ground`)
and front-projects the sheet onto it, so the front view reproduces the sheet.

rect = (x0, x1, y0, y1).  arm = (top_cx, top_y, bot_cx, bot_y, width).  hand = (x0, x1, y0, y1)
face   = the printed-face area that is repainted to clean skin and covered by the expression decal
hair   = everything in the head zone (y < neck) that is not skin is extruded into a hair/hat solid
arm_tex: "sheet" (project the sheet), "mirror" (use the other arm's pixels mirrored), "flat" (sampled colour)
"""
K = 0.0092  # world units per sheet pixel (Leo: hips at ~1.6, head top ~4.8)

SPECS = {
    "TEEN": dict(sheet="A", crop=(25, 140, 360, 560), ground=676, cx=206,
                 head=(141, 271, 200, 318), face=(146, 266, 226, 314), neck=318, brows=[(171, 194, 228.5, 235), (211, 233, 228.5, 235)],
                 torso=(122, 290, 319, 500), taper=1.0,
                 armL=(84, 321, 84, 482, 74), armR=(323, 321, 323, 482, 80),
                 handL=(46, 121, 478, 526), handR=(289, 365, 478, 526),
                 legs=(124, 290, 500, 676), gap=8, shoe=(640, 120, 292),
                 hair_back=True, nape=300, cols={"shoe": "#4F79B5"}, skin="#F2C29B", hair_tint=0.32, hair="#141417"),
    "MOM": dict(sheet="A", crop=(365, 140, 320, 550), ground=676, cx=528,
                head=(467, 589, 196, 318), face=(470, 586, 226, 316), neck=318,
                torso=(450, 605, 320, 487), taper=1.0,
                armL=(414, 322, 413, 474, 74), armR=(637, 322, 638, 474, 68),
                handL=(375, 448, 472, 526), handR=(611, 678, 472, 526),
                legs=(447, 607, 487, 676), gap=10, shoe=(640, 445, 608),
                hair_back=True, nape=318, skin="#F2C29B", hair_tint=0.32, hair="#141417"),
    "GRANDMA": dict(sheet="A", crop=(680, 195, 295, 495), ground=676, cx=828,
                    head=(767, 890, 262, 386), face=(770, 887, 272, 382), neck=386,
                    torso=(752, 906, 386, 526), taper=0.6,
                    armL=(758, 398, 722, 512, 50), armR=(898, 398, 932, 512, 50),
                    handL=(690, 742, 512, 572), handR=(912, 970, 512, 572),
                    legs=(752, 902, 526, 676), gap=6, shoe=(650, 752, 902),
                    hair_back=True, nape=362, skin="#EDBE98", hair="#9C9A95"),
    "GRANDPA": dict(sheet="A", crop=(970, 145, 335, 545), ground=676, cx=1137,
                    head=(1071, 1201, 196, 318), face=(1078, 1196, 226, 316), neck=318,
                    torso=(1055, 1221, 320, 500), taper=1.0,
                    armL=(1018, 322, 1018, 478, 76), armR=(1254, 322, 1254, 478, 68),
                    handL=(980, 1052, 476, 526), handR=(1224, 1298, 476, 526),
                    legs=(1052, 1221, 500, 676), gap=8, shoe=(640, 1050, 1222),
                    hair_back=True, nape=280, skin="#EDBE98", hair="#D5D3CF"),
    "MR_WU": dict(sheet="B", crop=(50, 170, 315, 520), ground=676, cx=205,
                  head=(142, 270, 181, 321), face=(147, 266, 198, 318), neck=321,
                  torso=(122, 288, 322, 501), taper=1.0,
                  armL=(91, 324, 91, 472, 62), armR=(320, 324, 320, 472, 74),
                  handL=(59, 112, 470, 532), handR=(294, 356, 470, 532),
                  legs=(122, 290, 501, 676), gap=8, shoe=(642, 120, 292),
                  hair_back=False, nape=262, skin="#EDBE98", hair="#6B4A32"),
    "CHEF": dict(sheet="B", crop=(360, 110, 406, 580), ground=676, cx=560,
                 head=(487, 621, 178, 312), face=(498, 612, 196, 310), neck=312,
                 torso=(460, 660, 310, 470), taper=1.0,
                 armL=(426, 312, 426, 462, 68), armR=(694, 312, 694, 462, 68),
                 handL=(400, 452, 460, 510), handR=(668, 720, 460, 510),
                 legs=(462, 658, 470, 676), gap=12, shoe=(640, 452, 660),
                 arm_tex="flat", hair_x=(470, 640), cols={"legs": "#1A1A1D", "handR": "#F0BE94"}, hair_back=False, nape=252, skin="#F0BE94", hair="#141414"),
    "GIRL": dict(sheet="B", crop=(975, 270, 305, 420), ground=676, cx=1142,
                 head=(1076, 1207, 330, 458), face=(1080, 1204, 366, 455), neck=458,
                 torso=(1078, 1212, 458, 566), taper=1.0,
                 armL=(1056, 462, 1046, 556, 50), armR=(1228, 462, 1238, 556, 50),
                 handL=(1018, 1070, 556, 604), handR=(1214, 1266, 556, 604),
                 legs=(1072, 1210, 566, 676), gap=6, shoe=(636, 1068, 1215),
                 arm_tex="mirror", mirror_from="R", hair_x=(1000, 1280), hair_exclude=[(980, 1048, 372, 470)], hair_back=True, nape=430,
                 skin="#F2C29B", hair_tint=0.32, hair="#141417"),
    "ROBOT": dict(sheet="B", crop=(725, 325, 260, 365), ground=681, cx=854, robot=True,
                  head=(763, 945, 333, 472), screen=(797, 912, 355, 442), face=(797, 912, 355, 442),
                  torso=(775, 935, 476, 600), base=(757, 953, 598, 668), wheels=665,
                  armL=(752, 478, 752, 585, 44), armR=(957, 478, 957, 585, 44), neck=476,
                  skin="#F4F4F2", hair="#F4F4F2", cols={"torso": "#EDECE8", "head": "#EDECE8", "base": "#E6E5E1"}),
}
