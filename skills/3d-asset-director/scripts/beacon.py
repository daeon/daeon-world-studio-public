"""A navigation marker with an asymmetric pointer, replaceable head and instrument socket."""
import sys, math
from meshkit import Asset, lathe, box

def build(n):
    a = Asset()
    iron, brass, enamel = (.035,.063,.078), (.68,.34,.085), (.01,.32,.34)
    a.add('Foot',lathe([(0,.36),(.05,.36),(.09,.29),(.13,.29)],n),rgb=iron,metal=.6)
    a.add('Tower',lathe([(0,.24),(.08,.24),(.6,.13),(.68,.15)],n),
          (0,.13,0),'Foot',enamel,.32,.34)
    a.add('Head',at=(0,.68,0),parent='Tower')
    a.add('Rim',lathe([(0,.21),(.035,.25),(.08,.25)],n),parent='Head',rgb=brass,metal=.65)
    a.add('Lens',lathe([(0,.18),(.24,.18)],n),(0,.08,0),'Head',(1,.49,.06),0,.2)
    for i in range(4):
        t = math.tau*i/4
        a.add('Post'+str(i),box(.026,.24,.026),(.207*math.sin(t),.08,.207*math.cos(t)),'Head',iron)
    a.add('Roof',lathe([(0,.26),(.035,.26),(.135,.07)],n),(0,.32,0),'Head',iron,.4)
    a.add('Instrument',at=(0,.455,0),parent='Head')
    a.add('Pointer',box(.065,.04,.15),(0,.02,.30),'Head',brass,.65)
    return a

if __name__=='__main__':
    print(build(int(sys.argv[2]) if len(sys.argv)>2 else 24).write(sys.argv[1],limit=1200))
