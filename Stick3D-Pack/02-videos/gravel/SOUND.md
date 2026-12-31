# Gravel railroad Short: sound notes

Made by `tools/grv_sound.py <outdir>` (about 1 min). Voice is `engine/public/gravel/voice.wav` (55.98 s), stays on top; every effect sits 14 dB under it with a sidechain duck (`tools/mix_sfx.py`). Output `voice_sfx.wav` (57.5 s), then music under it (`tools/add_music.sh`, 0.22) and a master pass in `tools/grv_assemble.sh` (static gain to about -15 LUFS, `alimiter=limit=0.84:level=0`).

## Sounds (earshot `make`, own numpy layers where earshot has no design)

| When (s) | Story beat | Sound | How made | earshot listen check |
|---|---|---|---|---|
| 0 | train charges at camera | rumble + horn | train/pass (seeds 1-3) + train/horn | weak match for the pass, horn strong; pass used as the main rumble |
| 3.3 | mixer truck | diesel idle | tractor/idle | ok |
| 6.9 | engineer tips the wheelbarrow | stones pouring | numpy (filtered noise bursts) | strong |
| 13.2, 20.5 | trains pass | train/pass | earshot | weak, kept quiet |
| 15.6, 16.3, 19.4, 22.9, 45.6, 47.0 | lightning flashes | thunder 0.1-0.6 s after the flash | thunder/crack + thunder/roll | ok |
| 14-45 | storm | rain bed, off in the day shots | rain/street + rain/tin_roof | ok |
| 24.7-27.7 | steel pounds the rails (S8) | steel hits | metal/drop + numpy steel hit | strong |
| 27.5-28.0 | sleeper cracks | crack | hammer/drop + whip/crack + synth | strong (the quiet precursor alone read "no match", kept very low) |
| 32.3 | brake clunk | gate/metal | earshot | strong |
| 33.0 | brake screech | squeal | numpy squeal + subway/arrive | strong |
| 34.9, 36.8 | gravel drains water | trickle | stream/trickle | strong |
| 42.6 | crew jacks the rail level | tamper | jackhammer/burst | ok |
| 46.1, 49.6 | radio | squelch + static | numpy | plausible |
| 48.1 | cab hum | engine hum | numpy | plausible |
| 54.1 | sunrise on the bridge | horn | train/horn | strong |

## Music
Own soft pad + pluck in A minor (Am F C G), settles on C major from 53 s. Made in numpy, so no credit line is needed. earshot read it as "warm analog synth pad", calm, not cheerful.

## Final mix
Simulated critique on the mastered audio: realness 0.81, music present, salient hit density ok. Master target -15 LUFS, peak at most -1 dBFS (measured on the finished file in the delivery check).
