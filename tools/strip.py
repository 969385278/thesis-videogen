"""Make a horizontal strip of N evenly spaced frames from a video. usage: python strip.py in.mp4 out.jpg [n]"""
import sys, cv2, numpy as np

src, out = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 5
cap = cv2.VideoCapture(src)
total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
fps = cap.get(cv2.CAP_PROP_FPS)
frames = []
for i in range(n):
    idx = int(i * (total - 1) / (n - 1))
    cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
    ok, f = cap.read()
    if not ok:
        continue
    h, w = f.shape[:2]
    f = cv2.resize(f, (480, int(480 * h / w)))
    cv2.putText(f, f"{idx / fps:.1f}s", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
    frames.append(f)
cv2.imwrite(out, np.hstack(frames))
print(src, total, "frames", fps, "fps", f"{w}x{h}")
