import torch, os, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1].as_posix()
REFS='D:/AI slop for claude/voice_check'
LINES={
 'leo':"Every kid has a dream school. Mine is Yale. Every kid has a study desk. Mine... is Booth Four. You cannot out-argue a Chinese mom. You just accept your fate, speedrun forty plates at Mach five, and pray Yale accepts dishwashing as a varsity sport.",
 'mom':"Am I annoying? Tell me. Be honest. Am I an annoying mom? I work twelve hours, I ask one tiny thing, when are you doing the dishes? And suddenly I'm the villain.",
 'grandpa':"Yale is good. Harvard is also good.",
}
REF={'leo':'TEEN','mom':'MOM','grandpa':'GRANDPA'}
DESIGN={
 'leo':"Male, 17 years old, American teenager, light tenor voice. Quick, lively, comedic narration with big pitch movement, strong starts and dry falling endings. Natural and conversational, like talking to a friend.",
 'mom':"Female, late 40s, Chinese American restaurant owner with a light Chinese accent. Sharp, rapid-fire, mock-offended, pitch rising as she builds a guilt trip. Expressive comedic acting, natural speech.",
 'grandpa':"Male, late 70s, Chinese grandfather with a gentle Chinese accent. Low, warm, slightly raspy voice. Calm, slow and deadpan, with a half second pause between the two sentences.",
}
TAKES=3
# ten different Leos: picked by ear, then the winner's clean clip becomes his fixed voice
LEOS=[
 "Male, 17, American teenager, light tenor. Quick, lively comedic narration, big pitch movement, strong starts, dry falling endings.",
 "Male, 16, slightly nasal, nerdy and fast-talking, nervous energy, self-deprecating humor, natural conversational American English.",
 "Male, 18, relaxed and deadpan, dry sarcastic narrator, slightly low and breathy, close to the microphone.",
 "Male, 17, bright and earnest, smiling while he talks, storyteller energy, small laughs under the words.",
 "Male, 17, stressed and exhausted student, a little hoarse, cracking voice, comic desperation building through the speech.",
 "Male, 17, confident sitcom lead, warm mid tenor, crisp comic timing, pauses before punchlines.",
 "Male, 16, youthful, slightly high voice, excitable, rushing and then stopping short for the joke.",
 "Male, 18, casual Californian teenager, loose and playful, talking to a friend on a video call.",
 "Male, 17, Chinese American teenager from New York, quick, wry, streetwise, natural city rhythm.",
 "Male, 17, soft-spoken but animated, thoughtful start and sharp sarcastic finish, intimate voiceover.",
]
def load(name):
    from qwen_tts import Qwen3TTSModel
    return Qwen3TTSModel.from_pretrained(f'{ROOT}/models/{name}',device_map='cuda:0',dtype=torch.bfloat16)
