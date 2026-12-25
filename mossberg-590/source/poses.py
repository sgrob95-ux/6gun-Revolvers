from view import *
PV = {'l': np.array([-6, 19, 0.]), 'r': np.array([6, 19, 0.])}
def hand(side, palm, fore, roll=0, sc=(1, 1.4, 1)):
    return {'position': [round(float(x), 3) for x in np.array(palm) - PV[side]], 'rotation': euler_for(fore, roll), 'scale': list(sc)}
