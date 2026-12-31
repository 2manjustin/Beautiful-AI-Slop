import json, os
FPS = 30; J = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/plan.json"))
def info(s): return tuple(J[s])
