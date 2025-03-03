#!/usr/bin/python
# -*- coding:utf-8 -*-
import sys
import os

from numpy import full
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

    # Drawing on the image
    font15 = ImageFont.truetype(os.path.join(fontdir, 'Font.ttc'), 15)
    font24 = ImageFont.truetype(os.path.join(fontdir, 'Font.ttc'), 24)

    image = Image.open(os.path.join(picdir, 'pwd_input_validate.bmp'))
    epd.displayPartBaseImage(epd.getbuffer(image))

    # epd.displayPartBaseImage(epd.getbuffer(image))

    # # Define text properties
    # text = "Hello"

    # # Create a separate image for the text
    # text_image = Image.new("1", (200, 50), 255)  # White background
    # text_draw = ImageDraw.Draw(text_image)
    # text_draw.text((10, 10), text, font=font15, fill=0)  # Black text

    # # Rotate the text image by 90° (or adjust as needed)
    # rotated_text = text_image.rotate(90, expand=True)  # Change to 90, 270, etc.

    # # Paste the rotated text onto the main image
    # image.paste(rotated_text, (10, 10))  # Adjust position accordingly

    # epd.displayPartial(epd.getbuffer(image))


    # full_image = Image.new("1", (200, 50), 255)
    # full_draw = ImageDraw.Draw(full_image)
    # full_draw.text((10, 10), "Full Update", font=font15, fill=0)
    # rotated = full_image.rotate(90, expand=True)
    # image.paste(rotated, (10, 10))
    # print("Full Update...")
    # epd.display(epd.getbuffer(image))
    # time.sleep(2)

    part_image = Image.new("1", (150, 50), 255)
    part_draw = ImageDraw.Draw(part_image)
    part_draw.text((10, 10), "Password: ********", font=font15, fill=0)
    rotated = part_image.rotate(90, expand=True)
    image.paste(rotated, (10, 100))

    # Try Partial Update
    print("Attempting Partial Update...")
    epd.displayPartial(epd.getbuffer(image))
    time.sleep(1)

    print("DEVICE IS READY")

    epd.init(epd.PART_UPDATE)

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
                elif(GT_Dev.X[0] > 74 and GT_Dev.X[0] < 112 and GT_Dev.Y[0] > 106 and GT_Dev.Y[0] < 144):
                    print("DIGIT button\r\n")
                    ReFlag = 1
                elif(GT_Dev.X[0] > 74 and GT_Dev.X[0] < 112 and GT_Dev.Y[0] > 154 and GT_Dev.Y[0] < 192):
                    print("MINUS button\r\n")
                    ReFlag = 1
                elif(GT_Dev.X[0] > 74 and GT_Dev.X[0] < 112 and GT_Dev.Y[0] > 202 and GT_Dev.Y[0] < 240):
                    print("ERASE button\r\n")
                    ReFlag = 1
                elif(GT_Dev.X[0] > 26 and GT_Dev.X[0] < 64 and GT_Dev.Y[0] > 10 and GT_Dev.Y[0] < 48):
                    print("DECRYT button\r\n")
                    ReFlag = 1
                    Page="unencrypted"
                    print("Mounting ecryptfs partition…")
                    unencrypted = Image.new("1", (122,250), 1)
                    opened_lock = Image.open(os.path.join(picdir, 'opened_lock.bmp'))
                    opened_lock = opened_lock.rotate(90, expand=True)
                    unencrypted.paste(opened_lock,(5,64))
                    epd.displayPartBaseImage(epd.getbuffer(unencrypted))

            if(Page == "unencrypted"):
                ReFlag = 1
                print("DEVICE IS UNENCRYPTED\r\n")


except IOError as e:
    logging.info(e)

except KeyboardInterrupt:
    logging.info("ctrl + c:")
    flag_t = 0
    epd.sleep()
    time.sleep(2)
    t.join()
    epd.Dev_exit()
    exit()
