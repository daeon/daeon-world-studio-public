"""Small original deformable wing test surface in glTF metres. Use assets/joints.json."""
import sys
from math import sin,cos,tau
from meshkit import Asset,loft


def make():
    rings = []
    for i in range(33):
        t = i/32
        # Rotate the loft's Y axis to +X, with its local X pointing down.
        rings.append([(t,-(.01+.045*(1-t))*cos(tau*j/12),
                       .14*t*t+(.025+.16*(1-t*t))*sin(tau*j/12)) for j in range(12)])
    a = Asset()
    a.add('Wing',loft(rings),rgb=(.34,.13,.04))
    return a


if __name__=='__main__':
    make().write(sys.argv[1])
