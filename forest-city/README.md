# Forest → City — loudness envelope

`energy_envelope.py` computes the 1-second RMS loudness envelope of the audio and saves a plot
(used on the Forest → City page of the portfolio).

## Run

```bash
pip install librosa numpy matplotlib
python energy_envelope.py ../assets/forest-city.mp3 forest-city-energy.png
```

The audio (`assets/forest-city.mp3`, 3:25, 48 kHz stereo) is the piece itself.
