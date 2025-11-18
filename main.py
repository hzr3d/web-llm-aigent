from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import uvicorn
import os
from dotenv import load_dotenv

# Import the agent creation logic from our other file
from agent_logic import create_conversational_agent

# Load environment variables (especially OPENAI_API_KEY)
load_dotenv()

# Define the data model for the incoming chat request
class ChatRequest(BaseModel):
    question: str
    session_id: str

# --- App Initialization ---
app = FastAPI()

# Mount a directory to serve static files (HTML, CSS, JS)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="static")

# Create the conversational agent once when the app starts
agent = create_conversational_agent()
# --------------------------

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """
    Serve the main HTML page.
    """
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/chat")
async def handle_chat(chat_request: ChatRequest):
    """
    Handle a chat request from the user.
    """
    try:
        # Invoke the agent with the user's question and the session ID
        response = agent.invoke(
            {"input": chat_request.question},
            config={"configurable": {"session_id": chat_request.session_id}},
        )
        
        # Return the agent's output
        return {"answer": response.get("output", "Sorry, I encountered an issue.")}
        
    except Exception as e:
        # Return an error message if something goes wrong
        return {"answer": f"An error occurred: {str(e)}"}

if __name__ == "__main__":
    # This allows you to run the app directly for debugging
    # For production, it's better to use: uvicorn main:app --host 0.0.0.0 --port 8000
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
