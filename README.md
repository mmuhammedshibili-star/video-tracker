# video-tracker
## Languages (v3.28)
`src/index.ml.html` is the source (Malayalam). `python3 build_en.py` writes `index.html` (English, everyone except editors) and you then `cp src/index.ml.html ml.html` (Malayalam, editors only). After login the app redirects to the right file by role. Edit the source, then rebuild; new Malayalam strings need an entry in `build_en.py`.

## Carousel check (v3.52)
Carousels inserted with `made_by='Claude'` get `review=true`: only the owner sees them (chat list, "Carousel check"). `vt_carousel_approve` keeps the ticked slides and releases them to the uploader; the others go to `dropped`. Carousels added by the editor skip this.
