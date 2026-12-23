import sys; sys.path.insert(0,'/tmp/work')
from places import *
def f_rest():
    restaurant()
    # hero table, camera low, tower of plates
    cyl(2.3,.25,(0,-1.2,2.3),'#fff3dc',bev=.07); cyl(2.32,.12,(0,-1.2,2.14),'#c81d4e'); cyl(.2,2.2,(0,-1.2,1.1),'#6b6f86')
    plate(0,-2.1,2.43,1); plate(-1.45,-1.0,2.43,30,False); plate(1.5,-.8,2.43,17,False)
    benny((0,1.6,.35),0,'cry','hoodie',arms=((-70,0,18),(-70,0,-18)))
    dot((3.6,2.4,0),-22,'happy',sc=1.02,ladle=False,arms=((0,8),(-160,-10)))
    goose((-3.7,.6,0),28,'waiter',1.15)
    return (0,-10.5,6.0),(0,3,5.6)
def f_jail():
    jail()
    benny((0,-1.2,0),0,'shock','jail',arms=((-165,-14),(-165,14)))
    tiny((-4.6,2.6,0),18,'happy'); warden((3.9,.6,0),-18,'neutral',arms=((0,8),(-80,0,-10)))
    goose((2.3,-3.0,0),-35,'police',1.05)
    return (0,-11.5,4.6),(0,3,5.7)
def f_hood():
    hood(); area((-1,-16,9),(-6,-3,3),700,6)
    benny((-9.0,-6.6,0),10,'shock','visitor',arms=((-160,-14),(-160,14)))
    brenda((-4.3,-7.2,0),-6,'angry',arms=((0,10),(-72,0)))
    goose((-3.5,-11.6,0),-30,'visor',.85,honk=True)
    return (-5.2,-19.5,3.6),(-7.4,0,5.2)
F=dict(rest=f_rest,jail=f_jail,hood=f_hood)
P=PL=dict(rest=restaurant,jail=jail,hood=hood)
V=dict(rest=[((0,-10.6,6),(0,12,6.6),24,1),((9.5,-9,8.5),(-5,12,3.4),24,0),((-9,-6,4.6),(8,14.5,5),24,0)],
 jail=[((0,-11.5,5.4),(0,12,7.6),24,1),((8,-10,10.5),(-4,9,3),22,0),((-3,-7,3.6),(9.6,6,5.2),22,0)],
 hood=[((-1.2,-17,6.2),(-2.6,12,5.6),24,1),((-2,-11,9),(13,12,1.6),24,0),((-1.5,-12.5,2.6),(-8.6,-2,3.1),28,0)])
