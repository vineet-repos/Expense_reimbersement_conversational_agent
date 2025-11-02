# agent/expense_agent.py
import langchain
from langchain.agents import create_agent

# from langchain_core.memory import ConversationBufferMemory
#from langchain.tools import Tool
from langchain_community.tools import Tool
#from langchain import hub 
from langchain_google_genai import ChatGoogleGenerativeAI
from agent.tools.ocr_tool import extract_text as ocr_extract_text
from agent.tools.classify_tool import classify_receipt
from agent.tools.policy_tool import policy_validate
from agent.tools.approval_tool import approval_decision
from agent.tools.hitl_tool import hitl_prompt
import json

# Wrap low-level functions into Tool objects expected by langchain initialize_agent
tools = [
    Tool(name="ReceiptOCR", func=lambda x: ocr_extract_text(x), description="Extract raw text from receipt image path."),
    Tool(name="ClassifyReceipt", func=lambda x: classify_receipt(x), description="Classify receipt text and return structured JSON string."),
    Tool(name="PolicyValidate", func=lambda x: policy_validate(x), description="Validate extracted expense JSON string against policies and return JSON."),
    Tool(name="ApprovalDecision", func=lambda args: approval_decision(args.split("|||")[0], args.split("|||")[1]), description="Decide approval based on validation and classification; input format: 'validation_json|||classification_json'"),
    Tool(name="HITL", func=lambda q: hitl_prompt(q), description="Request human clarification"),
]

# create memory
#memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
# prompt = hub.pull("hwchase17/react")

def get_agent(llm):
    
    agent = create_agent(model=llm, tools=tools)
    
   
    #agent = initialize_agent(
     #   tools=tools,
      #  llm=llm,
       # agent_type=AgentType.CONVERSATIONAL_REACT_DESCRIPTION,
        #memory=memory,
        #verbose=True
    #)
    return agent
