import keyboard
import time
import tkinter.messagebox as messagebox

running = False

print("F8 = Toggle")
print("ESC = Quit")

try:
    while True:
        if keyboard.is_pressed("f8"):
            running = not running
            print("Running:", running)
            time.sleep(0.3)

        if keyboard.is_pressed("esc"):
            break

        if running:
            keyboard.press_and_release("space")
            time.sleep(0.10)
finally:
    messagebox.showinfo("Finished", "I have finished")