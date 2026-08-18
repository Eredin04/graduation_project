import subprocess
from pathlib import Path 


user_input = Path(input('Enter a media file path: '))

print('searching the media')

if user_input.is_file():
    IMG_EXTS = ['jpg', 'jpeg', 'png']
    VID_EXTS = ['mp4', 'avi', 'mov']

    print("it's an existing file ")
    
    extension = user_input.suffix.lstrip('.')
    print(f"file extension is '{extension}'")
    
    if extension in IMG_EXTS:
        user_select = input("Type 'm' for mapping, 'e' to run engine: ")
        if user_select == 'm':
            subprocess.run(['python3', 'mapper.py', user_input])
            
            user_select = input("Want to see enging results? type 'y' to continue 'n' to break: ")
            if user_select == 'y':
                subprocess.run(['python3', 'engine.py', user_input])
                subprocess.run(['open', 'parking_spots.png'])
            else:
                print('process done')

        elif user_select == 'e':
            subprocess.run(['python3', 'engine.py', user_input])
            subprocess.run(['open', 'parking_spots.png'])
        else:
            print('unvalid process')

    elif extension in VID_EXTS:
        user_select = input("Type 'm' for mapping, 'e' to run engine: ")
        if user_select == 'm':
            subprocess.run(['python3', 'video_mapper.py', user_input])

            user_select = input("Want to see enging results? type 'y' to continue 'n' to break: ")
            if user_select == 'y':
                subprocess.run(['python3', 'video_engin.py', user_input])
            else:
                print('process done')

        elif user_select == 'e':
            subprocess.run(['python3', 'video_engin.py', user_input])
        else:
            print('unvalid process')
    
    else:
        print('Not matching ext')

else:
    print('Error file not found')


print('Procces done')
