Tests the SPI interface of the BananaPi M2 Zero.
Hacked and slashed from https://github.com/TuryRx/Banana-pi-m2-zero-GPIO/tree/master (thanks for sharing!)

1. Enabled in the armbian-config the SPI0 interface
1. Checking the (diagram)[https://drive.google.com/drive/folders/0B4PAo2nW2KfnflVqbjJGTFlFTTd1b1o1OUxDNk5ackVDM0RNUjBpZ0FQU19SbDk1MngzZWM?resourcekey=0-ZRCiv304nGzvq-w7lwnpjg] for SPI0 it's pins 19(MOSI)/21(MISO)/23(SCLK)/26(CS - Enabled)
1. It will want you to build the package so `sudo apt install python3-dev libgpiod2 python3-libgpiod gpiod --yes`
1. `/dev/spidev0.0` not showing? >>> Edit `/boot/armbienEnv.txt`, add `param_spidev_spi_bus=0` and reboot
1. `echo spidev | sudo tee -a /etc/modules` to load spidev at each reboot (or once with `sudo modprobe spidev`)


```bash
NOPE ! git clone https://github.com/adafruit/Adafruit_Python_GPIO.git


git clone https://github.com/LeMaker/RPi.GPIO_BP -b bananapi

cd /RPi.GPIO_BP
python setup.py install                 
sudo python setup.py install
```

# Looks like this worked!
1. https://forum.banana-pi.org/t/banana-pi-m2-zero-gpio-with-python/12425/2
1. https://github.com/rlatn1234/pyGPIO2.git
1. sudo python3 setup.py install


============================================================================================


RK3328 - how to enable SPI - Beginners - Armbian Community Forums
How to enable SPI - Allwinner sunxi - Armbian Community Forums
GitHub - vsergeev/python-periphery: A pure Python 2/3 library for peripheral I/O (GPIO, LED, PWM, SPI, I2C, MMIO, Serial) in Linux. · GitHub
SPIDEV not found in ARMBIAN with BPI M2z - Banana Pi SBCs design / BPI-M2+/BPI-M2 Zero/BPI-P2 Zero(H3) - banana pi single board computer open source project official forum BPI team
GitHub - longview/BPi-M2Zero: Various configs and stuff for Banana Pi M2-Zero · GitHub



Run sudo armbian-config, enable the board’s SPI/spidev overlay under System → Hardware, reboot, then verify that /dev/spidev*.0 exists. If your board is not supported by the menu, configure the correct device-tree overlay manually in /boot/armbianEnv.txt. armbian.comarmbian.com+1
Recommended method

    Start the Armbian configuration utility:

    BashCopy
    sudo armbian-config

    Open:

    TextCopy
    System → Hardware

    Enable the SPI option, usually named something like:

    TextCopy
    spi-spidev

    The exact overlay name depends on the board and kernel. Armbian uses device-tree overlays to enable hardware such as SPI, I²C, GPIO, and displays. armbian.comarmbian.com
    Save the changes and reboot:

    BashCopy
    sudo reboot

    Check whether the SPI device appeared:

    BashCopy
    ls -l /dev/spidev*

    Typical output is:

    TextCopy
    /dev/spidev0.0

    or:

    TextCopy
    /dev/spidev1.0

    Confirm the kernel detected SPI:

    BashCopy
    lsmod | grep -i spi

    dmesg | grep -i spi

Manual configuration
If armbian-config does not show SPI, inspect the available overlays:

BashCopy
ls /boot/dtb/overlay/

Also read the board-specific overlay documentation:

BashCopy
grep -i -A5 -B5 spi /boot/dtb/overlay/README*

Edit the boot environment:

BashCopy
sudo nano /boot/armbianEnv.txt

A common configuration is:

IniCopy
overlays=spi-spidev

param_spidev_spi_bus=0

For a different SPI controller, use the appropriate bus number:

IniCopy
overlays=spi-spidev

param_spidev_spi_bus=1

Then reboot:

BashCopy
sudo reboot

The exact overlay and bus parameter are board-specific; examples from Armbian systems include spi-spidev with param_spidev_spi_bus=0 or 1. armbian.comarmbian.com+1
Load the userspace SPI driver
If /dev/spidev* is still missing, ensure the spidev module is loaded:

BashCopy
sudo modprobe spidev

To load it automatically at boot:

BashCopy
echo spidev | sudo tee -a /etc/modules

Then reboot and check again:

BashCopy
ls -l /dev/spidev*

Troubleshooting

    No SPI option in armbian-config: the board’s device tree may not provide an SPI overlay, or the selected kernel may not support it.
    /dev/spidev* is absent: check the overlay name, SPI bus number, and board-specific README under /boot/dtb/overlay/.
    dmesg shows no SPI messages: the overlay may not have loaded. Check the boot configuration and reboot.
    SPI pins do not work: verify the board’s pin header mapping. SPI may be disabled because the same pins are assigned to UART, I²C, or another peripheral.
    SPI flash is connected: do not enable spidev on the same chip-select used by an SPI-NOR flash device; use the appropriate spi-jedec-nor configuration instead. CSDNCSDN

A successful setup normally ends with a device such as /dev/spidev0.0 or /dev/spidev1.0; the correct number depends on the board’s device tree and physical SPI bus.
