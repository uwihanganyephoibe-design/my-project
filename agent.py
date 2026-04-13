from openai import OpenAI
from cn_mcp import MCPClient
import json
import re

# =====================================================
# CONFIG
# =====================================================

llm = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="8bf97635-f3c2-47c1-b7e5-26c125f4df3a"
)

mcp = MCPClient(api_key="2b1df4a1-e473-4e66-9ccb-203caa396614")



# =====================================================
# LOAD + NORMALIZE TOOLS
# =====================================================

tools_raw = mcp.list_tools()

# ---- normalize any MCP format ----
if isinstance(tools_raw, str):
    tools_raw = json.loads(tools_raw)

if isinstance(tools_raw, dict):
    tools_raw = tools_raw.get("tools", [])

if isinstance(tools_raw, list):
    if len(tools_raw) > 0 and isinstance(tools_raw[0], dict):
        tool_names = [t["name"] for t in tools_raw]
    else:
        tool_names = tools_raw
else:
    raise ValueError("Unknown tool format")

print("Allowed tools:", tool_names)



# =====================================================
# MEMORY
# =====================================================

memory = []

def add(role, content, name=None):
    msg = {"role": role, "content": content}
    if name:
        msg["name"] = name
    memory.append(msg)

def last4():
    return memory[-4:]



# =====================================================
# SYSTEM PROMPT
# =====================================================

SYSTEM = f"""
You are a strict AI assistant with tool access.

Allowed tools:
{", ".join(tool_names)}

RULES:
- Use ONLY tools listed above
- Tool names must match EXACTLY
- NEVER invent tools
- NEVER explain when calling tools

If tool is required respond ONLY with valid JSON in this exact format:

{{"tool": "tool_name", "arguments": {{}}}}

If no tool needed respond normally.
"""



# =====================================================
# JSON EXTRACTION (LLM SAFE)
# =====================================================

def extract_json(text):
    """
    Extract JSON even if model adds explanation text.
    """
    # Try to parse the entire text as JSON first
    try:
        return json.loads(text.strip())
    except:
        pass
    
    # Look for JSON object pattern (non-greedy)
    match = re.search(r'\{[^{}]*"tool"[^{}]*\}', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except:
            pass
    
    # More flexible pattern for nested JSON
    brace_count = 0
    start = -1
    for i, char in enumerate(text):
        if char == '{':
            if brace_count == 0:
                start = i
            brace_count += 1
        elif char == '}':
            brace_count -= 1
            if brace_count == 0 and start != -1:
                try:
                    return json.loads(text[start:i+1])
                except:
                    continue
    
    raise ValueError("No valid JSON found")



# =====================================================
# CHAT FUNCTION
# =====================================================

def chat(user_input):

    add("user", user_input)

    messages = [{"role": "system", "content": SYSTEM}] + last4()

    response = llm.chat.completions.create(
        model="gptos",
        messages=messages
    )

    reply = response.choices[0].message.content.strip()

    # =================================================
    # TRY TOOL CALL
    # =================================================
    try:
        # Try to extract JSON from the response
        data = extract_json(reply)
        if "tool" in data:
            tool_name = data["tool"]
            args = data.get("arguments", {})

            # ---- STRICT VALIDATION ----
            if tool_name not in tool_names:
                raise ValueError(f"Invalid tool requested: {tool_name}")

            print(f"\n[TOOL CALL] {tool_name} -> {args}")

            result = mcp.call_tool(tool_name, args)

            # assistant decided tool
            add("assistant", reply)

            # tool response message
            add("tool", str(result), name=tool_name)

            # followup reasoning
            followup = llm.chat.completions.create(
                model="gptos",
                messages=[{"role": "system", "content": SYSTEM}] + last4()
            )

            final = followup.choices[0].message.content.strip()

            add("assistant", final)

            return final

    except Exception as e:
        print("Tool parse error:", e)

    # =================================================
    # NORMAL RESPONSE
    # =================================================
    add("assistant", reply)
    return reply



# =====================================================
# RUN LOOP
# =====================================================

if __name__ == "__main__":

    print("\n🚀 Agent started (type 'exit')\n")

    while True:

        try:
            user = input("You: ")

            if user.lower() == "exit":
                break

            output = chat(user)
            print("AI:", output)
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")
            continue