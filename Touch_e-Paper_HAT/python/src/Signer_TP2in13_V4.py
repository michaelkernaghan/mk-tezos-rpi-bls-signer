#!/usr/bin/python
# -*- coding:utf-8 -*-
import sys
import os

from numpy import full
from numpy.__config__ import show
picdir = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), '../pic/')
fontdir = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), 'pic')
libdir = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), 'lib')
if os.path.exists(libdir):
    sys.path.append(libdir)

from TP_lib import gt1151
from TP_lib import epd2in13_V4
import time
import logging
from PIL import Image,ImageDraw,ImageFont
import traceback
import threading
import subprocess

logging.basicConfig(level=logging.DEBUG)
flag_t = 1

def pthread_irq() :
    print("pthread running")
    while flag_t == 1 :
        if(gt.digital_read(gt.INT) == 0) :
            GT_Dev.Touch = 1
        else :
            GT_Dev.Touch = 0
    print("thread:exit")

def draw_pwd_digit(image, value):
    digit_image = Image.new("1", (24, 24), 1)
    digit_draw = ImageDraw.Draw(digit_image)
    digit_draw.text((0, 0), str(digit), font=font24, fill=0)
    digit_rotated = digit_image.rotate(90, expand=True)
    image.paste(digit_rotated, (80, (250//2)-(24//2) - 4 ))

def Read_BMP(File, x, y):
    newimage = Image.open(os.path.join(picdir, File))
    image.paste(newimage, (x, y))

try:
    logging.info("epd2in13_V4 Signer")

    epd = epd2in13_V4.EPD()
    gt = gt1151.GT1151()
    GT_Dev = gt1151.GT_Development()
    GT_Old = gt1151.GT_Development()

    logging.info("init and Clear")

    epd.init(epd.FULL_UPDATE)
    gt.GT_Init()
    epd.Clear(0xFF)

    t = threading.Thread(target = pthread_irq)
    t.daemon = True
    t.start()

    font24 = ImageFont.truetype(os.path.join(fontdir, 'Font.ttc'), 24)
    font15 = ImageFont.truetype(os.path.join(fontdir, 'Font.ttc'), 15)
    font12 = ImageFont.truetype(os.path.join(fontdir, 'Font.ttc'), 12)

    # Load main menu layout
    image = Image.open(os.path.join(picdir, 'pwd_input_validate.bmp'))
    epd.displayPartBaseImage(epd.getbuffer(image))

    # Create layout to display the password
    pwd = Image.new("1", (150, 50), 1)
    pwd_draw = ImageDraw.Draw(pwd)
    pwd_draw.text((10, 10), "Password: ********", font=font15, fill=0)
    pwd_rotated = pwd.rotate(90, expand=True)
    image.paste(pwd_rotated, (10, 100))

    # Default digit for the password input
    digit = 5

    # Create layout to display the digit to be updated
    draw_pwd_digit(image, digit)

    # Partial screen update
    epd.displayPartial(epd.getbuffer(image))
    time.sleep(1)

    print("DEVICE IS READY")

    epd.init(epd.PART_UPDATE)

    # Pages are: menu, unencrypted, show_key
    Page = "menu"
    ReFlag = 0

    while(1):
        time.sleep(0.5)

        if(ReFlag == 1):
            ReFlag = 0

        # Read the touch input
        gt.GT_Scan(GT_Dev, GT_Old)
        if(GT_Old.X[0] == GT_Dev.X[0] and GT_Old.Y[0] == GT_Dev.Y[0] and GT_Old.S[0] == GT_Dev.S[0]):
            continue

        if(GT_Dev.TouchpointFlag):
            GT_Dev.TouchpointFlag = 0

            if(Page == "menu"):
                #main menu
                if(GT_Dev.X[0] > 74 and GT_Dev.X[0] < 112 and GT_Dev.Y[0] > 10 and GT_Dev.Y[0] < 48):
                    print("VALIDATE button\r\n")
                    ReFlag = 1
                elif (GT_Dev.X[0] > 74 and GT_Dev.X[0] < 112 and GT_Dev.Y[0] > 58 and GT_Dev.Y[0] < 96):
                    print("PLUS button\r\n")
                    ReFlag = 1
                    digit = (digit + 1) % 10
                    draw_pwd_digit(image, digit)
                    epd.displayPartial(epd.getbuffer(image))
                elif(GT_Dev.X[0] > 74 and GT_Dev.X[0] < 112 and GT_Dev.Y[0] > 106 and GT_Dev.Y[0] < 144):
                    print("DIGIT button\r\n")
                    ReFlag = 1
                elif(GT_Dev.X[0] > 74 and GT_Dev.X[0] < 112 and GT_Dev.Y[0] > 154 and GT_Dev.Y[0] < 192):
                    print("MINUS button\r\n")
                    ReFlag = 1
                    digit = (digit - 1) % 10
                    draw_pwd_digit(image, digit)
                    epd.displayPartial(epd.getbuffer(image))
                elif(GT_Dev.X[0] > 74 and GT_Dev.X[0] < 112 and GT_Dev.Y[0] > 202 and GT_Dev.Y[0] < 240):
                    print("ERASE button\r\n")
                    ReFlag = 1
                elif(GT_Dev.X[0] > 26 and GT_Dev.X[0] < 64 and GT_Dev.Y[0] > 10 and GT_Dev.Y[0] < 48):
                    print("DECRYT button\r\n")
                    ReFlag = 1
                    Page="show_key"
                    print("Mounting ecryptfs partition…")
                    # try to umount by default
                    try:
                        subprocess.run(["sudo umount /home/pi/.tezos-signer-encrypted"], shell=True, check=True)
                    except subprocess.CalledProcessError:
                        print("failed to umount dir, but that's fine")

                    # mount
                    # Uses a plain text password for the PoC
                    mount_command = ["sudo mount -t ecryptfs -o \"rw,key=passphrase:passphrase_passwd=\"blsigner\",ecryptfs_cipher=aes,ecryptfs_key_bytes=16,ecryptfs_passthrough=n,ecryptfs_enable_filename_crypto=n,verbose=0,no_sig_cache\" /home/pi/.tezos-signer-encrypted/ /home/pi/.tezos-signer-encrypted/"]

                    try:
                        subprocess.run(mount_command, shell=True, check=True)
                        print("Mounted successfully!")
                    except subprocess.CalledProcessError as e:
                        print(f"Error: {e}")

                    show = Image.open(os.path.join(picdir, 'show_addr.bmp'))
                    addr_image = Image.new("1", (250,20), 1)
                    addr_draw = ImageDraw.Draw(addr_image)
                    # tz4 addr is hardcoded for the PoC
                    addr_draw.text((0,0), "tz4GGZ1E2i4UFchCTMB3VgdDYT9CcxQpAWWd", font=font12, fill=0)
                    addr_rotated = addr_image.rotate(90, expand=True)
                    show.paste(addr_rotated,(30,0))
                    epd.displayPartBaseImage(epd.getbuffer(show))

            if(Page == "show_key"):
                if(GT_Dev.X[0] > 74 and GT_Dev.X[0] < 112 and GT_Dev.Y[0] > 10 and GT_Dev.Y[0] < 110):
                    print("VALIDATE button\r\n")

                    # Run octez-signer trough script
                    print("Running octez-signer")
                    process = subprocess.Popen(
                        ["/home/pi/launch_signer.sh"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        preexec_fn=os.setsid
                    )

                    ReFlag = 1
                    Page = "unencrypted"
                    lockscreen = Image.new("1", (122,250), 1)
                    lockscreen_draw = ImageDraw.Draw(lockscreen)
                    lockscreen_draw.text((0,(122-15)/2), "BLSigner Unikey v.0", font=font12, fill=0)
                    rotated = lockscreen.rotate(90, expand=True)
                    lockscreen.paste(rotated, (0,10))

                    xtz = Image.open(os.path.join(picdir, 'tezos-xtz-logo.bmp'))
                    width, height = xtz.size
                    new_height = round(height//1.3)
                    xtz = xtz.resize((round(width//1.3), new_height))
                    xtz = xtz.rotate(90, expand=True)
                    lockscreen.paste(xtz,((122-new_height)//2,160))

                    epd.displayPartBaseImage(epd.getbuffer(lockscreen))

            # Unencrypted menu
            if(Page == "unencrypted"):
                ReFlag = 1
                print("DEVICE IS UNENCRYPTED\r\n")


except IOError as e:
    logging.info(e)

except KeyboardInterrupt:
    logging.info("ctrl + c:")
    print("Shutting down BLSigner Unikey")
    flag_t = 0
    epd.sleep()
    time.sleep(2)
    t.join()
    epd.Dev_exit()
    exit()
