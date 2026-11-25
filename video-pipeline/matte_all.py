"""Matte every chunk in out/cut.json. One ffv1 gray file per chunk: out/alpha/<id>_<k>.mkv, frame-for-frame with
ffmpeg -ss a -t (b-a) -vf TONEMAP,scale=1080:1920,fps=30. 12 frames of pre-roll warm the recurrent state and are dropped."""
import sys, os, json, subprocess, numpy as np, onnxruntime as ort
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H, PRE = 1080, 1920, 12
TONEMAP = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:param=0.35:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
SRC = f"{S}/src/IMG_1725.MOV"
so = ort.SessionOptions(); so.intra_op_num_threads = 4
sess = ort.InferenceSession(f"{S}/models/rvm50.onnx", so, providers=["CPUExecutionProvider"]); ratio = np.array([0.4], np.float32)
only = sys.argv[1:] 
for line in json.load(open(f"{S}/out/cut.json")):
    if only and line["id"] not in only: continue
    for k, (a, b) in enumerate(line["chunks"]):
        out = f"{S}/out/alpha/{line['id']}_{k}.mkv"; n = round((b - a) * 30)
        if os.path.exists(out + ".done"): continue
        rd = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{a - PRE / 30:.3f}", "-i", SRC, "-frames:v", str(n + PRE), "-vf", f"{TONEMAP},scale={W}:{H}:flags=lanczos,fps=30",
                               "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL)
        wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "ffv1", out], stdin=subprocess.PIPE)
        rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4; i = 0
        while True:
            buf = rd.stdout.read(W * H * 3)
            if len(buf) < W * H * 3: break
            x = np.frombuffer(buf, np.uint8).reshape(H, W, 3).transpose(2, 0, 1)[None].astype(np.float32) / 255
            fgr, pha, *rec = sess.run(None, {"src": x, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": ratio})
            if i >= PRE: wr.stdin.write((np.clip(pha[0, 0], 0, 1) * 255).astype(np.uint8).tobytes())
            i += 1
        wr.stdin.close(); wr.wait(); open(out + ".done", "w").write(str(i - PRE)); print(line["id"], k, i - PRE, "of", n, flush=True)
print("ALL DONE")
