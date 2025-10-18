import os
from google.genai import types

def get_files_info(working_directory, directory="."):
  awpath = os.path.abspath(working_directory)
  full_path = os.path.abspath(os.path.join(awpath, directory))

  if (full_path.startswith(awpath) == False):
    return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
  
  if not os.path.isdir(full_path):
    return f'Error: "{full_path}" is not a directory'
  try:
    os.listdir(full_path)
    entries = os.listdir(full_path)
    files_info = []
    for entry in entries:
        entry_path = os.path.join(full_path, entry)
        size = os.path.getsize(entry_path)
        if os.path.isfile(entry_path):
            files_info.append(f'- {entry}: file_size: {size} bytes, is_dir=False')
        elif os.path.isdir(entry_path):
            files_info.append(f'- {entry}: file_size: {size} bytes, is_dir=True')
    return '\n'.join(files_info)
  except Exception as e:
    return f'Error: {str(e)} "{directory}"'

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)


