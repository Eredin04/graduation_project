import subprocess
from pathlib import Path 


cache_file = Path("Cache.txt")
saved_media = ""

if cache_file.exists():
    with open(cache_file, 'r') as file:
        saved_media = file.read().strip()

if saved_media:
    print(f'Last media saved: {saved_media}')
    user_input = input("Press [Enter] to use same media, or type a new file path: ")

    if user_input == "":
        current_media = Path(saved_media) 
    else:
        current_media = Path(user_input)
else:
    current_media = Path(input("Enter a media file path: "))

with open(cache_file, 'w') as file:
    file.write(str(current_media))

if current_media.is_file():
    IMG_EXTS = ['jpg', 'jpeg', 'png']
    VID_EXTS = ['mp4', 'avi', 'mov']

    print("it's an existing file ")
    
    extension = current_media.suffix.lstrip('.')
    print(f"file extension is '{extension}'")
    
    if extension in IMG_EXTS:
        user_select = input("Type 'm' for mapping, 'e' to run engine: ")
        if user_select == 'm':
            subprocess.run(['python3', 'mapper.py', current_media])
            
            user_select = input("Want to see enging results? type 'y' to continue 'n' to break: ")
            if user_select == 'y':
                subprocess.run(['python3', 'engine.py', current_media])
                subprocess.run(['open', 'parking_spots.png'])
            else:
                print('process done')

        elif user_select == 'e':
            subprocess.run(['python3', 'engine.py', current_media])
            subprocess.run(['open', 'parking_spots.png'])
        else:
            print('unvalid process')

    elif extension in VID_EXTS:
        user_select = input("Type 'm' for mapping, 'e' to run engine: ")
        if user_select == 'm':
            subprocess.run(['python3', 'video_mapper.py', current_media])

            user_select = input("Want to see enging results? type 'y' to continue 'n' to break: ")
            if user_select == 'y':
                subprocess.run(['python3', 'video_engin.py', current_media])
            else:
                print('process done')

        elif user_select == 'e':
            subprocess.run(['python3', 'video_engin.py', current_media])
        else:
            print('unvalid process')
    
    else:
        print('Not matching ext')

else:
    print('Error file not found')


print('Procces done')
