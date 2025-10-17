import os
#from constants import MAX_CHARS
MAX_CHARS = 10000

def get_file_content(working_directory, file_path):
    awpath = os.path.abspath(working_directory)
    full_path = os.path.abspath(os.path.join(awpath, file_path))

    if (full_path.startswith(awpath) == False):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(full_path):
        return f'Error: File not found or is not a regular file: "{file_path}"'

    try:
        with open(full_path, 'r') as f:
            content =  f.read(MAX_CHARS)
            if len(content) == MAX_CHARS:
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
            return content                  

    except Exception as e:
        return f'Error: {str(e)} "{file_path}"'

