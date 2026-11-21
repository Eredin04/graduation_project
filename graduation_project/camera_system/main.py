import os
import subprocess
from pathlib import Path
from tkinter import filedialog
import tkinter
import sys
import platform

root = tkinter.Tk()
root.withdraw()

cache_file = Path("Cache.txt")
saved_media = ""

if cache_file.exists():
    with open(cache_file, "r") as file:
        saved_media = file.read().strip()

if saved_media:
    print(f"Last media saved: {saved_media}")
    # change dialog to 'type n to select a file'
    user_input = input("Press [Enter] to use same media, or type 'n' to select media: ")

    if user_input == "":
        current_media = Path(saved_media)
    elif user_input == "n":
        # add tkinter pop-up window here and change media variable
        selected_media = filedialog.askopenfilename()
        current_media = Path(selected_media)

        if not selected_media:
            print("You didn't selected a media")
            sys.exit()
    else:
        print("Invalid option")
        sys.exit
else:
    selected_media = filedialog.askopenfilename()
    current_media = Path(selected_media)

with open(cache_file, "w") as file:
    file.write(str(current_media))


if platform.system() == "Darwin":
    opener = "open"
elif platform.system() == "Linux":
    opener = "xdg-open"
else:
    opener = None


def open_results_image():
    image_path = Path("./results/parking_spots.png")
    if opener is None:
        os.startfile(str(image_path))
    else:
        subprocess.run([opener, str(image_path)])

if current_media.is_file():
    IMG_EXTS = ["jpg", "jpeg", "png"]
    VID_EXTS = ["mp4", "avi", "mov"]

    print("it's an existing file ")

    extension = current_media.suffix.lstrip(".")
    print(f"file extension is '{extension}'")

    if extension in IMG_EXTS:
        user_select = input("Type 'm' for mapping, 'e' to run engine: ")
        if user_select == "m":
            subprocess.run(["python3", "mapper.py", current_media])

            user_select = input(
                "Want to see enging results? type 'y' to continue 'n' to break: "
            )
            if user_select == "y":
                subprocess.run(["python3", "engine.py", current_media])
                open_results_image()
            else:
                print("process done")

        elif user_select == "e":
            subprocess.run(["python3", "engine.py", current_media])
            open_results_image()
        else:
            print("unvalid process")

    elif extension in VID_EXTS:
        user_select = input("Type 'm' for mapping, 'e' to run engine: ")
        if user_select == "m":
            subprocess.run(["python3", "video_mapper.py", current_media])

            user_select = input(
                "Want to see enging results? type 'y' to continue 'n' to break: "
            )
            if user_select == "y":
                subprocess.run(["python3", "video_engin.py", current_media])
            else:
                print("process done")

        elif user_select == "e":
            subprocess.run(["python3", "video_engin.py", current_media])
        else:
            print("unvalid process")

    else:
        print("Not matching ext")

else:
    print("Error file not found")


print("Procces done")
