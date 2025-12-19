import Hobot.GPIO as GPIO
import time
import os
import signal
import sys
import threading
import capture_photos
import bw_filter
import vintage_filter
import analyze_photo   # face analysis


BUTTON_CAPTURE = 13   # Physical pin for the capture button (BOARD numbering, GPIO27)
LED_CAPTURE   = 31    # Physical pin for the capture LED (GPIO6)


BUTTON_FILTER = 29    # Physical pin for the filter button (GPIO5)
LED_BW        = 22    # LED to indicate Black & White filter (pin 36, GPIO16)
LED_VINTAGE   = 37    # LED to indicate Vintage filter (pin 37, GPIO26)


PHOTO_DIR         = "photos"          # Folder for original photos
PHOTO_BW_DIR      = "photos_bw"       # Folder for B&W photos
PHOTO_VINTAGE_DIR = "photos_vintage"  # Folder for vintage photos


# Ensure all photo directories exist
for d in (PHOTO_DIR, PHOTO_BW_DIR, PHOTO_VINTAGE_DIR):
    os.makedirs(d, exist_ok=True)


exit_flag = False  # Global flag to request a clean shutdown from another thread


def cleanup_and_exit():
    """Safely release resources and exit the program."""
    print("\nCleaning up...")
    capture_photos.close_camera()  # Close the camera resource from capture_photos module
    GPIO.cleanup()                 # Reset GPIO pins to a safe state
    print("Cleanup complete. Exiting.")
    sys.exit(0)


def signal_handler(sig, frame):
    """Handle Ctrl+C or termination signals by cleaning up first."""
    print(f"\nReceived signal {sig}.")
    cleanup_and_exit()


# Register signal handlers for graceful termination
signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)


def listen_for_exit():
    """
    Background thread: waits for the user to type 'q' and Enter.
    When that happens, sets exit_flag so the main loop can stop.
    """
    global exit_flag
    while True:
        user_input = input()
        if user_input.lower() == 'q':
            print("Exit command received.")
            exit_flag = True
            break


def main():
    global exit_flag

    # Configure GPIO numbering and directions
    GPIO.setmode(GPIO.BOARD)                 # Use physical pin numbering
    GPIO.setup(BUTTON_CAPTURE, GPIO.IN)      # Capture button as input
    GPIO.setup(BUTTON_FILTER, GPIO.IN)       # Filter button as input
    GPIO.setup(LED_CAPTURE, GPIO.OUT)        # Capture LED as output
    GPIO.setup(LED_BW, GPIO.OUT)             # B&W LED as output
    GPIO.setup(LED_VINTAGE, GPIO.OUT)        # Vintage LED as output

    # Ensure LEDs start in OFF state
    GPIO.output(LED_CAPTURE, GPIO.LOW)
    GPIO.output(LED_BW, GPIO.LOW)
    GPIO.output(LED_VINTAGE, GPIO.LOW)

    print("Ready (press 'q' then Enter to quit)")

    # Start background thread to listen for 'q' exit command
    listener_thread = threading.Thread(target=listen_for_exit, daemon=True)
    listener_thread.start()

    last_captured_filename = None       # Track the most recent photo filename
    button_capture_last_state = False   # Previous state of capture button (for edge detection)
    button_filter_last_state = False    # Previous state of filter button (for press duration)
    filter_button_press_time = None     # Timestamp when filter button was pressed

    try:
        while True:
            # Check if exit was requested from background thread
            if exit_flag:
                print("Exiting main loop.")
                break

            # ----- Capture button logic (rising-edge detection) -----
            current_capture_state = GPIO.input(BUTTON_CAPTURE) == GPIO.HIGH
            # Detect transition from not pressed -> pressed
            if current_capture_state and not button_capture_last_state:
                print("Capture button pressed! Capturing...")
                # Ask capture_photos module to take a photo
                success, filename = capture_photos.capture_photo()
                if success:
                    last_captured_filename = filename
                    print(f"Saved {filename}")

                    # Turn on capture LED to give user feedback
                    GPIO.output(LED_CAPTURE, GPIO.HIGH)

                    # Run AI face analysis on the captured photo
                    analyze_photo.analyze_photo(filename)

                    # Keep LED on for 5 seconds, then turn it off
                    time.sleep(5)
                    GPIO.output(LED_CAPTURE, GPIO.LOW)
                else:
                    print("Capture failed!")
            # Update previous state for next loop iteration
            button_capture_last_state = current_capture_state

            # ----- Filter button logic (measure press duration) -----
            current_filter_state = GPIO.input(BUTTON_FILTER) == GPIO.HIGH

            if current_filter_state and not button_filter_last_state:
                # Button has just been pressed: start timing
                filter_button_press_time = time.time()

            if not current_filter_state and button_filter_last_state:
                # Button has just been released: compute how long it was held
                duration = time.time() - filter_button_press_time if filter_button_press_time else 0

                if last_captured_filename is None:
                    # No image to apply filter to
                    print("No photo to apply filter!")
                else:
                    # Short press: apply Black & White filter
                    if 0 < duration <= 5:
                        print(f"Filter button pressed for {duration:.2f}s: Applying Black & White filter")
                        success = bw_filter.apply_bw_filter(os.path.basename(last_captured_filename))
                        if success:
                            # Blink B&W LED for 5 seconds if filter applied
                            GPIO.output(LED_BW, GPIO.HIGH)
                            time.sleep(5)
                            GPIO.output(LED_BW, GPIO.LOW)
                        else:
                            print("Failed to apply B&W filter.")
                    # Longer press: apply Vintage filter
                    elif 5 < duration <= 10:
                        print(f"Filter button pressed for {duration:.2f}s: Applying Vintage filter")
                        success = vintage_filter.apply_vintage_filter(os.path.basename(last_captured_filename))
                        if success:
                            # Blink Vintage LED for 5 seconds if filter applied
                            GPIO.output(LED_VINTAGE, GPIO.HIGH)
                            time.sleep(5)
                            GPIO.output(LED_VINTAGE, GPIO.LOW)
                        else:
                            print("Failed to apply vintage filter.")
                    # Very short tap or very long hold: ignore
                    else:
                        print(f"Filter button pressed
