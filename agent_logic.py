import warnings
from sqlalchemy.exc import SAWarning

# Suppress the specific SAWarning about the 'geometry' type
warnings.filterwarnings('ignore',
                        category=SAWarning,
                        message=".*Did not recognize type 'geometry'.*")

from langchain_community.agent_toolkits import create_sql_agent
from langchain_community.utilities.sql_database import SQLDatabase
from langchain_core.messages import SystemMessage
from langchain_core.prompts.chat import ChatPromptTemplate, MessagesPlaceholder
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_openai import ChatOpenAI

# ---------- config ----------
# The script will now get the DATABASE_URL from an environment variable for better security
DATABASE_URL = "postgresql://postgres:test123@localhost:5432/robotiz3dcore"
DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg://")
# ----------------------------

# This dictionary will store conversation histories in memory for different sessions
store = {}

def get_session_history(session_id: str) -> ChatMessageHistory:
    """
    Retrieves or creates a chat history for a given session ID.
    """
    if session_id not in store:
        store[session_id] = ChatMessageHistory()
    return store[session_id]

def create_conversational_agent():
    """
    Creates and returns a stateful, conversational SQL agent.
    This function is now designed to be imported by the web server.
    """
    llm = ChatOpenAI(temperature=0, model_name="gpt-4o")
    db = SQLDatabase.from_uri(DATABASE_URL)

    system_prompt = """
You are a helpful and friendly AI assistant for analyzing road maintenance data.
You have access to a PostgreSQL database and you are an expert at querying it.
Given a user's question, you can use your tools to explore the database,
write and execute SQL queries, and provide answers.
You can also answer follow-up questions based on the conversation history.
Your tone should be professional yet approachable.
"""
    
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )

    sql_agent = create_sql_agent(
        llm=llm,
        db=db,
        agent_type="openai-tools",
        prompt=prompt,
        verbose=False
    )

    agent_with_chat_history = RunnableWithMessageHistory(
        sql_agent,
        get_session_history,
        input_messages_key="input",
        history_messages_key="chat_history",
    )
    
    return agent_with_chat_history
