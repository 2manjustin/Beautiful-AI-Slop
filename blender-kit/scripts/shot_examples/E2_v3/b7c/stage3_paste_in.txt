    # ---- Episode 2 V3: s3 and s6 (own staging, timer and sponge from E2_v3/props.py on their fixed places)
    if w in ("s3", "s6"):
        import props as P3; P3.install()
        leo, lp = seat(-6, (-.35, -.1), "flat"); tm = P3.put("red_timer", id="timer0"); sp = P3.put("wet_sponge", wet=True)
    if w == "s3":
        P3.timer_set(tm, "00:00"); P3.timer_dial(tm, 0); A.look_at(leo, V(.6, -.3, 2.6), body_=0); shot((1.75, -4.65, 4.15), (.25, 1.1, 2.90), 42, [leo], focus=V(.2, 1.0, 2.9), fst=1.6)
    if w == "s6":
        P3.timer_set(tm, "08:55"); P3.timer_dial(tm, 9); A.look_at(leo, V(.7, -5.4, 3.8), body_=0); shot((.95, -5.5, 3.80), (.18, 1.2, 3.08), 47, [leo], focus=V(.2, .4, 3.0), fst=1.6)
