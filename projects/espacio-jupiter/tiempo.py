"""Guion temporal: segundo del video (T) -> momento de la caída (t). Se cae, se frena para mirar y leer, y se sigue."""
import numpy as np
from scipy.interpolate import PchipInterpolator as Pch
FPS=24; D=100.0; END=int(D*FPS)
#      gancho       tormenta (parada)     entrada               hielo (parada)        báscula (parada)       azufre                 tormenta de agua                 sonda (parada)                    líquido      metal      núcleo      final
K=[(0,0),(4.2,2.9),(6.0,3.95),(13.0,5.0),(15.4,7.2),(18.0,9.6),(21.6,12.2),(23.5,13.6),(28.2,15.2),(30.3,16.6),(35.6,18.9),(37.8,20.3),(42.0,22.4),(43.2,23.3),(46.0,24.3),(50.5,26.2),(54.2,30.7),(56.6,32.6),(61.8,34.4),(64.8,37.0),(74.4,44.4),(84.0,51.2),(90.0,55.6),(100.0,60.0)]
_f=Pch(*zip(*K)); _g=Pch(*[list(q) for q in zip(*[(b,a) for a,b in K])])
def TM(T): return np.clip(_f(np.clip(T,0,D)),0,60)
def TI(t): return float(_g(t))      # inversa
RESP=[(.15,1.05,1.4),(3.0,1.1,1.6),(6.2,1.2,1.7),(9.6,1.2,1.7),(12.9,.95,1.2),(15.2,.65,.85),(16.8,.5,.65),(85.4,1.2,1.6),(90.3,1.4,2.0),(94.0,1.3,1.9),(97.4,1.0,1.4)]   # (inicio, inspira, espira)
FLASH=[(43.9,(-9,-4,26)),(46.7,(14,-9,30)),(48.3,(-3,-14,17)),(50.2,(-15,-10,36)),(51.7,(8,-16,20)),(53.1,(-6,-9,30))]
# relámpagos lejanos dentro de la Mancha Roja: (segundo, x, y en radios)
LEJOS=[(5.7,-.35,.1),(6.6,.3,-.25),(7.0,.42,.12),(8.1,-.05,.3),(8.9,-.5,-.2),(9.9,.12,-.05),(10.5,.5,.2),(11.5,-.3,-.1),(12.3,.2,.28)]
MARCAS=[4.9,8.9,18.6,23.4,30.6,37.9,45.6,55.6,59.9,71.0,75.6,79.9,85.6]   # momentos en que se resalta algo
