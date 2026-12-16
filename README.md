# Minifin : a minimal headless jellyfin client

## Purpose

Run small client in python on a cheapo Raspberry pi zero clone, so my kids can listen to music and discover our music library without touching a PC or a smartphone (still young).

## How

Many thanks to !
- `jellyfin-apiclient-python` library (https://github.com/jellyfin/jellyfin-apiclient-python)

## Hardware

A Raspberry Pi Zero W would work, but I'm running on stuff I found in my drawer a **[BananaPi M2 Zero](https://docs.banana-pi.org/en/BPI-M2_Zero/BananaPi_BPI-M2_Zero)**
- CPU: Allwinner H3/H2+, Quad-core Cortex-A7.
- 512MB DDR 3 SDRAM.
- WiFi (AP6212/K016) & BT onboard.(The WiFi chip of K016 does not support 5G WiFi.)
- Mini HDMI.
- 40 Pin Raspberry Pi-compatible GPIO, including UART, SPI, I2C, etc.

## OS Setup 

### OS installation

Use the **Armbian_23.5.0-trunk.121_Bananapim2zero_bookworm_edge_6.2.11** image, it's OLD but it works flawlessly, if you get it to the SD card. 

### SPI

1. Enable in `armbian-config` the SPI0 interface (spidev)
1. `/dev/spidev0.0` not showing? Then edit `/boot/armbienEnv.txt`, add `param_spidev_spi_bus=0` and reboot
1. `echo spidev | sudo tee -a /etc/modules` to load spidev at each reboot (or once with `sudo modprobe spidev`)

### Wifi

Trick that made me loss an evening: the Wifi needs an *external antenna*, otherwise it is absolutely unreliable and unusable.

### Sound setup

I will use a cheapo 2 USD USB soundcard from Aliexpress, so it needs a little setup.

Thanks to https://forum.armbian.com/topic/53378-enable-audio-outputinput-with-usb-sound-card-dongle-on-amlogic-tv-boxes/
OS Setup: 

- `sudo apt install ffmpeg --yes`
- `sudo apt install -y smplayer  alsa-oss alsa-tools alsa-utils alsamixergui pulseaudio pavucontrol pavumeter` removed alsa-base that wasn't found (deprecated -> it's in alsa-utils now)
- reboot, that works

### Sound management

It's using ALSA (Advanced Linux Sound Architecture), and there's a few useful command I'll keep here for memory:
- `amixer` see the volume and controllers
- `amixer sset Master 20%` set master volume to 20%

## Setup and playback

Install Python dependencies with `pip install -r src/requirements.txt` and install
FFmpeg's `ffplay` executable using your system package manager. Configure
`src/config.py` (copy `src/config.example.py` if needed) with your Jellyfin
server URL and account. Use a unique `unique_id` for each device. The config
file contains credentials and is ignored by Git; keep it private. Leave
`auth_ssl` enabled to verify HTTPS certificates.

Run `python src/minifin.py` to play one randomly selected song, or
`python src/minifin.py --search "song name"` to play a random matching song.
Press Ctrl+C to stop playback. The account must have access to a music library,
and the machine must have a working audio output.

## Screen

The screen is a ST7735 1.8 inch screen from WeAct https://github.com/WeActStudio/WeAct-ST7735 bought here https://ja.aliexpress.com/item/1005001474889969.html.

Since I will dev in python, I will reuse this most likely https://github.com/pimoroni/st7735-python/tree/main



# Development

## Why you not using VS.Code Remote extension?

(question from smart people or future me, probably including some form of slur) ... because the VS.Code Server that it needs to install is not available for the obscure ARM32 variant the Banana Pi M2 Zero runs! So I made my own CICD to code on my PC and push/run the code to the board.

## That's the CICD folder

Make a SSH-passwordless setup, you'll thank me later: 
```
Generate RSA key	> ssh-keygen -t rsa -b 4096 -C "email@example.com"
Copy key to server	> ssh-copy-id user@server
Log in with key	    > ssh user@server
```
Taken from https://linuxize.com/post/how-to-setup-passwordless-ssh-login/

What's what:
- `push_run.sh` rsync local changes to the board
- `rsync-exclude.txt` what to NOT rsync