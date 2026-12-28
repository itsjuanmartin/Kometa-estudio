"""Guion temporal de Mercurio. Todo en segundos del video; los cortes caen a compás (100 ppm)."""
FPS=24; D=100.0; END=int(D*FPS)
# órbita · caída · aterrizaje · Sol · sombra/luz · un día entero · huida · cráter helado · salida
CUTS=[16.8,31.2,43.2,54.0,66.0,70.8,78.0,90.0]
RESP=[(.15,1.05,1.4),(3.0,1.1,1.6),(6.2,1.2,1.7),(9.6,1.2,1.7),(12.9,.95,1.2),(15.2,.6,.8),(27.0,1.2,1.6),(30.0,.6,.7),(32.2,.7,.9),(36.3,1.1,1.5),(54.3,1.2,1.7),(57.4,1.0,1.3),(59.7,.45,.5),(60.8,.5,.6),(62.2,.6,.7),(63.8,.7,.9),(72.0,.7,.8),(73.7,.7,.8),(75.4,.7,.8),(78.4,1.3,1.8),(82.0,1.2,1.7),(90.4,1.4,2.0),(94.2,1.3,1.9),(97.5,1.0,1.4)]
SUELO=35.4; SALTO=(39.7,42.7); PASO=59.9        # toca suelo · salto · cruza la línea de luz
MARCAS=[4.9,8.9,22.4,36.7,44.6,49.0,55.0,60.8,66.4,71.4,79.0,84.6]
PASOS=[55.0+.72*i for i in range(12)]+[71.0+.56*i for i in range(12)]+[80.6+.8*i for i in range(4)]
