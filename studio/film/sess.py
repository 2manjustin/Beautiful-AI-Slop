"""one Studio session for several shots: open_place() opens a reel with the 1080x1920 view, then build() makes one shot after the other"""
import rbx,win,time,os,sys,base64
def mainwin(S):
    seen=[]
    for _ in range(25):      # the window may come up later than the connection, or belong to a second process of our own Studio
        seen=[(p,*x) for p in {S.pid,*(rbx.pids()-S.before)} for x in win.windows(p)];m=[x[1] for x in seen if 'Roblox Studio' in x[2]]
        if m: return m[0]
        time.sleep(1)
    raise RuntimeError('no Studio window: '+str(seen))
LUA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'build.lua')
def build(S,s): print(S.lua('_G.SHOT="'+s+'" '+open(LUA,encoding='utf-8').read()),flush=True)
def open_place(place,h=1920,w=1080):
    S=rbx.Studio(os.path.abspath(place))
    try:
        x=mainwin(S);S.h=x;win.show(x,focus=True);time.sleep(1.2)
        print(S.lua('''local D=game:GetService("StudioDeviceSimulatorService") local n="Ep06 %dx%d" local id for _,d in D:GetDeviceListAsync() do if tostring(d)==n then id=d end end id=id or D:CreateDeviceAsync({Name=n,Width=%d,Height=%d,PixelDensity=400}) D:SetDeviceAsync(id) D:SetScalingModeAsync(Enum.DeviceSimulatorScalingMode.ActualResolution) task.wait(.4) for _,o in {Enum.ScreenOrientation.LandscapeRight,Enum.ScreenOrientation.Portrait,Enum.ScreenOrientation.LandscapeLeft} do local v=workspace.CurrentCamera.ViewportSize if v.Y>v.X then break end D:SetOrientationAsync(o) task.wait(.5) end print("VIEW",workspace.CurrentCamera.ViewportSize)'''%(w,h,w,h)),flush=True)
        S.lua('local r=settings().Rendering _G.Q0={Enum.QualityLevel.Level03,Enum.QualityLevel.Level03} r.EditQualityLevel=Enum.QualityLevel.Level21 r.QualityLevel=Enum.QualityLevel.Level21 task.wait(.5)')
        real=S.close
        def close():
            try: print('user quality setting back:',S.lua('local r=settings().Rendering r.QualityLevel=_G.Q0[1] r.EditQualityLevel=_G.Q0[2] task.wait(1) print(r.QualityLevel,r.EditQualityLevel)'),flush=True)
            except Exception as e: print('RESTORE FAILED',e,flush=True)
            real()
        S.close=close
    except BaseException: S.close();raise
    return S
