"""The user's four directing rules, filled in per scene: (hero and where the light moves, contact sound, payoff line, face the camera ends on)."""
D={
'ep01_sceneA':("Leo, then Gary at the door, then Servo","metal pitcher clanks, ice clinks in the glass","The word!","Leo"),
'ep01_sceneB':("Mia, then Chef Bao in the window, then Leo's laptop glow, then Gary in the dark","tray rattles as Leo catches it, knuckles crack","Is my order also in Yale?","Gary"),
'ep02_sceneA':("Leo's napkins, then Mom's flashcard, then Nai Nai's dumplings","pencil scratches, plate slides on wood","You want batteries.","Servo"),
'ep02_sceneB':("Leo's stack of plates, then his exam paper, then his phone","plates clatter, clock ticks, sneakers land on the floor","I did it!","Leo"),
'ep03_sceneA':("the blank laptop page, then the paper balls, then Chef Bao's window","forehead thumps on wood, paper crunches underfoot","All of them.","Chef Bao"),
'ep03_sceneB':("the old photo, then young Nai Nai, then Leo's keyboard","photo slides on wood, wok clangs, final key clacks","Done!","Leo"),
'ep04_sceneB':("Mr. Whitfield, then the dumplings, then Leo's finger on the trackpad","plate taps the table, trackpad clicks","That's my boy!","Leo"),
'ep05_sceneA':("the shiny table, then Nai Nai, then Leo's face","cloth squeaks on wood, trackpad clicks","I can't look.","Leo"),
'ep05_sceneB':("Leo, then the old photo, then the pennant","hands slap the table as he jumps, tape presses on wood","I got in!","Leo"),
'ep06_sceneA':("the suitcase, then Mom's flashcard, then the bow tie box","suitcase latch snaps, gift box lid pops","We have no onions!","Mom"),
'ep06_sceneB':("the photo on the wall, then the book stacks, then the phone screen","tape presses on stone, suitcase pops open, books thud","Servo?!","Leo"),
'ep06_sceneC':("Leo in the doorway, then the round table, then the pennant","door bell jingles, paper bag crinkles, teacups clink","Then yours starts now.","Mia"),
}
def direct(i):
    l,s,p,f=D[i]
    return (f' Directing: every move eases in and out, with a small wind-up before each jump, turn or throw; hair, jacket and steam settle a moment late. One bright spot at a time, everything else at least twice as dark: light {l}, and the light moves there just before the story does. '
            f'Sounds land exactly on contact: {s}. Half a second of silence just before "{p}" Camera starts wide on the whole scene, arrives just after each action, and ends close on {f}\'s face.')
