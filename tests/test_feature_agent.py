
import unittest
import json
import logging
from typing import Any, Dict, List, Optional, Tuple

# Assuming the Agent class and MockWebServer are in core/agent.py
# For the purpose of this test file, we will redefine them here as mocks
# to make the test self-contained and runnable without relying on the full project structure.

# --- Mock Classes (as provided in the original code for self-containment) ---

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
        self.openai_api_key = "" # Mock key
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

class MockWebServer:
    def __init__(self):
        self.routes = {}
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.INFO)
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.propagate = False
        # Mock attributes for WSGI compatibility
        self.status = None
        self.headers = None

    def route(self, path, methods=["GET"]):
        def decorator(func):
            self.routes[path] = {"methods": methods, "handler": func}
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
            # Simulate WSGI environment and start_response
            environ = {"REQUEST_METHOD": method, **kwargs}
            response_parts = []

            def mock_start_response(status, headers):
                self.status = status
                self.headers = headers
                # In a real WSGI app, this returns a callable to write body parts.
                # For simplicity, we'll just capture it here if needed.
                return response_parts.append

            try:
                result = handler(environ, mock_start_response)
                response_body = b''.join(result)
                return {
                    "status_code": int(self.status.split()[0]),
                    "headers": dict(self.headers),
                    "body": response_body.decode('utf-8', errors='ignore')
                }
            except Exception as e:
                self.logger.error(f"Error handling request for {path}: {e}", exc_info=True)
                return {"status_code": 500, "body": {"error": str(e)}}
        else:
            return {"status_code": 404, "body": {"error": "Not Found"}}

class Agent:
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
        self.logger.propagate = False

        self.command_registry = {}
        self.commands = {}
        self.workspace = None
        self.debug = config.debug

        self.web_server = MockWebServer()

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
        This is a simplified representation.
        """
        self.logger.info("Starting Agent...")
        self.setup_routes()
        # In a real application, you would start the web server here.
        # For this mock, we'll just log that it's running.
        self.web_server.run(port=8000) # Assuming default port
        self.logger.info("Agent is running.")

    def register_command(self, command_name: str, command_handler):
        """Register a command with the agent."""
        self.command_registry[command_name] = command_handler

    def add_command(self, command: BaseModel):
        """Add a command to the agent's known commands."""
        self.commands[command.name] = command

    def run_command(self, command_name: str, args: Dict[str, Any]) -> Any:
        """Run a registered command."""
        if command_name in self.command_registry:
            handler = self.command_registry[command_name]
            return handler(**args)
        else:
            raise ValueError(f"Command '{command_name}' not found.")

# --- Unit Test Class ---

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
        # Explicitly call setup_routes to ensure routes are registered for the mock server
        self.agent.setup_routes()

    def test_health_check_endpoint_registration(self):
        """Verify that the /health endpoint is registered with the correct method."""
        self.assertIn("/health", self.agent.web_server.routes, "The /health route should be registered.")
        route_info = self.agent.web_server.routes["/health"]
        self.assertEqual(route_info["methods"], ["GET"], "The /health route should only accept GET requests.")
        self.assertIsInstance(route_info["handler"], object, "The handler for /health should be a callable function.")

    def test_health_check_endpoint_response(self):
        """Test the response from the /health endpoint for a GET request."""
        # Simulate a GET request to the /health endpoint
        response = self.agent.web_server.handle_request("/health", "GET")

        # Assertions for the response
        self.assertEqual(response["status_code"], 200, "HTTP status code should be 200 OK.")
        self.assertEqual(response["headers"].get("Content-type"), "application/json", "Content-Type header should be application/json.")

        # Assertions for the response body
        try:
            response_body = json.loads(response["body"])
            self.assertIn("ok", response_body, "Response body should contain an 'ok' key.")
            self.assertTrue(response_body["ok"], "The 'ok' value should be true.")
        except json.JSONDecodeError:
            self.fail("Response body is not valid JSON.")

    def test_unregistered_endpoint_returns_404(self):
        """Test that accessing an unregistered endpoint returns a 404 Not Found."""
        response = self.agent.web_server.handle_request("/some/other/path", "GET")
        self.assertEqual(response["status_code"], 404, "Accessing an unregistered endpoint should return 404.")

    def test_health_check_endpoint_rejects_other_methods(self):
        """Test that the /health endpoint rejects methods other than GET."""
        # Test with POST
        response_post = self.agent.web_server.handle_request("/health", "POST")
        self.assertEqual(response_post["status_code"], 405, "POST request to /health should return 405 Method Not Allowed.")

        # Test with PUT
        response_put = self.agent.web_server.handle_request("/health", "PUT")
        self.assertEqual(response_put["status_code"], 405, "PUT request to /health should return 405 Method Not Allowed.")

        # Test with DELETE
        response_delete = self.agent.web_server.handle_request("/health", "DELETE")
        self.assertEqual(response_delete["status_code"], 405, "DELETE request to /health should return 405 Method Not Allowed.")

    def test_health_check_logs_info_on_setup(self):
        """Test that setup_routes logs when the route is registered."""
        # Mock the logger to check if info is called
        mock_logger = logging.getLogger(__name__)
        mock_logger.setLevel(logging.INFO)
        mock_logger.handlers = [] # Clear existing handlers
        mock_handler = logging.StreamHandler()
        mock_handler.setFormatter(logging.Formatter('%(levelname)s - %(message)s'))
        mock_logger.addHandler(mock_handler)
        
        # Temporarily replace agent's logger with our mock logger
        original_logger = self.agent.logger
        self.agent.logger = mock_logger

        # Spy on the mock_logger to check if it's called
        with unittest.mock.patch.object(mock_logger, 'info') as mock_info:
            self.agent.setup_routes()
            mock_info.assert_called_with("'/health' route registered.")
        
        # Restore the original logger
        self.agent.logger = original_logger


if __name__ == '__main__':
    unittest.main()
