import os
import zipfile

def zip_directory(folder_path, output_path):
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(folder_path):
            # Exclude __pycache__ directories
            dirs[:] = [d for d in dirs if d != '__pycache__']
            
            for file in files:
                if file.endswith('.pyc'):
                    continue
                    
                file_path = os.path.join(root, file)
                # Calculate relative path
                rel_path = os.path.relpath(file_path, folder_path)
                # FORCE forward slashes for zip compatibility on Linux
                arcname = rel_path.replace(os.path.sep, '/')
                
                print(f"Adding {arcname}")
                zipf.write(file_path, arcname)

if __name__ == "__main__":
    # Get the directory where this script is located
    script_dir = os.path.dirname(os.path.abspath(__file__))
    source_dir = os.path.join(script_dir, "frontend_django")
    output_zip = os.path.join(script_dir, "devopsai-genius-deploy-v11.zip")

    print(f"Zipping {source_dir} to {output_zip}...")
    zip_directory(source_dir, output_zip)
    print("Done!")
