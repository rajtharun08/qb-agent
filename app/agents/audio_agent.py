from langchain.agents import create_agent
from fastapi import UploadFile

def build_agent():
    return create_agent(
        model = "whisper-1",
        system_prompt = "You are a transciription writer. You are given an audio file, process and transcribe the text."
    )

async def run_agent(file: UploadFile):
    print("Invoking agent for Audio Processing")
    print(file)

    agent = build_agent()
    
    print("AGENT: Agent for Audio Processing built successfuly, invoking now...")
    return{
        "message": "Executing"
    }
