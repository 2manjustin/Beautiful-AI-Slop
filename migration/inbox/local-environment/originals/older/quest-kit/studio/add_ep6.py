import json,os,re
os.chdir(os.path.dirname(os.path.abspath(__file__))); K='../kit/yale-quest-kit/'
p=json.load(open(K+'series_plan.json',encoding='utf-8'))
S=[
('LEO NAINAI','Packing day. Leo tries to close a suitcase stuffed with takeout boxes. Nai Nai adds one more.','LEO: "How many dumplings fit in one suitcase?" NAI NAI: "All of them."','INVENTORY FULL  DUMPLINGS x99'),
('LEO MOM','Mom holds up one last flashcard and hides a tear behind it.','MOM: "Pop quiz! Homesick." LEO: "Missing the best table in the house."','FINAL FLASHCARD  COMBO x100'),
('LEO WHITFIELD','Mr. Whitfield hands Leo a small gift box with a red bow tie like his own.','WHITFIELD: "Every Yale man needs one, son." LEO: "I won\'t let you down."','ITEM RECEIVED: LUCKY BOW TIE'),
('LEO','Dorm room, first night. Leo tapes the old four-table photo to the wall, exactly the way he once taped up the pennant.','LEO: "There. Now it\'s home."','NEW MAP: FRESHMAN DORM'),
('LEO','Leo buried in thick books at his dorm desk, late at night. He eats a dumpling and sits up straight.','LEO: "Brain food. Okay. Let\'s do this."','BUFF: +10 FOCUS'),
('LEO MOM NAINAI','Video call: Mom and Nai Nai squeeze into the phone screen.','MOM: "Leo! Table six misses you!" LEO: "Tell table six I\'m coming home."','SIDE QUEST: CALL HOME'),
('LEO MOM NAINAI WHITFIELD','Winter break. Leo walks through the restaurant door in falling snow and everyone cheers.','LEO: "I\'m home!" NAI NAI: "You are late. The dumplings are hot."','PARTY REUNITED'),
('LEO MOM NAINAI WHITFIELD','Everyone eats together around one big round table, the whole party from every episode.','WHITFIELD: "To four tables and one wok." MOM: "And one Leo."','HOPE: MAX'),
('LEO','Mia looks up at the pennant on the pillar. Leo straightens it, just like in the very first scene, and hands her the tape.','MIA: "I want a quest too." LEO: "Then yours starts now."','NEW PLAYER JOINED: MIA'),
]
N={'LEO':'Leo','MOM':'Mom','NAINAI':'Nai Nai','WHITFIELD':'Mr. Whitfield'}
ep={'number':6,'title':'New Quest: Freshman Year','progress_start':100,'progress_end':100,'logline':'Leo leaves home, finds his feet, and comes back to the pennant where it all began.',
 'shots':[{'id':f'shot{i:02}','characters':c.split(),'description':d,'dialogue':q,'hud':h,'prompt':d+' Dialogue: '+q} for i,(c,d,q,h) in enumerate(S,1)]}
p['episodes']=[e for e in p['episodes'] if e['number']!=6]+[ep]
p['finale_text']='THE PARTY IS ALWAYS HOME'
json.dump(p,open(K+'series_plan.json','w',encoding='utf-8'),indent=2,ensure_ascii=False)
m=open(K+'make_series.py',encoding='utf-8').read(); old='"NEW QUEST UNLOCKED: SURVIVE FRESHMAN YEAR" if pct'
if old in m: open(K+'make_series.py','w',encoding='utf-8').write(m.replace(old,'plan.get("finale_text", "NEW QUEST UNLOCKED: SURVIVE FRESHMAN YEAR") if pct'))
L=open('long_scenes.py',encoding='utf-8').read()
L=L.replace('\'Scene 1 (0-9s): Mom, in her red apron, leans out','\'Scene 1 (0-9s): this continues the moment after Leo taped the pennant to the wooden pillar; he stands by it smiling proudly with eyes closed. Mom, in her red apron, leans out').replace('Leo, by the pillar with the pennant, spins around, says','Leo snaps out of it, spins around, says')
new=""" ('ep06_sceneA', 29, 'shot01 shot02 shot03',
  'Scene 1 (0-10s): packing day in the restaurant. Leo sits on a suitcase overstuffed with white takeout boxes, trying to close it, and asks, "How many dumplings fit in one suitcase?" Nai Nai calmly adds one more box: "All of them." '
  'Scene 2 (10-19s): Mom holds up one last flashcard, smiling with teary eyes: "Pop quiz! Homesick." Leo answers softly, "Missing the best table in the house." Mom gives him a proud pat on the shoulder. '
  'Scene 3 (19-29s): Mr. Whitfield hands Leo a small gift box with a red bow tie inside and says, "Every Yale man needs one, son." Leo holds it up, honored: "I won\\'t let you down."'),
 ('ep06_sceneB', 29, 'shot04 shot05 shot06',
  'This takes place in a cozy college dorm room at night with stone gothic windows, a desk lamp and a bed, in the same toy style. Scene 1 (0-9s): Leo tapes an old faded photo of a small restaurant to the dorm wall, steps back, smiles with eyes closed and says, "There. Now it\\'s home." '
  'Scene 2 (9-18s): later, Leo is buried behind tall stacks of thick books at his desk, exhausted. He eats a steaming dumpling, sits up straight and says, "Brain food. Okay. Let\\'s do this." '
  'Scene 3 (18-29s): Leo holds up his phone on a video call; Mom and Nai Nai squeeze into its screen. Mom calls, "Leo! Table six misses you!" Leo laughs: "Tell table six I\\'m coming home."'),
 ('ep06_sceneC', 30, 'shot07 shot08 shot09',
  'Scene 1 (0-9s): snowy evening. The restaurant door opens and Leo steps in with a suitcase, wearing a red bow tie, and calls, "I\\'m home!" Everyone cheers. Nai Nai, hands on hips, smiling: "You are late. The dumplings are hot." '
  'Scene 2 (9-19s): Leo, Mom, Nai Nai, Mr. Whitfield and cooks in white hats share dinner around one big round table. Mr. Whitfield raises his teacup: "To four tables and one wok." Mom adds warmly, "And one Leo." All raise their cups. '
  'Scene 3 (19-30s): Mia, a little blocky toy girl with pigtails and a yellow sweater, looks up at the pennant on the wooden pillar and says, "I want a quest too." Leo straightens the pennant with a smile, hands her a roll of tape and says, "Then yours starts now." Slow pull-back on the glowing restaurant.'),
]
DONE ="""
if 'ep06_sceneA' not in L: L=L.replace(']\nDONE =',new,1)
if 'scenes.json' not in L: L=L.replace("print('problems:'","json.dump([dict(id=i,sec=s,shots=h.split(),windows=[[int(a),int(b)] for a,b in re.findall(r'\\((\\d+)-(\\d+)s\\)',a)]) for i,s,h,a in sorted(SCENES)],open(f'{KIT}/prompts/long/scenes.json','w'),indent=1)\nprint('problems:'")
L=L.replace('enumerate(SCENES, 1)','enumerate(sorted(SCENES), 1)')
open('long_scenes.py','w',encoding='utf-8').write(L)
