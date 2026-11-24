"""Background removal (Robust Video Matting, ONNX). usage: matte.py <in.mov> <out_alpha.mkv> [start] [dur]
Writes a 1080x1920 grayscale alpha video, frame-for-frame with `ffmpeg -ss start -t dur -vf <TONEMAP>,scale=1080:1920,fps=30`."""
import sys, os, subprocess, numpy as np, onnxruntime as ort
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, out = sys.argv[1], sys.argv[2]; ss = sys.argv[3] if len(sys.argv) > 3 else "0"; dur = sys.argv[4] if len(sys.argv) > 4 else None
W, H = 1080, 1920
TONEMAP = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:param=0.35:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
so = ort.SessionOptions(); so.intra_op_num_threads = 4
sess = ort.InferenceSession(f"{S}/models/{os.environ.get('RVM', 'rvm50')}.onnx", so, providers=["CPUExecutionProvider"])
rd = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", ss] + (["-t", dur] if dur else []) + ["-i", src, "-vf", f"{TONEMAP},scale={W}:{H}:flags=lanczos,fps=30", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL)
wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "ffv1", out], stdin=subprocess.PIPE)
rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4; ratio = np.array([0.4], np.float32); n = 0
while True:
    b = rd.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    x = np.frombuffer(b, np.uint8).reshape(H, W, 3).transpose(2, 0, 1)[None].astype(np.float32) / 255
    fgr, pha, *rec = sess.run(None, {"src": x, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": ratio})
    wr.stdin.write((np.clip(pha[0, 0], 0, 1) * 255).astype(np.uint8).tobytes()); n += 1
    if n % 30 == 0: print(n, flush=True)
wr.stdin.close(); wr.wait(); print("frames", n)
