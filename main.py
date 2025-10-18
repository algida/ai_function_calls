import os
import sys
from google.genai import types
from dotenv import load_dotenv
from google import genai
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.write_file import schema_write_file
from functions.run_python_file import schema_run_python_file

def main():
    arguments = sys.argv[1:]
    if len(arguments)<1:
        print("Please provide only a prompt as a command line argument.")
        exit(1)

    load_dotenv() 

    user_prompt = arguments[0]

    is_verbose = False
    if len(arguments)==2 and arguments[1]=="--verbose":
        is_verbose = True

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]
    
    model_name = "gemini-2.0-flash-001"
    system_prompt = """
    You are a helpful AI coding agent.

    When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

    - List files and directories
    - Read file contents
    - Execute Python files with optional arguments
    - Write or overwrite files

    All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
    """
    # Get your API key from environment variable
    API_KEY = os.getenv("GEMINI_API_KEY")
    client = genai.Client(api_key=API_KEY)
    rspt=""
    for round in range(20):
        try:
            response = client.models.generate_content(model=model_name,
                                        contents=messages,
                                        config=types.GenerateContentConfig(tools=[available_functions],
                                                                        system_instruction=system_prompt),)
            print (f"--- Round {round+1} ---")
            print (response.text)
            
            if response.text is None or len(response.text.strip())==0:
                print("Final response:")
                print(rspt)
                break

            rspt=response.text.strip()

            for c in response.candidates:
                messages.append(c.content)
            if is_verbose:
                print(f"User prompt: {user_prompt}")
            if response.function_calls is not None and len(response.function_calls)>0:
                for f in response.function_calls:
                    fresp = call_function(f, is_verbose)
                    if len(fresp.parts)>0 and fresp.parts[0].function_response != None and fresp.parts[0].function_response.response != None: 
                        if is_verbose:
                            print(f"-> {fresp.parts[0].function_response.response}")
                    else:
                        raise Exception("Function response is empty")
                    messages.append(types.Content(role="user", parts=fresp.parts)) 

            if is_verbose:
                print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        
        except Exception as e:
            print(f"Error during generation or function call: {str(e)}")
            break

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ]
)

def call_function(function_call_part, verbose=False):
    function_name = function_call_part.name
    function_args = function_call_part.args
    if verbose:
        print(f"Calling function: {function_name}({function_args})")
    else:
        print(f" - Calling function: {function_name}")

    wd = "./calculator"
    ret  = ""
    if function_name == "get_files_info":
        from functions.get_files_info import get_files_info
        ret = get_files_info(working_directory=wd, **function_args)
    elif function_name == "get_file_content":
        from functions.get_file_content import get_file_content
        ret =  get_file_content(working_directory=wd,**function_args)
    elif function_name == "write_file":
        from functions.write_file import write_file
        ret = write_file(working_directory=wd,**function_args)
    elif function_name == "run_python_file":
        from functions.run_python_file import run_python_file
        ret = run_python_file(working_directory=wd,**function_args)
    else:
        return types.Content(

            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": ret},
            )
        ],
    )

if __name__ == "__main__":
    main()
