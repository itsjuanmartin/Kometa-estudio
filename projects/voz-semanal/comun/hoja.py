import cv2, numpy as np, glob, sys, os
fs = sorted(glob.glob(sys.argv[1] + '/p_*.jpg')); im = [cv2.resize(cv2.imread(f), (270, 480)) for f in fs]
for a, f in zip(im, fs): cv2.putText(a, os.path.basename(f)[2:-4], (6, 470), 0, .6, (0, 255, 255), 2)
n = int(sys.argv[3]) if len(sys.argv) > 3 else 6
while len(im) % n: im.append(np.zeros_like(im[0]))
cv2.imwrite(sys.argv[2], np.vstack([np.hstack(im[i:i + n]) for i in range(0, len(im), n)]), [1, 85])
