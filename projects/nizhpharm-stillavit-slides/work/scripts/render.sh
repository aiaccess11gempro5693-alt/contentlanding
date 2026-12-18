#!/bin/bash
# pptx -> pdf -> png для просмотра. Запуск из папки work.
set -e
cd out && soffice --headless --convert-to pdf Stillavit_slides.pptx >/dev/null 2>&1
rm -f prev-*.png; pdftoppm -r 72 -png Stillavit_slides.pdf prev
ls prev-*.png
