from typing import Annotated

from fastapi import Depends

from app.agents.agent import build_agent
from app.core.config import get_settings


def get_agent(settings=Depends(get_settings, scope="lifespan")):
    return build_agent(settings.upstage_api_key)


AgentDep = Annotated[object, Depends(get_agent, scope="lifespan")]
