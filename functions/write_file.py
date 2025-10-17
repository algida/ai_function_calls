import os


def write_file(working_directory, file_path, content):
    awpath = os.path.abspath(working_directory)
    full_path = os.path.abspath(os.path.join(awpath, file_path))

    if (full_path.startswith(awpath) == False):
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

    try:
        dir_name = os.path.dirname(full_path)
        if dir_name and not os.path.exists(dir_name):
            os.makedirs(dir_name)

        with open(full_path, 'w') as f:
            f.write(content)
            return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as e:
        return f'Error: {str(e)} "{file_path}"'

