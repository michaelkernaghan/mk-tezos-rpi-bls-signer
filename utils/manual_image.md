This tutorial aims to help creating disk images from an existing Raspbian (or whatever) image and to use it afterward.

# Create a disk image

## Dump the SD card data

The aim of this section is to raw copy all the data of the SD card to a single file.

- Plug the SD card on your machine
- Identify the storage device using `sudo fdisk -l` -- for example `/dev/sda`
- Extract the data from the SD card to a single file using `sudo dd if=/dev/sda of=./myimg.img bs=32M status=progress`

## Edit the image's file

This optional step allows to edit the extracted data before generating the final image, thanks to mounting it locally.

- Get the size of the partitions using `sudo fdisk -l myimg.img`
- It should output something like

```
Disk myimg.img: 29.72 GiB, 31914983424 bytes, 62333952 sectors
Units: sectors of 1 * 512 = 512 bytes
Sector size (logical/physical): 512 bytes / 512 bytes
I/O size (minimum/optimal): 512 bytes / 512 bytes
Disklabel type: dos
Disk identifier: 0x70135c82

Device     Boot   Start      End  Sectors  Size Id Type
myimg.img1         8192  1056767  1048576  512M  c W95 FAT32 (LBA)
myimg.img2      1056768 62333951 61277184 29.2G 83 Linux
```
- Look for the size of the Linux partition's type (`myimg.img2` in this example)
- Compute the offset of the mount point offset using the `Start` sector of the Linux partition using `512 * START_SECTOR` -- For example `512 * 1056768 = 541065216`
- Create a dedicated mount point using `sudo mkdir /mnt/pi_mount`
- Mount the partition using `sudo mount -o loop,offset=541065216 myimg.img /mnt/pi_mount`
- Edit the files you want to edit
- Umount the partition when finished, using `sudo umount /mnt/pi_mount`

## Shrink the SD card image

The aim of this section is to remove the empty bytes copied from the raw data extraction.

- Retreive the magic "pishrink" tool using `wget https://raw.githubusercontent.com/Drewsif/PiShrink/master/pishrink.sh`
- Update the script rights using `chmod u+x ./pishrink.sh`
- Run the shrink `sudo ./pishrink.sh myimg.img` -- this will replace the original `.img` file
- (Optional) Compress the image after shrinking it using `sudo ./pishrink.sh -z myimg.img` -- this will create a compressed copy of the image

# Restore a disk image

## (Optional) Decompress the image

If the downloaded image is compressed, first uncompress it using `gzip -d myimage.img.gz`

## Dump the image to the SD card

- Plug the the SD card to your host
- Identify the device id of your SD card using `sudo fdisk -l` -- for example `/dev/sda`
- Dump the data to the SD card using `sudo dd if=/path/to/myimage.img of=/dev/sda bs=32M status=progress`
- Make sure the data was flushed to the SD card using `sync`
