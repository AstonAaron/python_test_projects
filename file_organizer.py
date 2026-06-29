import os
import shutil

# CHANGE THIS TO YOUR FOLDER PATH
folder_path = r"C:\Users\YourName\Downloads"

log_file = os.path.join(folder_path, "organization_log.txt")

file_types = {
    "Images": [".jpg", ".jpeg", ".png", ".gif"],
    "Documents": [".pdf", ".docx", ".txt", ".xlsx"],
    "Videos": [".mp4", ".mov", ".avi"],
    "Music": [".mp3", ".wav"],
}

for filename in os.listdir(folder_path):
    file_path = os.path.join(folder_path, filename)

    if os.path.isdir(file_path):
        continue

    moved = False

    for folder_name, extensions in file_types.items():
        if filename.lower().endswith(tuple(extensions)):

            destination_folder = os.path.join(
                folder_path,
                folder_name
            )

            os.makedirs(destination_folder, exist_ok=True)

            shutil.move(
                file_path,
                os.path.join(destination_folder, filename)
            )

            print(f"Moved {filename} → {folder_name}")
            moved = True
            break

    if not moved:
        other_folder = os.path.join(folder_path, "Other")
        os.makedirs(other_folder, exist_ok=True)

        shutil.move(
            file_path,
            os.path.join(other_folder, filename)
        )

        print(f"Moved {filename} → Other")

print("\nOrganization Complete!")


from datetime import datetime

timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

message = f"[{timestamp}] Moved {filename} -> {folder_name}"

print(message)

with open(log_file, "a") as log:
    log.write("\n----- Organization Complete -----\n")
    