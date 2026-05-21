import machine
import time
from utime import sleep

BTN_CNT = 3 # the value used to iterate for button-pins appending
INPUT_COUNT = 3

BUTTON_START_ID = 16 #the value from which the pins of the buttons start
LED_PINS = 8  # the value used to iterate for LED-pins appending
LED_NAME = 'LED_PIN'
last_button_time_stamp = 0 # initializing timestamp of the last button press with 0
key_presses = [] # List to store the pins of the buttons pressed

# Extract the numeric pin id from the passed in Pin instance
def PinId(pin):
    # Pin(17, mode=IN, pull=PULL_DOWN)
    # the pin value is in the format above
    # and the pin id, i.e. 7 or 17, can be single or double digit
    # So, we filter the characters 4-6, 
    # which would be '7,' or '17' depending on the pin,
    # then, we remove any ',' character at the end
    # and we are left with the numeric value of the pin, i.e. 7 or 17
    # return int(str(pin)[4:6].rstrip(","))
    return int(str(pin)[8:11].rstrip(","))
    # Extracts the numeric pin ID from the given Pin instance.
    # The pin ID is used to identify the specific button pressed.

def interrupt_callback(pin):
    global last_button_time_stamp
    cur_button_ts = time.ticks_ms() #returns increasing milliseconds counting for the time of button pressing
    button_press_delta = cur_button_ts - last_button_time_stamp
    if button_press_delta > 200: #checking if the button pressed for the duration to be considered pressed
        last_button_time_stamp = cur_button_ts
        key_presses.append(pin) 
        #taking the pin of each pressed button
        # Call the PinId method to get the numeric pin value
        print(f'key press: {PinId(pin) - BUTTON_START_ID}')

def main():
    global key_presses
    global last_button_time_stamp
    PASSCODE_LENGTH = 0

    buttons = []
    for btn_idx in range(0, BTN_CNT):
        buttons.append(machine.Pin(BUTTON_START_ID + btn_idx, machine.Pin.IN, machine.Pin.PULL_DOWN))
        buttons[-1].irq(trigger=machine.Pin.IRQ_FALLING, handler=interrupt_callback)
    # we append all the possible pins for the button
    PASS_CODE = [buttons[0], buttons[2], buttons[1]]
    #the format of the passcode with appended button values 
    PASSCODE_LENGTH = len(PASS_CODE)

    leds = []
    for i in range(6,16):
        leds.append(machine.Pin(i, machine.Pin.OUT))
    #we append all the possible pins for the LEDs

    s0 = machine.Pin(28, machine.Pin.OUT) 
    s1 = machine.Pin(27, machine.Pin.OUT)
    #the selectors of the mux 
    mux_in = machine.Pin(26, machine.Pin.IN, machine.Pin.PULL_DOWN)
    last_decimal_val = None

    while True:
        # Continuously loop to read the value from the multiplexer
        # and update the selected output if it changes
        decimal_val = 0  # Initialize variable to hold the decimal value
        bit_number = 0   # Initialize variable to keep track of the bit number
        # Loop over the two possible states of selector0
        for selector0_val in range(2):
            # Set the value of selector0 pin to the current state
            s0.value(selector0_val)
            # Loop over the two possible states of selector1
            for selector1_val in range(2):
                # Set the value of selector1 pin to the current state
                s1.value(selector1_val)
                # Read the value from the multiplexer input pin
                # and calculate the decimal value based on the current selector states
                decimal_val += (pow(2, bit_number) * mux_in.value())
                # Increment the bit number for the next iteration
                bit_number += 1
                sleep(0.02)

        if last_decimal_val != decimal_val:
            #checking if the last decimal value so that if it is changed we will assign the new value
            last_decimal_val = decimal_val 
            print(f'selected output: {last_decimal_val}')
            #declaring the selected output to the user

        # Passcode checking and LED toggling logic
        if len(key_presses) >= PASSCODE_LENGTH: # Check if the number of key presses is sufficient for a passcode
            if key_presses[:PASSCODE_LENGTH] == PASS_CODE: # Check if the first PASSCODE_LENGTH key presses match the predefined passcode
                print('correct passcode') # Print a message indicating that the correct passcode was entered
                if last_decimal_val <= LED_PINS: # Check if the last decimal value is within the valid LED range
                    print(f'toggling: {last_decimal_val}') # Print the decimal value of the selected output being toggled
                    leds[last_decimal_val+1].toggle() # Toggle the LED associated with the last decimal value plus one (assuming LED indexing starts from 1)
                    key_presses = []# Clear the key presses list
                else:
                    print(f'invalid output: {last_decimal_val}, valid range: 0-{LED_PINS - 1}, doing nothing')
                    key_presses = [] # Clear the key presses list
            else:
                print('wrong passcode') # Print a message indicating that the entered passcode is incorrect
                print('')
                key_presses = key_presses[PASSCODE_LENGTH:] # Remove the first PASSCODE_LENGTH elements from the key presses list

        sleep(0.1)

if __name__ == "__main__":
    main()

