#!/bin/bash
# Build one CV from src/cv.yaml.
#
#   ./build.sh <target>
#
# Each target is a profile from src/cv.yaml rendered through one template.
# src/build-data.py writes that profile's data to output/cv-data.yaml, which
# pandoc feeds to the template.
set -euo pipefail

USAGE="Usage: $0 artivisi|architect|payment|academic-id|academic-en|moderncv|awesome-cv|altacv|jakes|html|card|all"

if [ $# -ne 1 ]; then
  echo "$USAGE" >&2
  exit 1
fi

TARGET=$1
DATE=$(date +%Y%m%d)
IMAGE=texlive/texlive:latest
DATA=output/cv-data.yaml

# Runs a shell command inside the build container, after installing pandoc
# and the YAML library that src/build-data.py needs.
in_container() {
  docker run --rm -v "$(pwd)":/workspace -w /workspace "$IMAGE" \
    sh -c "apt-get update -qq && apt-get install -y -qq pandoc python3-yaml && $1"
}

# build_pdf <profile> <template> <engine> <passes> <output name> [class file]
build_pdf() {
  local profile=$1 template=$2 engine=$3 passes=$4 output=$5 class=${6:-}
  local compile="$engine cv-endy.tex"
  if [ "$passes" = 2 ]; then
    compile="$compile && $engine cv-endy.tex"
  fi
  local prepare=":"
  if [ -n "$class" ]; then
    prepare="cp $class output/"
  fi
  in_container "python3 src/build-data.py $profile $DATA && $prepare && \
    pandoc --metadata-file=$DATA --template=$template -o output/cv-endy.tex /dev/null && \
    cd output && $compile && \
    find . -maxdepth 1 \( -name 'cv-endy.*' ! -name 'cv-endy.pdf' -o -name '*.cls' -o -name 'pdfa.xmpi' -o -name 'cv-data.yaml' \) -delete"
  mv output/cv-endy.pdf "output/$output"
  echo "Output: output/$output"
}

# build_html <template> <output file>
build_html() {
  in_container "python3 src/build-data.py general $DATA && \
    pandoc --metadata-file=$DATA --template=$1 -o $2 /dev/null && rm $DATA"
  echo "Output: $2"
}

echo "Building: $TARGET"

case $TARGET in
  artivisi)
    build_pdf general src/templates/artivisi/template.tex pdflatex 2 "cv-endy-${DATE}.pdf"
    ;;
  architect)
    build_pdf architect src/templates/artivisi/template.tex pdflatex 2 "cv-endy-${DATE}-architect.pdf"
    ;;
  payment)
    build_pdf payment src/templates/artivisi/template.tex pdflatex 2 "cv-endy-${DATE}-payment.pdf"
    ;;
  academic-id)
    build_pdf academic-id src/templates/academic/template.tex pdflatex 2 "cv-endy-${DATE}-academic-id.pdf"
    ;;
  academic-en)
    build_pdf academic-en src/templates/academic/template.tex pdflatex 2 "cv-endy-${DATE}-academic-en.pdf"
    ;;
  moderncv)
    build_pdf general src/cv-template.tex pdflatex 1 "cv-endy-${DATE}-moderncv.pdf"
    ;;
  awesome-cv)
    build_pdf general src/templates/awesome-cv/template.tex xelatex 1 "cv-endy-${DATE}-awesome-cv.pdf" src/templates/awesome-cv/awesome-cv.cls
    ;;
  altacv)
    build_pdf general src/templates/altacv/template.tex lualatex 1 "cv-endy-${DATE}-altacv.pdf" src/templates/altacv/altacv.cls
    ;;
  jakes)
    build_pdf general src/templates/jakes/template.tex pdflatex 1 "cv-endy-${DATE}-jakes.pdf"
    ;;
  html)
    build_html src/templates/html/template.html index.html
    ;;
  card)
    build_html src/templates/card/template.html card.html
    ;;
  all)
    for t in artivisi architect payment academic-id academic-en html card; do
      "$0" "$t"
    done
    ;;
  *)
    echo "$USAGE" >&2
    exit 1
    ;;
esac
