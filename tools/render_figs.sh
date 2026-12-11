#!/usr/bin/env bash
# Render the paper's vector figures (PDF) to web PNGs. Usage: render_figs.sh <src_img_dir> <out_dir>
set -euo pipefail
SRC="$1"; OUT="$2"
render() { # name-in  name-out  dpi
  pdftocairo -png -r "$3" -cropbox -singlefile "$SRC/$1.pdf" "$OUT/$2" 2>/dev/null
}
render framework7_ib                  framework   288
render hardware4                      platform    200
render head10                         calib_head  300
render mh02_scale_balance2            rsc_balance 216
render pokehrb4                       pokehrb     238
render ratiobalance14                 motivation_balance 340
render retention_normalized_noshift3  retention   330
render tartanairkp12_noshift          motivation_retention 328
render uncertainty_merged4            uncertainty 344
# trajectory figure embeds JPEG2000 streams that poppler cannot decode -> Ghostscript
gs -q -dNOPAUSE -dBATCH -dUseCropBox -sDEVICE=png16m -r288 -dTextAlphaBits=4 -dGraphicsAlphaBits=4 \
   -sOutputFile="$OUT/trajectories.png" "$SRC/trajectory7.pdf"
