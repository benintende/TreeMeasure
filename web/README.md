# TreeMeasure for Mac and iPhone (web port)

A port of [TreeMeasure v1.0 for Android](https://github.com/pooyansobhani1981/TreeMeasure)
by pooyansobhani1981, under the same MIT License. It is one HTML file with no dependencies.
The app source is not in the original repository, so the logic was reconstructed from the
v1.0.0 APK and checked against the formulas in its README.

## Mac

Open `index.html` in a browser. A Mac has no tilt sensor, so it shows a simulated tree
of known size: drag up and down to tilt.

## iPhone

Safari needs an `https://` address before it allows the camera and tilt sensor. On a Mac
on the same Wi-Fi (needs Python 3 and OpenSSL), run:

    python3 iphone-server.py

Open the address it prints in Safari, continue past the certificate warning (the
certificate is self-signed), then tap "Start camera and tilt sensor". Hold the phone upright.

The camera and tilt sensor have been tried on an iPhone SE; accuracy has not been measured.

## Differences and known limits

- **Trunk lines.** The Android app draws each green line 30 dp further out than the value
  it calculates with, and ignores the slider's starting position until it is moved, so lining
  the lines up with the bark gives a wrong diameter. The port behaves the same by default;
  tick "Corrected trunk lines" for lines that match the calculation.
- **Field of view.** Like the original, trunk width assumes a 55° horizontal field of view.
  Phone cameras differ, so diameter and volume are uncalibrated estimates.
- **Distance** assumes level ground and is sensitive to tilt: with eyes at 1.6 m and a tree
  20 m away, a 1° error can shift the distance by more than 25%.
