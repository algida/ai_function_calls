import os
import sys
from google.genai import types
from dotenv import load_dotenv
from google import genai
from functions.get_files_info import schema_get_files_info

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

    All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
    """
    # Get your API key from environment variable
    API_KEY = os.getenv("GEMINI_API_KEY")
    client = genai.Client(api_key=API_KEY)
    response = client.models.generate_content(model=model_name,
                                    contents=messages,
                                    config=types.GenerateContentConfig(tools=[available_functions],
                                                                       system_instruction=system_prompt),)
    if is_verbose:
        print(f"User prompt: {user_prompt}")
    if response.text is not None:
        print(response.text)
    for f in response.function_calls:
        print(f"Calling function: {f.name}({f.args})")

    if is_verbose:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
    ]
)

if __name__ == "__main__":
    main()
