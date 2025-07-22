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
from pathlib import Path
import json

logging.basicConfig(level=logging.DEBUG)
flag_t = 1

init_mode = False
entered_digits = []
password_stage = 0
first_password = []
signer_data_dir = "/home/pi/.tezos-signer-encrypted/"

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
    digit_draw.text((0, 0), str(value), font=font24, fill=0)  # use 'value' not 'digit'
    digit_rotated = digit_image.rotate(90, expand=True)
    image.paste(digit_rotated, (80, (250//2)-(24//2) - 4 ))

def Read_BMP(File, x, y):
    newimage = Image.open(os.path.join(picdir, File))
    image.paste(newimage, (x, y))

def is_json_file(filepath):
    try:
        with open(filepath, 'r') as f:
            json.load(f)
        return True
    except (json.JSONDecodeError, FileNotFoundError):
        return False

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

    # Check if encrypted dir exists
    enc_dir = Path(signer_data_dir)
    if not enc_dir.exists():
        print("Encrypted directory not found, switching to INIT mode.")
        init_mode = True
        Page = "init"
    else:
        Page = "menu"

    if Page == "menu":
        image = Image.open(os.path.join(picdir, 'pwd_input.bmp'))
        # Create layout to display the password
        pwd = Image.new("1", (150, 50), 1)
        pwd_draw = ImageDraw.Draw(pwd)
        pwd_draw.text((10, 10), "Password:", font=font15, fill=0)
        pwd_rotated = pwd.rotate(90, expand=True)
        image.paste(pwd_rotated, (10, 100))
    elif Page == "init":
        image = Image.open(os.path.join(picdir, 'pwd_input.bmp'))
        pwd = Image.new("1", (150, 50), 1)
        pwd_draw = ImageDraw.Draw(pwd)
        pwd_draw.text((10, 10), "Create Password", font=font15, fill=0)
        pwd_rotated = pwd.rotate(90, expand=True)
        image.paste(pwd_rotated, (10, 100))
    epd.displayPartBaseImage(epd.getbuffer(image))


    # Default digit for the password input
    digit = 5

    # Create layout to display the digit to be updated
    draw_pwd_digit(image, digit)

    # Partial screen update
    epd.displayPartial(epd.getbuffer(image))
    time.sleep(1)

    print("DEVICE IS READY")

    epd.init(epd.PART_UPDATE)

    while(1):
        # Sleeping seems to be a bad idea for the touch screen input, it seems to double some touches
        # time.sleep(0.5)

        # Read the touch input
        gt.GT_Scan(GT_Dev, GT_Old)
        if(GT_Old.X[0] == GT_Dev.X[0] and GT_Old.Y[0] == GT_Dev.Y[0] and GT_Old.S[0] == GT_Dev.S[0]):
            continue

        if(GT_Dev.TouchpointFlag):
            GT_Dev.TouchpointFlag = 0

            if Page == "init":
                 #main menu
                if (GT_Dev.X[0] > 74 and GT_Dev.X[0] < 112 and GT_Dev.Y[0] > 10 and GT_Dev.Y[0] < 48):
                    print("VALIDATE button\r\n")
                    entered_digits.append(digit)
                    entered_digits_len = len(entered_digits)
                    if entered_digits_len == 4:
                        print("VALIDATE button, show ok button\r\n")
                        image = Image.open(os.path.join(picdir, 'pwd_input_validate.bmp'))
                        pwd = Image.new("1", (150, 50), 1)
                        pwd_draw = ImageDraw.Draw(pwd)
                        masked_pwd = '*' * len(entered_digits)
                        pwd_draw.text((10, 10), f"Password: {masked_pwd}", font=font15, fill=0)
                        pwd_rotated = pwd.rotate(90, expand=True)
                        draw_pwd_digit(image, digit)
                        image.paste(pwd_rotated, (10, 100))
                        epd.displayPartial(epd.getbuffer(image))
                    else:
                        print("VALIDATE button\r\n")
                        # Update password field with new number of "*"
                        pwd = Image.new("1", (150, 50), 1)
                        pwd_draw = ImageDraw.Draw(pwd)
                        masked_pwd = '*' * len(entered_digits)
                        pwd_draw.text((10, 10), f"Password: {masked_pwd}", font=font15, fill=0)
                        pwd_rotated = pwd.rotate(90, expand=True)
                        image.paste(pwd_rotated, (10, 100))  # Same location as original
                        epd.displayPartial(epd.getbuffer(image))
                elif (GT_Dev.X[0] > 74 and GT_Dev.X[0] < 112 and GT_Dev.Y[0] > 58 and GT_Dev.Y[0] < 96):
                    print("PLUS button\r\n")
                    digit = (digit + 1) % 10
                    draw_pwd_digit(image, digit)
                    epd.displayPartial(epd.getbuffer(image))
                elif(GT_Dev.X[0] > 74 and GT_Dev.X[0] < 112 and GT_Dev.Y[0] > 106 and GT_Dev.Y[0] < 144):
                    print("DIGIT button\r\n")
                elif(GT_Dev.X[0] > 74 and GT_Dev.X[0] < 112 and GT_Dev.Y[0] > 154 and GT_Dev.Y[0] < 192):
                    print("MINUS button\r\n")
                    digit = (digit - 1) % 10
                    draw_pwd_digit(image, digit)
                    epd.displayPartial(epd.getbuffer(image))
                elif(GT_Dev.X[0] > 74 and GT_Dev.X[0] < 112 and GT_Dev.Y[0] > 202 and GT_Dev.Y[0] < 240):
                    print("ERASE button\r\n")
                    entered_digits = []  # ✅ Clear password digits

                    # Reset password field
                    image = Image.open(os.path.join(picdir, 'pwd_input.bmp'))
                    pwd = Image.new("1", (150, 50), 1)
                    pwd_draw = ImageDraw.Draw(pwd)
                    pwd_draw.text((10, 10), "Password: ", font=font15, fill=0)
                    pwd_rotated = pwd.rotate(90, expand=True)
                    image.paste(pwd_rotated, (10, 100))
                    draw_pwd_digit(image, digit)
                    epd.displayPartial(epd.getbuffer(image))
                elif(GT_Dev.X[0] > 26 and GT_Dev.X[0] < 64 and GT_Dev.Y[0] > 10 and GT_Dev.Y[0] < 48):
                    print("CREATE PASSWORD button\r\n")

                    if password_stage == 0:
                        first_password = list(entered_digits)
                        entered_digits.clear()
                        password_stage = 1

                        image = Image.open(os.path.join(picdir, 'pwd_input.bmp'))
                        pwd = Image.new("1", (150, 50), 1)
                        pwd_draw = ImageDraw.Draw(pwd)
                        pwd_draw.text((10, 10), "Confirm Password", font=font15, fill=0)
                        pwd_rotated = pwd.rotate(90, expand=True)
                        image.paste(pwd_rotated, (10, 100))
                        draw_pwd_digit(image, digit)
                        epd.displayPartBaseImage(epd.getbuffer(image))

                        entered_digits.clear()
                        password_stage = 1

                    elif password_stage == 1:
                        if entered_digits == first_password:
                            print("Passwords match, encrypting folder...\r\n")

                            waitingscreen = Image.new("1", (122,250), 1)
                            waitingscreen_draw = ImageDraw.Draw(waitingscreen)
                            waitingscreen_draw.text((0,(122-30)/2), "Creating encrypted", font=font12, fill=0)
                            waitingscreen_draw.text((0,(122)/2), "folder", font=font12, fill=0)
                            rotated = waitingscreen.rotate(90, expand=True)
                            waitingscreen.paste(rotated, (0,10))

                            xtz = Image.open(os.path.join(picdir, 'hourglass.bmp'))
                            width, height = xtz.size
                            new_height = round(height//1.3)
                            xtz = xtz.resize((round(width//1.3), new_height))
                            xtz = xtz.rotate(90, expand=True)
                            waitingscreen.paste(xtz,((122-new_height)//2,160))

                            epd.displayPartBaseImage(epd.getbuffer(waitingscreen))

                            os.makedirs(signer_data_dir, exist_ok=True)

                            # Encrypt the dir using the entered password
                            passphrase = ''.join(str(d) for d in entered_digits)
                            encrypt_cmd = f"""sudo mount -t ecryptfs -o "rw,key=passphrase:passphrase_passwd={passphrase},ecryptfs_cipher=aes,ecryptfs_key_bytes=16,ecryptfs_passthrough=n,ecryptfs_enable_filename_crypto=n,verbose=0,no_sig_cache" {signer_data_dir} {signer_data_dir}"""
                            try:
                                subprocess.run(encrypt_cmd, shell=True, check=True)
                                print("Encryption successful.\r\n")

                                waitingscreen = Image.new("1", (122,250), 1)
                                waitingscreen_draw = ImageDraw.Draw(waitingscreen)
                                waitingscreen_draw.text((0,(122-15)/2), "Generating first key", font=font12, fill=0)
                                rotated = waitingscreen.rotate(90, expand=True)
                                waitingscreen.paste(rotated, (0,10))

                                xtz = Image.open(os.path.join(picdir, 'hourglass.bmp'))
                                width, height = xtz.size
                                new_height = round(height//1.3)
                                xtz = xtz.resize((round(width//1.3), new_height))
                                xtz = xtz.rotate(90, expand=True)
                                waitingscreen.paste(xtz,((122-new_height)//2,160))

                                epd.displayPartial(epd.getbuffer(waitingscreen))

                                gen_key1_cmd = f"""/home/pi/arm64-octez-signer -d {signer_data_dir} gen keys key1 -s bls"""
                                subprocess.run(gen_key1_cmd, shell=True, check=True)
                                print("Key generated.\r\n")

                                waitingscreen = Image.new("1", (122,250), 1)
                                waitingscreen_draw = ImageDraw.Draw(waitingscreen)
                                waitingscreen_draw.text((0,(122-15)/2), "Generating second key", font=font12, fill=0)
                                rotated = waitingscreen.rotate(90, expand=True)
                                waitingscreen.paste(rotated, (0,10))

                                xtz = Image.open(os.path.join(picdir, 'hourglass.bmp'))
                                width, height = xtz.size
                                new_height = round(height//1.3)
                                xtz = xtz.resize((round(width//1.3), new_height))
                                xtz = xtz.rotate(90, expand=True)
                                waitingscreen.paste(xtz,((122-new_height)//2,160))

                                epd.displayPartial(epd.getbuffer(waitingscreen))

                                gen_key2_cmd = f"""/home/pi/arm64-octez-signer -d {signer_data_dir} gen keys key2 -s bls"""
                                subprocess.run(gen_key2_cmd, shell=True, check=True)
                                print("Key generated.\r\n")

                                # Load the file
                                with open(f"""{signer_data_dir}public_key_hashs""", 'r') as f:
                                    data = json.load(f)

                                # Extract the "value" fields into a list
                                keys = [entry['value'] for entry in data if 'value' in entry]
                                entered_digits.clear()
                                Page = "show_key"

                                show = Image.open(os.path.join(picdir, 'show_addr.bmp'))
                                addr_image = Image.new("1", (250,40), 1)
                                addr_draw = ImageDraw.Draw(addr_image)
                                # draw.text(x,y)
                                addr_draw.text((0,20), keys[0], font=font12, fill=0)
                                addr_draw.text((0,0), keys[1], font=font12, fill=0)
                                addr_rotated = addr_image.rotate(90, expand=True)
                                show.paste(addr_rotated,(30,0))
                                epd.displayPartBaseImage(epd.getbuffer(show))

                            except subprocess.CalledProcessError as e:
                                print(f"Encryption error: {e}\r\n")
                                # Optionally reset to stage 0
                                password_stage = 0
                                entered_digits.clear()

                        else:
                            print("Passwords do not match.")
                            entered_digits.clear()
                            password_stage = 0

                            image = Image.open(os.path.join(picdir, 'pwd_input.bmp'))
                            pwd = Image.new("1", (150, 50), 1)
                            pwd_draw = ImageDraw.Draw(pwd)
                            pwd_draw.text((10, 10), "Mismatch! Start over", font=font15, fill=0)
                            pwd_rotated = pwd.rotate(90, expand=True)
                            image.paste(pwd_rotated, (10, 100))
                            draw_pwd_digit(image, digit)
                            epd.displayPartBaseImage(epd.getbuffer(image))

            elif(Page == "menu"):
                #main menu
                if(GT_Dev.X[0] > 74 and GT_Dev.X[0] < 112 and GT_Dev.Y[0] > 10 and GT_Dev.Y[0] < 48):
                    print("VALIDATE button\r\n")
                    entered_digits.append(digit)
                    entered_digits_len = len(entered_digits)
                    if entered_digits_len == 4:
                        print("VALIDATE button, show ok button\r\n")
                        image = Image.open(os.path.join(picdir, 'pwd_input_validate.bmp'))
                        pwd = Image.new("1", (150, 50), 1)
                        pwd_draw = ImageDraw.Draw(pwd)
                        masked_pwd = '*' * len(entered_digits)
                        pwd_draw.text((10, 10), f"Password: {masked_pwd}", font=font15, fill=0)
                        pwd_rotated = pwd.rotate(90, expand=True)
                        draw_pwd_digit(image, digit)
                        image.paste(pwd_rotated, (10, 100))
                        epd.displayPartial(epd.getbuffer(image))
                    else:
                        print("VALIDATE button\r\n")
                        # Update password field with new number of "*"
                        pwd = Image.new("1", (150, 50), 1)
                        pwd_draw = ImageDraw.Draw(pwd)
                        masked_pwd = '*' * len(entered_digits)
                        pwd_draw.text((10, 10), f"Password: {masked_pwd}", font=font15, fill=0)
                        pwd_rotated = pwd.rotate(90, expand=True)
                        image.paste(pwd_rotated, (10, 100))  # Same location as original
                        epd.displayPartial(epd.getbuffer(image))
                elif (GT_Dev.X[0] > 74 and GT_Dev.X[0] < 112 and GT_Dev.Y[0] > 58 and GT_Dev.Y[0] < 96):
                    print("PLUS button\r\n")
                    digit = (digit + 1) % 10
                    draw_pwd_digit(image, digit)
                    epd.displayPartial(epd.getbuffer(image))
                elif(GT_Dev.X[0] > 74 and GT_Dev.X[0] < 112 and GT_Dev.Y[0] > 106 and GT_Dev.Y[0] < 144):
                    print("DIGIT button\r\n")
                elif(GT_Dev.X[0] > 74 and GT_Dev.X[0] < 112 and GT_Dev.Y[0] > 154 and GT_Dev.Y[0] < 192):
                    print("MINUS button\r\n")
                    digit = (digit - 1) % 10
                    draw_pwd_digit(image, digit)
                    epd.displayPartial(epd.getbuffer(image))
                elif(GT_Dev.X[0] > 74 and GT_Dev.X[0] < 112 and GT_Dev.Y[0] > 202 and GT_Dev.Y[0] < 240):
                    print("ERASE button\r\n")
                    entered_digits = []  # ✅ Clear password digits

                    # Reset password field
                    image = Image.open(os.path.join(picdir, 'pwd_input.bmp'))
                    pwd = Image.new("1", (150, 50), 1)
                    pwd_draw = ImageDraw.Draw(pwd)
                    pwd_draw.text((10, 10), "Password: ", font=font15, fill=0)
                    pwd_rotated = pwd.rotate(90, expand=True)
                    image.paste(pwd_rotated, (10, 100))
                    draw_pwd_digit(image, digit)
                    epd.displayPartial(epd.getbuffer(image))
                elif(GT_Dev.X[0] > 26 and GT_Dev.X[0] < 64 and GT_Dev.Y[0] > 10 and GT_Dev.Y[0] < 48):
                    print("DECRYT button\r\n")
                    print("Mounting ecryptfs partition…")
                    waitingscreen = Image.new("1", (122,250), 1)
                    waitingscreen_draw = ImageDraw.Draw(waitingscreen)
                    waitingscreen_draw.text((0,(122-15)/2), "Unlocking", font=font12, fill=0)
                    rotated = waitingscreen.rotate(90, expand=True)
                    waitingscreen.paste(rotated, (0,10))

                    xtz = Image.open(os.path.join(picdir, 'hourglass.bmp'))
                    width, height = xtz.size
                    new_height = round(height//1.3)
                    xtz = xtz.resize((round(width//1.3), new_height))
                    xtz = xtz.rotate(90, expand=True)
                    waitingscreen.paste(xtz,((122-new_height)//2,160))

                    epd.displayPartBaseImage(epd.getbuffer(waitingscreen))
                    # try to umount by default
                    try:
                        subprocess.run([f"""sudo umount {signer_data_dir}"""], shell=True, check=True)
                    except subprocess.CalledProcessError:
                        print("failed to umount dir, but that's fine")

                    # mount
                    passphrase = ''.join(str(d) for d in entered_digits)
                    mount_command = f"""sudo mount -t ecryptfs -o "rw,key=passphrase:passphrase_passwd={passphrase},ecryptfs_cipher=aes,ecryptfs_key_bytes=16,ecryptfs_passthrough=n,ecryptfs_enable_filename_crypto=n,verbose=0,no_sig_cache" {signer_data_dir} {signer_data_dir}"""
                    try:
                        subprocess.run(mount_command, shell=True, check=True)
                        print("Mounted successfully!\r\n")

                        if is_json_file(f"""{signer_data_dir}public_key_hashs"""):
                            # Load the file
                            with open(f"""{signer_data_dir}public_key_hashs""", 'r') as f:
                                data = json.load(f)

                            # Extract the "value" fields into a list
                            keys = [entry['value'] for entry in data if 'value' in entry]
                            Page="show_key"

                            entered_digits.clear()
                            show = Image.open(os.path.join(picdir, 'show_addr.bmp'))
                            addr_image = Image.new("1", (250,40), 1)
                            addr_draw = ImageDraw.Draw(addr_image)
                            # draw.text(x,y)
                            addr_draw.text((0,20), keys[0], font=font12, fill=0)
                            addr_draw.text((0,0), keys[1], font=font12, fill=0)
                            addr_rotated = addr_image.rotate(90, expand=True)
                            show.paste(addr_rotated,(30,0))
                            epd.displayPartBaseImage(epd.getbuffer(show))
                        else:
                            try:
                                subprocess.run([f"""sudo umount {signer_data_dir}"""], shell=True, check=True)
                            except subprocess.CalledProcessError:
                                print("failed to umount dir, but that's fine")
                            print("Passwords do not match.")
                            entered_digits.clear()
                            image = Image.open(os.path.join(picdir, 'pwd_input.bmp'))
                            pwd = Image.new("1", (150, 50), 1)
                            pwd_draw = ImageDraw.Draw(pwd)
                            pwd_draw.text((10, 10), "Incorrect! Retry", font=font15, fill=0)
                            pwd_rotated = pwd.rotate(90, expand=True)
                            image.paste(pwd_rotated, (10, 100))
                            draw_pwd_digit(image, digit)
                            epd.displayPartBaseImage(epd.getbuffer(image))

                    except:
                        try:
                            subprocess.run([f"""sudo umount {signer_data_dir}"""], shell=True, check=True)
                        except subprocess.CalledProcessError:
                            print("failed to umount dir, but that's fine")
                        print("Mount error.")
                        entered_digits.clear()
                        image = Image.open(os.path.join(picdir, 'pwd_input.bmp'))
                        pwd = Image.new("1", (150, 50), 1)
                        pwd_draw = ImageDraw.Draw(pwd)
                        pwd_draw.text((10, 10), "Incorrect! Retry", font=font15, fill=0)
                        pwd_rotated = pwd.rotate(90, expand=True)
                        image.paste(pwd_rotated, (10, 100))
                        draw_pwd_digit(image, digit)
                        epd.displayPartBaseImage(epd.getbuffer(image))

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
                    lockscreen_draw.text((0,(122-90)/2), "Tezos RPI BLS", font=font12, fill=0)
                    lockscreen_draw.text((0,(122-60)/2), "signer v.0", font=font12, fill=0)
                    lockscreen_draw.text((0,(122-30)/2), "Latest block", font=font12, fill=0)
                    lockscreen_draw.text((0,(122-0)/2), "  Level:", font=font12, fill=0)
                    lockscreen_draw.text((0,(122+30)/2), "Latest attestation", font=font12, fill=0)
                    lockscreen_draw.text((0,(122+60)/2), "  Level:", font=font12, fill=0)
                    rotated = lockscreen.rotate(90, expand=True)
                    lockscreen.paste(rotated, (0,10))

                    xtz = Image.open(os.path.join(picdir, 'tezos-xtz-logo.bmp'))
                    width, height = xtz.size
                    new_height = round(height//1.3)
                    xtz = xtz.resize((round(width//1.3), new_height))
                    xtz = xtz.rotate(90, expand=True)
                    lockscreen.paste(xtz,((122-new_height)//2,160))

                    refresh = Image.open(os.path.join(picdir, 'refresh.bmp'))
                    width, height = refresh.size
                    new_height = round(height//3.5)
                    refresh = refresh.resize((round(width//3.5), new_height))
                    refresh = refresh.rotate(90, expand=True)
                    lockscreen.paste(refresh,((122-new_height-40)//2,5))

                    epd.displayPartBaseImage(epd.getbuffer(lockscreen))

            # Unencrypted menu
            if(Page == "unencrypted"):
                if(GT_Dev.X[0] > 26 and GT_Dev.X[0] < 64 and GT_Dev.Y[0] > 10 and GT_Dev.Y[0] < 48):
                    ReFlag = 1
                    if is_json_file(f"""{signer_data_dir}attestation_high_watermarks"""):
                        # Load the file
                        with open(f"""{signer_data_dir}attestation_high_watermarks""", 'r') as f:
                            data = json.load(f)
                        for network_key, delegates in data.items():
                            for delegate, info in delegates.items():
                                attested_level = info.get('level')
                                print(f"""Delegate: {delegate}, Level: {attested_level}""")
                    else:
                        attested_level = 0
                    if is_json_file(f"""{signer_data_dir}block_high_watermarks"""):
                        # Load the file
                        with open(f"""{signer_data_dir}block_high_watermarks""", 'r') as f:
                            data = json.load(f)
                        for network_key, delegates in data.items():
                            for delegate, info in delegates.items():
                                baked_level = info.get('level')
                                print(f"""Delegate: {delegate}, Level: {baked_level}""")
                    else:
                        baked_level = 0

                    lockscreen = Image.new("1", (122,250), 1)
                    lockscreen_draw = ImageDraw.Draw(lockscreen)
                    lockscreen_draw.text((0,(122-90)/2), "Tezos RPI BLS", font=font12, fill=0)
                    lockscreen_draw.text((0,(122-60)/2), "signer v.0", font=font12, fill=0)
                    lockscreen_draw.text((0,(122-30)/2), "Latest block", font=font12, fill=0)
                    lockscreen_draw.text((0,(122-0)/2), f"  Level: {baked_level}", font=font12, fill=0)
                    lockscreen_draw.text((0,(122+30)/2), "Latest attestation", font=font12, fill=0)
                    lockscreen_draw.text((0,(122+60)/2), f"  Level: {attested_level}", font=font12, fill=0)
                    rotated = lockscreen.rotate(90, expand=True)
                    lockscreen.paste(rotated, (0,10))

                    xtz = Image.open(os.path.join(picdir, 'tezos-xtz-logo.bmp'))
                    width, height = xtz.size
                    new_height = round(height//1.3)
                    xtz = xtz.resize((round(width//1.3), new_height))
                    xtz = xtz.rotate(90, expand=True)
                    lockscreen.paste(xtz,((122-new_height)//2,160))

                    refresh = Image.open(os.path.join(picdir, 'refresh.bmp'))
                    width, height = refresh.size
                    new_height = round(height//3.5)
                    refresh = refresh.resize((round(width//3.5), new_height))
                    refresh = refresh.rotate(90, expand=True)
                    lockscreen.paste(refresh,((122-new_height-40)//2,5))
                    epd.displayPartial(epd.getbuffer(lockscreen))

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

except NameError:
    print("DEVICE IS READY\r\n")
    time.sleep(2)
    exit()
