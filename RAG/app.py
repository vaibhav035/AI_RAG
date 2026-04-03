import os
import glob
from dotenv import load_dotenv
from pathlib import Path
import gradio as gr
from openai import OpenAI

knowledge ={}

#get relevant mesasage

def get_relevant_context(message):
    text= ''.join(ch for ch in message if ch.isalpha() or ch.isspace())
    words= text.lower().split()
    relevant_context = []
    return [knowledge[word] for word in words if word in knowledge]

def additional_context(message):
    relevant_context = get_relevant_context(message)
    if not relevant_context:
        result = f"No relevant context found for {message}"
    else:
        result = "The following additional context might be relevant in answering the user's question:\n\n"
        result += "\n\n".join(relevant_context)
    return result

def configuration():
     load_dotenv(override=True)
     deepseek_api_key = os.getenv('DEEPSEEK_API_KEY')

     if deepseek_api_key :
        print(f"DeepSeek API key found and begins with {deepseek_api_key[:5]}...")
     else:
        print("DeepSeek API key not found. Please set the deepseek_api_key environment variable.")
        return
     Model = "deepseek-chat"
     deepseek_client = OpenAI(api_key=deepseek_api_key, base_url="https://api.deepseek.com/v1")

     return deepseek_client, Model
    
def get_system_prefix():
      return  """
                You represent Insurellm, the Insurance Tech company.
                You are an expert in answering questions about Insurellm; its employees and its products.
                You are provided with additional context that might be relevant to the user's question.
                Give brief, accurate answers. If you don't know the answer, say so.

                Relevant context:
                """
            

# to be refactored later
def  load_knowledge():
    filenames_employees = glob.glob("knowledge-base/employees/*", recursive=True)
    for filename in filenames_employees:
        name = Path(filename).stem.split(' ')[-1]
        with open(filename,"r",encoding="utf-8") as f:
            knowledge[name.lower()] = f.read()

    filenames_products = glob.glob("knowledge-base/products/*", recursive=True)
    for filename in filenames_products:
        name = Path(filename).stem
        with open(filename,"r",encoding="utf-8") as f:
            knowledge[name.lower()] = f.read()


    

    

def chat(message, history):

    system_message = system_prefix + additional_context(message)
    messages= [{"role": "system", "content": system_message}]  + history +[{"role": "user", "content": message}]
    response = deepseek_client.chat.completions.create(model=Model, messages=messages)
    return response.choices[0].message.content



    # 

if __name__ == "__main__":
        # Initialize everything once
    deepseek_client, Model = configuration()
    system_prefix = get_system_prefix()
    load_knowledge()
    #gr.ChatInterface(chat, type="messages").launch(inbrowser=True)
    gr.ChatInterface(chat).launch()


