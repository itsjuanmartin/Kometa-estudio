import sys,os; import escena as E,cv2; os.makedirs('build/a',exist_ok=True)
for n in range(int(sys.argv[1]),240,4): cv2.imwrite(f'build/a/{n:04d}.jpg',E.cuadro(n/8)[0][...,::-1])
