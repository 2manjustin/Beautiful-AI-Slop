"""state and picture of our own Studio window only"""
import ctypes,ctypes.wintypes as w
from PIL import Image
u=ctypes.windll.user32;g=ctypes.windll.gdi32;u.SetProcessDPIAware()
def windows(pid):
    out=[]
    def cb(h,_):
        p=w.DWORD();u.GetWindowThreadProcessId(h,ctypes.byref(p))
        if p.value==pid and u.IsWindowVisible(h):
            t=ctypes.create_unicode_buffer(300);u.GetWindowTextW(h,t,300);r=w.RECT();u.GetWindowRect(h,ctypes.byref(r));out.append((h,t.value,(r.left,r.top,r.right,r.bottom),bool(u.IsIconic(h))))
        return True
    u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool,w.HWND,w.LPARAM)(cb),0);return out
def grab(h,path):
    r=w.RECT();u.GetWindowRect(h,ctypes.byref(r));W,H=r.right-r.left,r.bottom-r.top;d=u.GetWindowDC(h);m=g.CreateCompatibleDC(d);b=g.CreateCompatibleBitmap(d,W,H);g.SelectObject(m,b);u.PrintWindow(h,m,2);buf=ctypes.create_string_buffer(W*H*4)
    class B(ctypes.Structure): _fields_=[('s',w.DWORD),('w',w.LONG),('h',w.LONG),('p',w.WORD),('b',w.WORD),('c',w.DWORD),('i',w.DWORD),('x',w.LONG),('y',w.LONG),('cu',w.DWORD),('ci',w.DWORD)]
    bi=B(40,W,-H,1,32,0,0,0,0,0,0);g.GetDIBits(m,b,0,H,buf,ctypes.byref(bi),0);Image.frombuffer('RGB',(W,H),buf,'raw','BGRX',0,1).save(path);g.DeleteObject(b);g.DeleteDC(m);u.ReleaseDC(h,d);return W,H
def screens():
    out=[]
    u.EnumDisplayMonitors(0,0,ctypes.WINFUNCTYPE(ctypes.c_bool,w.HMONITOR,w.HDC,ctypes.POINTER(w.RECT),w.LPARAM)(lambda m,d,r,l:out.append((r.contents.left,r.contents.top,r.contents.right,r.contents.bottom)) or True),0);return out
def idle():
    class L(ctypes.Structure): _fields_=[('s',w.UINT),('t',w.DWORD)]
    l=L(8,0);u.GetLastInputInfo(ctypes.byref(l));return ((ctypes.windll.kernel32.GetTickCount()&0xffffffff)-l.t)/1000
def show(h,rect=None,focus=False):
    """puts our window on top without taking the keyboard; focus=True also activates it"""
    u.ShowWindow(h,4);r=rect or (0,0,0,0);u.SetWindowPos(h,-1,*r,(0x3 if not rect else 0)|0x10|0x40)
    if focus: u.keybd_event(0,0,0,0);u.SetForegroundWindow(h)
