#!/bin/bash

# Generating all PNGs and BMPs from SVGs
echo "Generating all PNGs and BMPs from SVGs"
echo "--------------------------------------"

for i in $(ls *.svg); do
  echo " Converting $i"
  inkscape --export-png-color-mode=Gray_1 $i -o "${i%.*}.png"
  convert "${i%.*}.png" "${i%.*}.bmp"
done

echo

# Move BMPs to the dedicated resource folder
DST="../Touch_e-Paper_HAT/pic"

echo "Move BMPs to the dedicated resource folder"
echo "------------------------------------------"

for i in $(ls *.bmp); do
  echo " Moving $i to $DST/$i"
  mv $i $DST/$i
done

echo

# Clean leftovers

echo "Clean leftovers"
echo "---------------"

for i in $(ls *.png); do
  echo " Cleaning $i"
  rm $i
done
