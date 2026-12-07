import sys, numpy as np, scipy.io.wavfile as wf, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.signal import spectrogram
names = sys.argv[2:]; fig, ax = plt.subplots(len(names), 2, figsize=(14, 2.3 * len(names)), gridspec_kw={'width_ratios': [3, 1]})
for i, n in enumerate(names):
    sr, x = wf.read(f'out/{n}.wav'); x = x.astype(float).mean(1) / 32768
    f, t, S = spectrogram(x, sr, nperseg=4096, noverlap=3072); ax[i][0].pcolormesh(t, f, 10 * np.log10(S + 1e-14), vmin=-130, vmax=-40, shading='auto', cmap='magma')
    ax[i][0].set_ylim(20, 12000); ax[i][0].set_yscale('log'); ax[i][0].set_title(n, fontsize=9, loc='left')
    env = np.sqrt(np.convolve(x * x, np.ones(480) / 480, 'same'))[::240]; ax[i][1].plot(np.arange(len(env)) * 240 / sr, 20 * np.log10(env + 1e-9)); ax[i][1].set_ylim(-90, 0)
    seg = x[int(0.3 * sr):int(1.3 * sr)]; F = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))); fr = np.fft.rfftfreq(len(seg), 1 / sr)
    pk = fr[np.argmax(F[fr > 30]) + np.sum(fr <= 30)]; ax[i][1].set_title(f'loudest partial {pk:.1f} Hz', fontsize=8)
plt.tight_layout(); plt.savefig(sys.argv[1], dpi=60)
