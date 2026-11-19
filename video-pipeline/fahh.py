"""Recreation of the 'FAHH' meme shout: breathy F, then a loud distorted 'AHH' that falls in pitch, with a short room tail."""
import sys, numpy as np, wave
sr = 48000; rng = np.random.default_rng(5)
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / sr); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def reson(src, fc, bw):
    X = np.fft.rfft(src); f = np.fft.rfftfreq(len(src), 1 / sr); return np.fft.irfft(X / (1 + ((f - fc) / (bw / 2)) ** 2), len(src))
# F: 90 ms of high noise
nf = int(0.09 * sr); fr = bp(rng.standard_normal(nf), 3000, 11000) * np.hanning(nf * 2)[:nf] ** 0.5 * 0.25
# AHH: 0.85 s glottal buzz, pitch 215 -> 140 Hz with a little wobble, through 'ah' formants
n = int(0.85 * sr); t = np.arange(n) / sr
f0 = 215 * (140 / 215) ** (t / t[-1]) * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * t)); ph = 2 * np.pi * np.cumsum(f0) / sr
buzz = sum(np.sin(k * ph) / k ** 0.9 for k in range(1, 40)) + 0.05 * rng.standard_normal(n)
ah = sum(g * reson(buzz, fc, bw) for fc, bw, g in ((780, 130, 1.0), (1220, 150, 0.7), (2600, 220, 0.25), (3400, 300, 0.12)))
env = np.minimum(1, t / 0.03) * np.exp(-np.maximum(0, t - 0.45) / 0.22); ah = ah / np.abs(ah).max() * env
ah = np.tanh(ah * 4.5) * 0.9                                   # blown-out, clipped meme loudness
x = np.concatenate([fr, ah, np.zeros(int(0.5 * sr))]); x[nf - 400:nf + 400] *= 1
# short room tail
ir = rng.standard_normal(int(0.35 * sr)) * np.exp(-np.arange(int(0.35 * sr)) / (0.07 * sr)); ir[0] = 0
wet = np.convolve(x, ir)[:len(x)]; x = x + 0.12 * wet / np.abs(wet).max()
x = x / np.abs(x).max() * 0.89
w = wave.open(sys.argv[1], "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
