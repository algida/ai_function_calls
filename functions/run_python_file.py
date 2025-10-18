import os
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    awpath = os.path.abspath(working_directory)
    full_path = os.path.abspath(os.path.join(awpath, file_path))

    if (full_path.startswith(awpath) == False):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(full_path):
        return f'Error: File "{file_path}" not found.'
    if not full_path.endswith('.py'):
        return f'Error: "{file_path}" is not a Python file.'
    
    try:
        import subprocess
        result = subprocess.run(
            ['python3', full_path] + args,
            capture_output=True,
            check=True,
            text=True,
            timeout=30)
        
        #if result.stdout is None or len(result.stdout) == 0:
        #    return 'No output produced.'
        
        ret = f"STDOUT: {result.stdout}\nSTDERR: {result.stderr}"
        if result.returncode != 0:
            ret += f'\n Process exited with code {result.returncode}'
        return ret

    except Exception as e:
        return f'Error: {str(e)} "{file_path}"'

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a specified Python file and returns its output, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the Python file to execute, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="A list of command line arguments to pass to the Python file.",
                items=types.Schema(
                    type=types.Type.STRING,
                ),
            ),
        },
    ),
)

