"""post3.py : grades for Episode 3, made with post.py's method and own numbers (post.py itself stays untouched). grade(src, dst, level=morning|evening|night|kitchen|screen)"""
import post
K = dict(morning=dict(bloom=.34, wide=.08, knee=.84, s=.15, sat=1.0, cool=.010, lift=.012, vig=.14, grain=0.), evening=post.K["look"], night=dict(post.K["look"], vig=.30), kitchen=post.K["look"], screen=dict(bloom=.2, wide=0., knee=.9, s=.08, sat=1.0, cool=0., lift=.01, vig=.10, grain=0.))
def grade(src, dst, level="morning", seed=0):
    post.K["_e3"] = K[level]; post.grade(src, dst, "_e3", seed)
