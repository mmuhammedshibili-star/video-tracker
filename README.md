# video-tracker
## Languages (v3.28)
`src/index.ml.html` is the source (Malayalam). `python3 build_en.py` writes `index.html` (English, everyone except editors) and you then `cp src/index.ml.html ml.html` (Malayalam, editors only). After login the app redirects to the right file by role. Edit the source, then rebuild; new Malayalam strings need an entry in `build_en.py`.
