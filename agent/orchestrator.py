from typing import Dict, List, Optional, Any
from config import LLM_MODEL, LLM_PROVIDER, LLAMA_MODEL_PATH, OPENAI_API_KEY
from agent.router import RequestRouter

from tools.task_tools import (
    create_task,
    update_task_status,
    get_tasks_by_priority,
    calculate_productivity_metrics,
    get_all_tasks,
    delete_task,
)

from tools.query_tools import (
    query_tasks_with_code,
)

from tools.email_tools import (
    send_task_reminder,
    send_productivity_summary,
    send_task_completion_notification,
    send_custom_email,
    get_upcoming_tasks_for_reminder,
)

from tools.visualization_tools import (
    create_productivity_chart,
    create_task_completion_chart,
    create_priority_distribution_chart,
)

class TaskManagementAgent:
    """
    Main orchestrator for the Task Management & Productivity Agent.
    Coordinates all tools and provides a unified interface.
    """
    
    def __init__(self, model: str = LLM_MODEL):
        self.model = model
        self.router = RequestRouter()
        self.tools = self._register_all_tools()
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize LLM client - Default to Llama, fallback to OpenAI if requested"""
        if LLM_PROVIDER == "llama":
            # Default: Use Llama (no API key needed)
            try:
                from utils.llama_adapter import LlamaClient
                self.client = LlamaClient(model_path=LLAMA_MODEL_PATH)
                if self.client.model_path:
                    print("✓ Using Llama model (local, no API key needed)")
                else:
                    print("⚠ Llama model not found. Will auto-detect or download needed.")
            except Exception as e:
                print(f"⚠ Llama initialization failed: {e}")
                print("⚠ Note: Llama model needs to be downloaded first.")
                print("   See LLAMA_SETUP.md or run ./download_llama.sh")
                self.client = None
        else:
            # Optional: Use OpenAI/AISuite if explicitly configured
            try:
                if not OPENAI_API_KEY:
                    print("⚠ OpenAI API key not configured. Using Llama instead.")
                    # Try Llama as fallback
                    try:
                        from utils.llama_adapter import LlamaClient
                        self.client = LlamaClient(model_path=LLAMA_MODEL_PATH)
                        print("✓ Using Llama model instead (no API key needed)")
                    except:
                        self.client = None
                    return
                
                import aisuite as ai
                self.client = ai.Client()
                print("✓ Using OpenAI via AISuite")
            except ImportError:
                print("⚠ AISuite not installed. Using Llama instead.")
                # Try Llama as fallback
                try:
                    from utils.llama_adapter import LlamaClient
                    self.client = LlamaClient(model_path=LLAMA_MODEL_PATH)
                    print("✓ Using Llama model (no API key needed)")
                except:
                    self.client = None
    
    def _register_all_tools(self) -> List:
        """Register all available tools"""
        return [
            # Task management tools
            create_task,
            update_task_status,
            get_tasks_by_priority,
            calculate_productivity_metrics,
            get_all_tasks,
            delete_task,
            
            # Query tools
            query_tasks_with_code,
            
            # Email tools
            send_task_reminder,
            send_productivity_summary,
            send_task_completion_notification,
            send_custom_email,
            get_upcoming_tasks_for_reminder,
            
            # Visualization tools (note: these may need special handling)
            # create_productivity_chart,  # Complex function, may need wrapper
        ]
    
    def process_request(self, request: str, use_llm: bool = True) -> Dict[str, Any]:
        """
        Process a natural language request using the agent.
        
        Args:
            request: User's natural language request
            use_llm: Whether to use LLM for processing (requires Python 3.10+)
        
        Returns:
            Dictionary with response and execution details
        """
        routing = self.router.route(request)
        
        if not use_llm or not self.client:
            return {
                'status': 'info',
                'message': 'LLM not available. Download Llama model or configure OpenAI.',
                'routing': routing,
                'suggestion': 'Download Llama model: ./download_llama.sh or see LLAMA_SETUP.md',
                'available_tools': [tool.__name__ for tool in self.tools],
                'note': 'All tools work directly without LLM - use CLI commands instead'
            }
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": """You are a Task Management & Productivity Agent.
You help users manage tasks, track productivity, send reminders, and create visualizations.
Use the available tools to accomplish the user's request.
Be helpful, concise, and action-oriented."""
                    },
                    {
                        "role": "user",
                        "content": request
                    }
                ],
                tools=self.tools,
                max_turns=10
            )
            
            return {
                'status': 'success',
                'response': response.choices[0].message.content,
                'routing': routing,
                'model': self.model,
                'tools_used': len(response.choices[0].message.tool_calls) if hasattr(response.choices[0].message, 'tool_calls') and response.choices[0].message.tool_calls else 0
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Error processing request: {e}',
                'routing': routing,
                'error': str(e)
            }
    
    def get_available_tools(self) -> List[Dict]:
        """Get list of all available tools with descriptions"""
        tools_info = []
        for tool in self.tools:
            tools_info.append({
                'name': tool.__name__,
                'description': tool.__doc__ or 'No description available',
                'module': tool.__module__
            })
        return tools_info
    
    def get_system_status(self) -> Dict:
        """Get system status and capabilities"""
        from models.task import TaskManager
        from config import TASKS_DB_PATH
        
        task_manager = TaskManager(TASKS_DB_PATH)
        all_tasks = task_manager.get_all_tasks()
        
        return {
            'llm_available': self.client is not None,
            'model': self.model if self.client else None,
            'total_tools': len(self.tools),
            'total_tasks': len(all_tasks),
            'capabilities': {
                'task_management': True,
                'code_as_plan': True,
                'email_notifications': True,
                'visualizations': True,
                'reflection': True
            }
        }

