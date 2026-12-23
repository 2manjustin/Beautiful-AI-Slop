"""voice.py OUT.wav VOICE SPEED "text" : one line with the local Kokoro voice"""
import sys, os, soundfile as sf; from kokoro_onnx import Kokoro
m=os.path.expanduser("~/.cache/brick-sitcom/models"); x,sr=Kokoro(m+"/kokoro-v1.0.onnx",m+"/voices-v1.0.bin").create(sys.argv[4],voice=sys.argv[2],speed=float(sys.argv[3]),lang="en-us"); sf.write(sys.argv[1],x,sr); print(len(x)/sr)
