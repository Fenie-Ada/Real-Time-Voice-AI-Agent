import asyncio      #for concurrent operations such as handling realtime audio and video
import logging      # to provide capabilities for the backend and monitoring
import os
from uuid import uuid4

from dotenv import load_dotenv

# add the project imports
from vision_agents.core.edge.types import User
from vision_agents.plugins import getstream, gemini
from vision_agents.core import agents

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables from env.file
load_dotenv()

# Get API keys from environment
STREAM_API_KEY = os.getenv("STREAM_API_KEY")
STREAM_API_SECRET = os.getenv("STREAM_API_SECRET")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


# define the main async function
async def start_agent() -> None:

    llm = gemini.Realtime()

    # create an agent to run with Stream's edge, Gemini llm
    agent = agents.Agent(
        edge=getstream.Edge(),          # low latency edge. clients for React, iOS, Android, RN, Flutter etc
        agent_user=User(name="My happy AI friend", id="agent"),      # the user object for the agent (name, image etc)
        instructions="You're a voice AI assistant. Keep responses short and conversational. Don't use special characters or formatting. Be friendly and helpful.",
        processors=[],       # processors can fetch extra data, check images/audio data or transform data
        # llm with tts & stt. if you use a realtime (sts capable) llm the tts, stt and vad aren't needed
        llm=llm,
    )

    await agent.create_user()           # register the agent as a user in stream's backend

    # Create a call
    call = agent.edge.client.video.call("default", str(uuid4()))

    # Open the demo UI
    await agent.edge.open_demo(call)

    # Have the agent join the call/room
    async with agent.join(call):
        # Example 1: standardized simple response
        await agent.llm.simple_response("chat with the user about worldbuilding.")
        # run till the call ends
        await agent.finish()

if __name__ == "__main__":
    asyncio.run(start_agent())