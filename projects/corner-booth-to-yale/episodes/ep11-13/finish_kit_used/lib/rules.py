"""rules.py: every number and word list of the user's guide of 2026-12-27 in one place (Episode 11 and later). Pixels are for 1080x1920."""
import re
W, H, FPS = 1080, 1920, 30
# boxes: x0, y0, x1, y1
CAPTION = (80, 1220, 880, 1420); HEADLINE = (90, 220, 990, 340); HEADLINE_TO = 3.5
HUD_X = (80, 1000); HUD_Y = (220, 295); HUD_Y_HEADLINE = (355, 425)      # the second row while the headline shows; a quarter bigger since 2026-12-28 (user)
COLORS = dict(leo="#FFFFFF", mom="#FFD400", side="#00E5FF", yell="#FF3B30")
WORDS_MAX = 4; HEADLINE_WORDS = (3, 7)
# sound
LUFS, PEAK, LRA = -14., -1.5, 7.; ROOM_DB = -29.; ROOM_LIFT = 3.; ROOM_DUCK = -4.; UNDER = -22.; OVER = 6.      # room tone, louder by ROOM_LIFT while the music is off, a little lower under words; OVER: a voice stays at least this far above everything else; UNDER: background under every line, at most this far below the voice, as a phone plays it
MUSIC_DB = -21.      # level of all music: about 15 dB below a voice while it speaks, as measured in Episodes 4 and 5
TALKERS = {"crowd_murmur"}      # people chatting in the background are left out (user, 2026-12-27)
DUCK_DB = -10.; JCUT = .22
TRIM = .12; GAP_WARN, GAP_FAIL = .4, .8; TAIL_FAIL = .08; HOOK_MUTE = 2.0; TWIST_MUTE = .2
# cartoon sounds are out; the kit plays the right-hand sound instead and says so
BANNED = dict(cartoon_pop="phone_tap", pop_rain="tap_rain", whistle_fade="air_swish", slide_whistle="air_swish", boing="binder_thud", bubble_pop="phone_tap", soup_bubble="water")
IMPACT = {"vine_boom", "tack_thwack", "tray_clang", "tray_crash", "door_bang", "book_smack", "button_slam", "binder_thud", "bags_crash", "punt", "timer_slam", "ice_thud", "table_rattle"}      # these shake the picture
LEADS = {"ding_dong", "door_chime", "door_bang", "locker_creak", "phone_ding", "tray_clang", "tray_crash", "bus_horn", "truck_horn", "horn", "coach_whistle", "sneaker_squeak"}      # these may come in before their picture
SCHOOL_RB = .92      # red to blue of a school picture on average; the restaurant stays warm
# story
RELIEF = 1.5; WPS = 3.0; WORDS = (95, 125); SECONDS = (38., 44.); RESET = 2.5; EGG = (.8, 1.2)
REWIND = re.compile(r"\b(\w+[ -])?(seconds?|minutes?|hours?) (earlier|ago)\b|\brewind\b", re.I)
CTA = re.compile(r"\b(subscribe|follow|like)\b", re.I)
TAG = re.compile(r"\[[^\]]*\]")
def clean(text):
    """caption text without sound tags: sh—[BLEEP]—t becomes S***, [PAUSE] disappears"""
    text = re.sub(r"(\w)\w*[—–-]*\[BLEEP\][—–-]*\w*", r"\1***", text, flags=re.I)
    text = re.sub(r"\[BLEEP\]", "****", text, flags=re.I)
    return re.sub(r"\s+", " ", TAG.sub(" ", text)).replace(" ,", ",").strip().upper()
def nwords(text): return len([w for w in re.split(r"[\s]+|—(?=\w)", text) if re.search(r"\w|\*", w)])
def side(character): return character if character in ("leo", "mom") else "side"
