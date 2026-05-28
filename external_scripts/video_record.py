import time
import signal
import logging
from pathlib import Path
from datetime import datetime
import sys
import RPi.GPIO as GPIO

# LED BOARD
import board
import neopixel

# Camera
from picamera2 import Picamera2
from picamera2.encoders import H264Encoder
from picamera2.outputs import FfmpegOutput

PROJECT_DIR = Path(__file__).resolve().parent


logging.info("Photochamber is starting")

#Button Pin
BUTTON_PIN = 17

#LED Board settings
LED_PIN = board.D18
BRIGHTNESS = 0.1
LED_COUNT = 64

#Video directory
VIDEO_DIR = PROJECT_DIR/"videos"

#global states
recording = False
current_output = None
should_exit = False

#Initializing Touch Button
logging.info("Initialize touch button")
GPIO.setmode(GPIO.BCM)
GPIO.setup(BUTTON_PIN, GPIO.IN)

#Initializing LED Board
logging.info("Initialize LED Board")
ledboard = neopixel.NeoPixel(
    LED_PIN,
    LED_COUNT,
    brightness = BRIGHTNESS,
    auto_write = True
)
ledboard.fill((0,0,0))

#Initializing Camera
logging.info("Initialize Camera")
VIDEO_DIR.mkdir(exist_ok=True)
picam2 = Picamera2()
config = picam2.create_video_configuration(
    main={"size":(1640, 1232)}
)
picam2.configure(config)

picam2.set_controls({
    "AwbEnable":False,
    "ColourGains": (1.5, 1.5)
})


def start_video():
    global recording
    global current_output

    try:
        logging.info("Recording starting ...")
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = VIDEO_DIR / f"video_{timestamp}.mp4"
        encoder = H264Encoder(bitrate=10_000_000)
        current_output=FfmpegOutput(str(filename))
        picam2.start_recording(
            encoder,
            current_output
        )
        ledboard.fill((255,255,139))
        recording = True
        logging.info("Recording started")


    except Exception as e:
        logging.exception("Start Recording Error %s", e)

def stop_video():
    global recording
    global current_output
    global should_exit

    try:
        logging.info("Stop recording ...")
        picam2.stop_recording()
        ledboard.fill((0,0,0))
        recording=False
        current_output=None
        should_exit = True
        logging.info("Stopped recording")
    except Exception as e:
        logging.exception("Stop Recording Error %s", e)

def toggle_video(channel):
    global recording

    try:
        logging.info("Button clicked")
        time.sleep(0.05)
        state = GPIO.input(BUTTON_PIN)
        if state:
            if recording:
                stop_video()
            else:
                start_video()

    except Exception as e:
        logging.exception("Toggle video error %s", e)


def cleanup(signum=None, frame=None):
    logging.info("Cleanup started ...")
    try:
        if recording:
            stop_video()
    except Exception as e:
        logging.exception("Cleanup error %s", e)
    ledboard.fill((0,0,0))
    GPIO.cleanup()
    logging.info("Cleanup finished")
    sys.exit(0)


signal.signal(signal.SIGINT, cleanup)
signal.signal(signal.SIGTERM, cleanup)

#GPIO Event
GPIO.add_event_detect(
    BUTTON_PIN,
    GPIO.RISING,
    callback=toggle_video,
    bouncetime=500
)

logging.info("Photochamer Ready")
logging.info("Press the button to start or stop")

try:
    while not should_exit:
        time.sleep(1)
except:
    cleanup()