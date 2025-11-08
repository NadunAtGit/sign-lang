'''Simple test script for Groq'''
import os
from langchain_groq import ChatGroq

# Set your API key
os.environ["GROQ_API_KEY"] = "your_key_here"

# Create LLM
llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

# Test it
response = llm.invoke("Say 'Hello!'")
print(response.content)
