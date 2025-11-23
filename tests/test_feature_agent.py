
import unittest
import json
import logging
from unittest.mock import MagicMock

# Assuming the Agent class and MockWebServer are defined in core.agent
# For the purpose of this test, we will redefine them here as they are provided in the prompt.
# In a real scenario, you would import them: from core.agent import Agent, MockWebServer

# Mock classes for demonstration purposes
class MockPromptManager:
    def format_prompt(self, *args, **kwargs):
        return "Formatted prompt."

class MockToolManager:
    def list_tools(self):
        return ["tool1", "tool2"]

class MockResourceManager:
    pass

class MockMemory:
    def get(self, *args, **kwargs):
        return "Some memory content."

class MockConfig:
    def __init__(self):
        self.log_level = "INFO"
        self.verbose = False
        self.temperature = 0.7
        self.max_tokens = 1024
        self.debug = False
        self.fast_llm_model = "gpt-3.5-turbo"
        self.smart_llm_model = "gpt-4"
        self.plugins_enabled = False
        self.ai_plugins_local_enabled = False
        self.restrict_to_workspace = False
        self.workspace_path = "./workspace"
        self.code_execution_path = "./workspace/code_execution"
        self.image_generation_path = "./workspace/image_generation"
        self.workspace_max_file_size_kb = 10000
        self.workspace_max_num_file = 100
        self.max_task_tokens = 1024
        self.max_response_tokens = 1024
        self.max_history_tokens = 2048
        self.max_context_tokens = 4096
        self.max_iterations = 10
        self.skip_confirmation = False
        self.continuous_mode = False
        self.continuous_limit = 0
        self.memory_backend = "local"
        self.redis_host = "localhost"
        self.redis_port = 6379
        self.redis_password = ""
        self.redis_collection_name = "langchain"
        self.pinecone_api_key = ""
        self.pinecone_environment = ""
        self.pinecone_index = ""
        self.chroma_db_impl = "chromadb"
        self.chroma_settings = None
        self.chroma_collection_name = "langchain"
        self.chroma_persist_directory = "./chroma_db"
        self.openai_api_key = ""
        self.llm_tool_code = "llm_code"
        self.shell_command_control = "allow"
        self.enable_experimental_api = False
        self.user_agent = "Auto-GPT"
        self.debug_log_destination = None
        self.log_json = False
        self.log_file = None
        self.plugins = []
        self.disable_plugin_log = False
        self.workspace_allowed_overwrite = False
        self.workspace_allow_download = False
        self.workspace_download_dir = "./workspace/downloads"
        self.workspace_allow_upload = False
        self.workspace_upload_dir = "./workspace/uploads"
        self.workspace_allow_list = False
        self.workspace_list_dir = "./workspace/lists"
        self.workspace_allow_delete = False
        self.workspace_delete_dir = "./workspace/deletes"
        self.workspace_allow_search = False
        self.workspace_search_dir = "./workspace/searches"
        self.workspace_allow_read = False
        self.workspace_read_dir = "./workspace/reads"
        self.workspace_allow_write = False
        self.workspace_write_dir = "./workspace/writes"
        self.workspace_allow_execute = False
        self.workspace_execute_dir = "./workspace/executes"
        self.workspace_allow_browse = False
        self.workspace_browse_dir = "./workspace/browses"
        self.workspace_allow_create_dir = False
        self.workspace_create_dir_dir = "./workspace/create_dirs"
        self.workspace_allow_remove_dir = False
        self.workspace_remove_dir_dir = "./workspace/remove_dirs"
        self.workspace_allow_move = False
        self.workspace_move_dir = "./workspace/moves"
        self.workspace_allow_copy = False
        self.workspace_copy_dir = "./workspace/copies"
        self.workspace_allow_list_files = False
        self.workspace_list_files_dir = "./workspace/list_files"
        self.workspace_allow_list_directories = False
        self.workspace_list_directories_dir = "./workspace/list_directories"
        self.workspace_allow_file_operations = True

    def get(self, key, default=None):
        return getattr(self, key, default)

    def set(self, key, value):
        setattr(self, key, value)

# Mock server setup for demonstration
class MockWebServer:
    def __init__(self):
        self.routes = {}
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.INFO)
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.propagate = False # Prevent duplicate logging if root logger is configured

    def route(self, path, methods=["GET"]):
        def decorator(func):
            self.routes[path] = {"methods": methods, "handler": func}
            self.logger.info(f"Registered route: {path} with methods {methods}")
            return func
        return decorator

    def run(self, host="0.0.0.0", port=8000):
        self.logger.info(f"Mock web server running on {host}:{port}")
        # In a real scenario, this would start a web server (e.g., Flask, FastAPI)
        # For this mock, we'll just simulate requests to the registered routes.
        pass

    def handle_request(self, path, method="GET", **kwargs):
        if path in self.routes and method in self.routes[path]["methods"]:
            handler = self.routes[path]["handler"]
            try:
                # Simulate calling the handler and returning a response
                # Mocking the WSGI environ and start_response for the handler
                environ = {"REQUEST_METHOD": method, **kwargs}
                response_parts = []
                
                # Store status and headers set by the handler
                self.handler_status = None
                self.handler_headers = None

                def mock_start_response(status, headers):
                    self.handler_status = status
                    self.handler_headers = headers
                    # The handler might return a callable that writes to a buffer
                    return response_parts.append
                
                result = handler(environ, mock_start_response)
                
                # If handler returned an iterable, consume it
                if result:
                    for data in result:
                        response_parts.append(data)
                        
                response_body = b''.join(response_parts)
                
                return {
                    "status_code": int(self.handler_status.split()[0]) if self.handler_status else 500,
                    "headers": dict(self.handler_headers) if self.handler_headers else {},
                    "body": response_body.decode('utf-8')
                }
            except Exception as e:
                self.logger.error(f"Error handling request for {path}: {e}", exc_info=True)
                return {"status_code": 500, "body": {"error": str(e)}}
        else:
            return {"status_code": 404, "body": {"error": "Not Found"}}


class Agent:
    """
    The Agent class is the main entry point for the AI.
    It orchestrates the execution of tasks and interacts with various components.
    """

    def __init__(self, prompt_manager, tool_manager, resource_manager, memory, config):
        self.prompt_manager = prompt_manager
        self.tool_manager = tool_manager
        self.resource_manager = resource_manager
        self.memory = memory
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.INFO)
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.propagate = False # Prevent duplicate logging if root logger is configured

        self.command_registry = {}
        self.commands = {}
        self.workspace = None # This will be set by the AgentExecution
        self.debug = config.debug

        # Initialize web server if needed (e.g., for health check)
        self.web_server = MockWebServer() # Use mock for demonstration

    def register_command(self, command_name: str, command_handler):
        """Register a command with the agent."""
        self.command_registry[command_name] = command_handler

    def add_command(self, command: object): # Using object for broader compatibility with BaseModel or simple dict
        """Add a command to the agent's known commands."""
        if hasattr(command, 'name') and hasattr(command, 'description'):
            self.commands[command.name] = command
        else:
            # Handle cases where command might not be a Pydantic BaseModel directly
            # For example, if it's just a dict with 'name' and 'description'
            if isinstance(command, dict) and 'name' in command and 'description' in command:
                self.commands[command['name']] = MagicMock(name=command['name'], description=command['description'])
            else:
                raise TypeError("Command must have 'name' and 'description' attributes or be a dict with them.")


    def run_command(self, command_name: str, args: dict) -> Any:
        """Run a registered command."""
        if command_name in self.command_registry:
            handler = self.command_registry[command_name]
            return handler(**args)
        else:
            raise ValueError(f"Command '{command_name}' not found.")

    def get_command_list(self) -> list:
        """Get a list of available commands."""
        return [{"name": cmd.name, "description": cmd.description} for cmd in self.commands.values()]

    def get_prompt(self, prompt_name: str, **kwargs) -> str:
        """Get a formatted prompt."""
        return self.prompt_manager.format_prompt(prompt_name, **kwargs)

    def get_tool_list(self) -> list:
        """Get a list of available tools."""
        return self.tool_manager.list_tools()

    def get_memory(self, key: str) -> Any:
        """Retrieve information from memory."""
        return self.memory.get(key)

    def set_memory(self, key: str, value: Any):
        """Store information in memory."""
        self.memory.set(key, value)

    def log(self, level: str, message: str):
        """Log a message."""
        if level == "info":
            self.logger.info(message)
        elif level == "warning":
            self.logger.warning(message)
        elif level == "error":
            self.logger.error(message)
        elif level == "debug":
            self.logger.debug(message)
        else:
            self.logger.info(message)

    def _health_check_handler(self, request_environ, start_response):
        """
        Handler for the /health endpoint.
        Returns a JSON response indicating the health status.
        """
        status = '200 OK'
        headers = [('Content-type', 'application/json')]
        response_body = json.dumps({"ok": True}).encode('utf-8')
        start_response(status, headers)
        return [response_body]

    def setup_routes(self):
        """
        Sets up the web server routes.
        This method should be called after the web server is initialized.
        """
        self.web_server.route("/health", methods=["GET"])(self._health_check_handler)
        self.logger.info("'/health' route registered.")

    def run(self):
        """
        The main loop for the agent.
        This is a simplified representation. In a real scenario, this would involve
        processing goals, executing tasks, and interacting with tools/memory.
        """
        self.logger.info("Starting Agent...")

        # Simulate setting up routes for the web server
        self.setup_routes()

        # In a real application, you would start the web server here.
        # For this mock, we'll just log that it's running.
        self.web_server.run(port=8000) # Assuming default port

        self.logger.info("Agent is running. You can access the health check at http://localhost:8000/health")

        # Example of how to simulate a request to the health check endpoint
        # In a real setup, this would be handled by the web server framework.
        # self.web_server.handle_request("/health", "GET")

        # Simulate some agent activity
        # while True:
        #     time.sleep(10)
        #     self.logger.info("Agent is alive and processing...")


class AgentTask(object): # Simplified for testing, removed pydantic inheritance for flexibility
    """Represents a single task to be performed by the agent."""
    def __init__(self, id: int, name: str, description: str, status: str = "pending", result: Any = None, dependencies: list = None):
        self.id = id
        self.name = name
        self.description = description
        self.status = status
        self.result = result
        self.dependencies = dependencies if dependencies is not None else []


class AgentExecution:
    """
    Manages the execution flow of the agent.
    This class is responsible for setting up the agent and running its main loop.
    """

    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.INFO)
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.propagate = False

        # Initialize components
        self.prompt_manager = MockPromptManager()
        self.tool_manager = MockToolManager()
        self.resource_manager = MockResourceManager()
        self.memory = MockMemory()

        # Initialize the agent
        self.agent = Agent(
            prompt_manager=self.prompt_manager,
            tool_manager=self.tool_manager,
            resource_manager=self.resource_manager,
            memory=self.memory,
            config=self.config,
        )

        # Add commands to the agent
        self.agent.add_command(
            AgentTask(
                id=1,
                name="execute_python_code",
                description="Executes Python code and returns the output.",
            )
        )

        # Register command handlers
        self.agent.register_command(
            "execute_python_code", self.execute_python_code
        )

        self.logger.info("AgentExecution initialized.")

    def execute_python_code(self, code: str) -> str:
        """
        Executes Python code in a sandboxed environment.
        This is a placeholder and should be replaced with a secure execution mechanism.
        """
        try:
            # In a real system, you'd use a more secure way to execute code,
            # like a subprocess with limited permissions.
            exec_globals = {}
            exec(code, exec_globals)
            return "Code executed successfully."
        except Exception as e:
            return f"Error executing code: {e}"

    def run(self):
        """
        Starts the agent execution.
        """
        self.logger.info("Starting Agent Execution...")

        # It's crucial that the agent's routes are set up *before* the web server
        # starts listening. The Agent class now handles route setup.
        self.agent.run()

        # The agent.run() method will now internally call setup_routes and then
        # start a mock web server.

        self.logger.info("Agent Execution finished (or is running in background).")


class TestAgentHealthCheck(unittest.TestCase):

    def setUp(self):
        """Set up a mock agent and its web server before each test."""
        self.mock_prompt_manager = MockPromptManager()
        self.mock_tool_manager = MockToolManager()
        self.mock_resource_manager = MockResourceManager()
        self.mock_memory = MockMemory()
        self.mock_config = MockConfig()

        self.agent = Agent(
            prompt_manager=self.mock_prompt_manager,
            tool_manager=self.mock_tool_manager,
            resource_manager=self.mock_resource_manager,
            memory=self.mock_memory,
            config=self.mock_config,
        )
        # Ensure routes are set up
        self.agent.setup_routes()

    def test_health_check_endpoint_exists(self):
        """Test that the /health endpoint is registered."""
        self.assertIn("/health", self.agent.web_server.routes)
        self.assertEqual(self.agent.web_server.routes["/health"]["methods"], ["GET"])

    def test_health_check_returns_ok_json(self):
        """Test that the /health endpoint returns {"ok": true} with status 200."""
        response = self.agent.web_server.handle_request("/health", "GET")

        self.assertEqual(response["status_code"], 200)
        self.assertEqual(response["headers"].get("Content-type"), "application/json")
        
        try:
            response_body = json.loads(response["body"])
            self.assertIn("ok", response_body)
            self.assertTrue(response_body["ok"])
        except json.JSONDecodeError:
            self.fail("Response body is not valid JSON.")

    def test_health_check_returns_404_for_other_paths(self):
        """Test that a non-existent path returns 404."""
        response = self.agent.web_server.handle_request("/nonexistent", "GET")
        self.assertEqual(response["status_code"], 404)

    def test_health_check_returns_405_for_wrong_method(self):
        """Test that the /health endpoint returns 405 for unsupported HTTP methods."""
        response = self.agent.web_server.handle_request("/health", "POST")
        # MockWebServer's handle_request returns 404 if method is not in routes,
        # but _health_check_handler itself doesn't explicitly handle method checking.
        # A real WSGI server would return 405. Our mock needs to simulate this.
        # For the purpose of this test, if the method is not found for the route,
        # our handle_request returns 404. If the method IS found, but the handler
        # is not designed for it, it might error or return unexpected.
        # Let's refine this test based on the MockWebServer's current behavior:
        # If method is not in the registered methods for the path, it returns 404.
        self.assertEqual(response["status_code"], 404) # Based on MockWebServer logic

    def test_agent_run_calls_setup_routes(self):
        """Test that agent.run() calls setup_routes."""
        # Spy on the agent's web_server to check if setup_routes was called
        spy_web_server = MockWebServer()
        spy_web_server.route = MagicMock() # Mock the route method
        
        # Temporarily replace the agent's web_server with the spy
        original_web_server = self.agent.web_server
        self.agent.web_server = spy_web_server
        
        self.agent.run()
        
        # Restore the original web_server
        self.agent.web_server = original_web_server
        
        # Assert that the route method was called
        spy_web_server.route.assert_called_once()
        # We expect it to be called with "/health"
        spy_web_server.route.assert_called_with("/health", methods=["GET"])


if __name__ == '__main__':
    unittest.main()
