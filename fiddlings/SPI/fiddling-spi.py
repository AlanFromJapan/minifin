# Open the SPI0 interface for communication with SPI devices as master and send welcome messages every 1 second

import spidev
import time
spi = spidev.SpiDev()
spi.open(0, 0)  # Open SPI0 interface, chip select 0
spi.max_speed_hz = 50000

try:
    print("start sending welcome messages - stop with Ctrl-C")
    while True:
        spi.xfer2([0x01, 0x02, 0x03])  # Send welcome message (example)
        time.sleep(1)
        print("Sent welcome message")
finally:
    spi.close()  # Close the SPI interface when done

    