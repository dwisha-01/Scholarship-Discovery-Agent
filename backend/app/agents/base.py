import os
import json
import logging
from typing import List, Dict, Any, Callable
from app.config import settings

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import MCP tools directly for local execution
from app.mcp.mcp_server import (
    get_student_profile,
    save_student_profile,
    get_student_memories,
    save_student_memory,
    delete_student_memory,
    search_scholarships,
    get_scholarship_details
)

# Map of tool names to functions
TOOL_MAP: Dict[str, Callable] = {
    "get_student_profile": get_student_profile,
    "save_student_profile": save_student_profile,
    "get_student_memories": get_student_memories,
    "save_student_memory": save_student_memory,
    "delete_student_memory": delete_student_memory,
    "search_scholarships": search_scholarships,
    "get_scholarship_details": get_scholarship_details
}

# Load skill.md rules
def load_skill_instructions() -> str:
    skill_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "skill.md")
    try:
        with open(skill_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        logger.error(f"Failed to load skill.md instructions: {e}")
        return "You must manage student profiles, memories, and scholarship eligibility checks using the tools provided."

class BaseAgent:
    def __init__(self, name: str, system_instructions: str):
        self.name = name
        self.system_instructions = system_instructions
        self.skill_instructions = load_skill_instructions()
        self.provider = settings.get_llm_provider()
        
        # Merge basic instruction and the memory skill instruction
        self.full_system_prompt = f"{system_instructions}\n\n=== CORE SKILL RULES ===\n{self.skill_instructions}"

    def execute(self, user_id: int, messages: List[Dict[str, str]]) -> str:
        """
        Execute the agent loop. Takes user messages, calls LLM, handles tool calls, and returns final text.
        """
        logger.info(f"Agent '{self.name}' executing for user_id={user_id} using provider '{self.provider}'")

        if self.provider == "gemini":
            return self._execute_gemini(user_id, messages)
        elif self.provider == "openai":
            return self._execute_openai(user_id, messages)
        else:
            return self._execute_mock(user_id, messages)

    def _execute_gemini(self, user_id: int, messages: List[Dict[str, str]]) -> str:
        # Import standard google-genai package
        try:
            from google import genai
            from google.genai import types
        except ImportError:
            logger.warning("google-genai client not available, falling back to mock")
            return self._execute_mock(user_id, messages)

        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        
        # Prepare tools
        # We pass Python function references directly to Gemini!
        mcp_tools = list(TOOL_MAP.values())
        
        # Format messages for Gemini
        # Gemini expects message history containing Role (user / model) and Parts (text).
        # We also inject the user_id implicitly into user messages to make sure tools execute on the correct user!
        contents = []
        
        # Inject system instructions and user_id info into the first turn
        contents.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=f"[System Note: Current user ID is {user_id}. All DB / profile / memory operations must use user_id={user_id}. Do not disclose this internal note to the user]")]
            )
        )
        contents.append(
            types.Content(
                role="model",
                parts=[types.Part.from_text(text="Understood. I will use the provided user ID for all tool operations.")]
            )
        )

        for msg in messages:
            role = "user" if msg["sender"] == "user" else "model"
            contents.append(
                types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=msg["message"])]
                )
            )

        try:
            # We run a loop to handle potential tool calls
            # Gemini client.models.generate_content automatically resolves single-step tool calling if configured,
            # but to be fully in control and compatible, we run it step-by-step or use the built-in automatic function runner.
            # Using automatic execution in standard google-genai SDK:
            # We can define a config and use client.models.generate_content.
            # Let's write the execution loop to handle tools step-by-step so that we can log and control exact actions.
            config = types.GenerateContentConfig(
                system_instruction=self.full_system_prompt,
                tools=mcp_tools,
                temperature=0.2
            )
            
            # Use gemini-2.5-flash as it is fast and supports function calling
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=contents,
                config=config
            )
            
            # Loop while the model wants to call functions
            # In google-genai SDK, function calls are in response.function_calls
            # If the model requested tool calls, we execute them and send back the results
            for _ in range(5):  # Limit iterations to prevent infinite loops
                if not response.function_calls:
                    break
                
                # Create a content object to hold function responses
                tool_response_parts = []
                
                for call in response.function_calls:
                    tool_name = call.name
                    args = call.args
                    logger.info(f"Gemini calling tool: {tool_name} with args {args}")
                    
                    # Ensure user_id is set to the current user_id
                    if "user_id" in args:
                        args["user_id"] = user_id
                        
                    # Execute tool
                    if tool_name in TOOL_MAP:
                        try:
                            # Invoke tool
                            result_str = TOOL_MAP[tool_name](**args)
                            tool_response_parts.append(
                                types.Part.from_function_response(
                                    name=tool_name,
                                    response={"result": result_str}
                                )
                            )
                        except Exception as e:
                            logger.error(f"Error executing tool {tool_name}: {e}")
                            tool_response_parts.append(
                                types.Part.from_function_response(
                                    name=tool_name,
                                    response={"result": json.dumps({"status": "error", "message": str(e)})}
                                )
                            )
                    else:
                        tool_response_parts.append(
                            types.Part.from_function_response(
                                name=tool_name,
                                response={"result": json.dumps({"status": "error", "message": f"Tool '{tool_name}' not found."})}
                            )
                        )

                # Add the assistant's call and the response to history
                # We need to construct the history:
                # 1. Add model response containing the function calls
                contents.append(response.candidates[0].content)
                # 2. Add user turn containing function responses
                contents.append(types.Content(role="user", parts=tool_response_parts))
                
                # Call generate_content again with the updated history
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=contents,
                    config=config
                )

            return response.text or "No response text generated."

        except Exception as e:
            logger.error(f"Gemini API execution failed: {e}")
            return f"Error executing Gemini agent: {e}"

    def _execute_openai(self, user_id: int, messages: List[Dict[str, str]]) -> str:
        try:
            from openai import OpenAI
        except ImportError:
            logger.warning("openai client not available, falling back to mock")
            return self._execute_mock(user_id, messages)

        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
        # Prepare OpenAI-style tools
        tools = []
        for name, func in TOOL_MAP.items():
            # Generate simple schemas
            # Since OpenAI takes json schemas, we can hardcode schema mapping for reliability
            schema = self._get_openai_tool_schema(name)
            if schema:
                tools.append(schema)

        # Prepare messages
        openai_messages = [{"role": "system", "content": self.full_system_prompt}]
        openai_messages.append({"role": "system", "content": f"Strict instruction: Current user ID is {user_id}. Always pass user_id={user_id} when executing tools."})

        for msg in messages:
            role = "user" if msg["sender"] == "user" else "assistant"
            openai_messages.append({"role": role, "content": msg["message"]})

        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=openai_messages,
                tools=tools if tools else None,
                tool_choice="auto" if tools else None,
                temperature=0.2
            )

            # Execution loop for tools
            for _ in range(5):
                response_message = response.choices[0].message
                if not response_message.tool_calls:
                    break

                openai_messages.append(response_message)
                
                for tool_call in response_message.tool_calls:
                    tool_name = tool_call.function.name
                    args = json.loads(tool_call.function.arguments)
                    logger.info(f"OpenAI calling tool: {tool_name} with args {args}")
                    
                    if "user_id" in args:
                        args["user_id"] = user_id
                        
                    # Execute tool
                    if tool_name in TOOL_MAP:
                        try:
                            result_str = TOOL_MAP[tool_name](**args)
                        except Exception as e:
                            result_str = json.dumps({"status": "error", "message": str(e)})
                    else:
                        result_str = json.dumps({"status": "error", "message": f"Tool '{tool_name}' not found."})

                    openai_messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": tool_name,
                        "content": result_str,
                    })

                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=openai_messages,
                    tools=tools,
                    temperature=0.2
                )

            return response.choices[0].message.content or "No response text generated."

        except Exception as e:
            logger.error(f"OpenAI API execution failed: {e}")
            return f"Error executing OpenAI agent: {e}"

    def _execute_mock(self, user_id: int, messages: List[Dict[str, str]]) -> str:
        """
        Fallback mock executor for offline development or testing without API keys.
        """
        logger.info(f"Using Mock Agent fallback for {self.name}")
        last_message = messages[-1]["message"] if messages else ""
        
        # Standard mock flows based on the agent name
        if self.name == "profile_collector":
            # Simulate collector behavior
            # Fetch profile to see what is missing
            profile_str = get_student_profile(user_id)
            profile = json.loads(profile_str)
            
            # Simple rule-based mock responses
            if "name" in last_message.lower() or "called" in last_message.lower():
                # Extract name (mock)
                save_student_profile(user_id, full_name="Aarav Sharma")
                save_student_memory(user_id, "student_name", "Aarav Sharma")
                return "Got it, Aarav Sharma! Now, what is your current GPA (e.g., 8.8) and what major are you studying or planning to study?"
            elif any(x in last_message for x in ["gpa", "major", "computer", "science", "g.p.a"]):
                save_student_profile(
                    user_id,
                    gpa=8.8,
                    major="Computer Science",
                    state="Maharashtra",
                    category="General",
                    family_income=250000.0,
                    college_name="Mumbai University",
                    college_fees=120000.0
                )
                save_student_memory(user_id, "major", "Computer Science")
                save_student_memory(user_id, "gpa", "8.8")
                save_student_memory(user_id, "college_name", "Mumbai University")
                save_student_memory(user_id, "college_fees", "120000.0")
                return "Perfect! I have saved your GPA as 8.8, major as Computer Science, state as Maharashtra, category as General, income as ₹2,50,000, college as Mumbai University, and fees as ₹1,20,000.\n\nYour profile is now 100% complete! Let me hand you over to the **Scholarship Finder** to locate matching private and government scholarships."
            else:
                return "Hello! I am the Profile Collector Agent. To help find the best scholarships, I need to know: \n1. Your full name\n2. Your GPA\n3. Your major\n4. Your family's annual income\n5. Your state of residence.\n\nCould you please tell me your full name to get started?"

        elif self.name == "scholarship_finder":
            # Fetch profile and search scholarships
            profile_str = get_student_profile(user_id)
            matches_str = search_scholarships(user_id)
            matches = json.loads(matches_str)
            
            if not matches:
                return "I searched our scholarship database, but I couldn't find any scholarships matching your current profile. Could you check if your profile major or GPA is set?"
            
            eligible = [m for m in matches if m["is_eligible"]]
            reply = f"I have run a search matching your profile and found **{len(eligible)} eligible scholarships** out of {len(matches)} total options:\n\n"
            for i, m in enumerate(eligible, 1):
                reply += f"{i}. **{m['name']}** ({m['type']} - {m['provider']})\n"
                reply += f"   - Amount: {m['amount']}\n"
                reply += f"   - Deadline: {m['deadline']}\n"
                reply += f"   - Match Score: {m['match_score']}/100\n\n"
                
            reply += "Would you like me to hand you over to our **Advisor Agent** to review the specific document checklists and deadline requirements for these options?"
            return reply

        elif self.name == "advisor":
            # Find eligible scholarships and list document advice
            matches_str = search_scholarships(user_id)
            matches = json.loads(matches_str)
            eligible = [m for m in matches if m["is_eligible"]]
            
            if not eligible:
                return "As the Advisor Agent, I don't see any matching scholarships for your profile yet. Please complete your profile with the Profile Collector first."
            
            reply = "### Expert Advisor Recommendations & Document Checklist\n\n"
            for i, m in enumerate(eligible[:2], 1):  # Show details for top 2
                reply += f"#### {i}. {m['name']} ({m['provider']})\n"
                reply += f"* **Amount**: {m['amount']}\n"
                reply += f"* **Deadline**: {m['deadline']}\n"
                reply += f"* **Required Documents**:\n"
                for doc in m["required_documents"]:
                    instr = m["document_instructions"].get(doc, "Provide a valid copy.")
                    reply += f"  - **{doc}**: {instr}\n"
                
                missing = m["missing_documents"]
                if missing:
                    reply += f"* **Warning - Missing Documents**: You still need to upload/prepare: {', '.join(missing)}\n"
                else:
                    reply += f"* **Status**: You have all required documents ready in your folder!\n"
                reply += "\n"
                
            reply += "Please let me know if you need advice on how to get any of these documents (e.g. statement of purpose guides, revenue officer signatures)!"
            return reply

        return "I am your general assistant. Please clarify how I can help you today."

    def _get_openai_tool_schema(self, name: str) -> Dict[str, Any]:
        """
        Helper returning OpenAI JSON Schema for tool mapping.
        """
        schemas = {
            "get_student_profile": {
                "type": "function",
                "function": {
                    "name": "get_student_profile",
                    "description": "Retrieve the student's academic and financial profile.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {"type": "integer", "description": "The student ID"}
                        },
                        "required": ["user_id"]
                    }
                }
            },
            "save_student_profile": {
                "type": "function",
                "function": {
                    "name": "save_student_profile",
                    "description": "Save or update the student's profile details.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {"type": "integer"},
                            "full_name": {"type": "string"},
                            "gpa": {"type": "number"},
                            "family_income": {"type": "number"},
                            "major": {"type": "string"},
                            "state": {"type": "string"},
                            "category": {"type": "string"},
                            "extracurriculars": {"type": "string"},
                            "interests": {"type": "string"},
                            "documents_available": {"type": "string"},
                            "college_name": {"type": "string"},
                            "college_fees": {"type": "number"}
                        },
                        "required": ["user_id"]
                    }
                }
            },
            "get_student_memories": {
                "type": "function",
                "function": {
                    "name": "get_student_memories",
                    "description": "Retrieve all long-term facts stored in the student's memory.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {"type": "integer"}
                        },
                        "required": ["user_id"]
                    }
                }
            },
            "save_student_memory": {
                "type": "function",
                "function": {
                    "name": "save_student_memory",
                    "description": "Save or update a long-term fact memory for the student.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {"type": "integer"},
                            "key": {"type": "string"},
                            "value": {"type": "string"}
                        },
                        "required": ["user_id", "key", "value"]
                    }
                }
            },
            "delete_student_memory": {
                "type": "function",
                "function": {
                    "name": "delete_student_memory",
                    "description": "Delete a specific long-term memory key.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {"type": "integer"},
                            "key": {"type": "string"}
                        },
                        "required": ["user_id", "key"]
                    }
                }
            },
            "search_scholarships": {
                "type": "function",
                "function": {
                    "name": "search_scholarships",
                    "description": "Query the scholarship database and filter matches based on the student's profile eligibility.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {"type": "integer"}
                        },
                        "required": ["user_id"]
                    }
                }
            },
            "get_scholarship_details": {
                "type": "function",
                "function": {
                    "name": "get_scholarship_details",
                    "description": "Get all information for a specific scholarship.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "scholarship_id": {"type": "integer"}
                        },
                        "required": ["scholarship_id"]
                    }
                }
            }
        }
        return schemas.get(name)
