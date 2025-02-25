#!/bin/bash

for i in $(ls *.svg); do
  echo "Converting $i"
  inkscape $i -o "${i%.*}.png"
  convert "${i%.*}.png" "${i%.*}.bmp"
done
