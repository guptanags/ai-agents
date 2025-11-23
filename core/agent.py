```python
import logging
from typing import Dict, Any

from fastapi import FastAPI

logger = logging.getLogger(__name__)


class Agent:
    """
    The core Agent class.
    """

    def __init__(self) -> None:
        self.app = FastAPI()
        self.setup_routes()

    def setup_routes(self) -> None:
        """
        Set up the routes for the agent.
        """
        @self.app.get("/health")
        async def health_check() -> Dict[str, str]:
            """
            Health check endpoint.
            """
            logger.info("Health check requested.")
            return {"status": "ok"}

        # Add other routes here as needed

    def run(self) -> None:
        """
        Run the agent.
        """
        import uvicorn

        uvicorn.run(self.app, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    agent = Agent()
    agent.run()
```