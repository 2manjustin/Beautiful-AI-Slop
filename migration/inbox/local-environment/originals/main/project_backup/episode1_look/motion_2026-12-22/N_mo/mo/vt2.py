import sys; sys.path.insert(0,'skill/scripts')
import lipsync as LS, phonevoice as PV
for a,d in ((196.3,5),(40,8)):
    A=PV.analyse(LS.load("../../../ref2/sample.mp4",a,d)); print(a,"snr %.0f"%A["snr"],[(round(p/100,2),round(q/100,2)) for p,q in PV._runs(A["talk"]>.5)])
