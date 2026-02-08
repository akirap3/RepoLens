import os
import warnings
warnings.filterwarnings("ignore", category=FutureWarning, module="tree_sitter")

from tree_sitter_languages import get_parser, get_language
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

parser = get_parser("python")
language = get_language("python")

def extract_detailed_context(file_path):
    with open(file_path, "r") as f:
        code = f.read()
    
    tree = parser.parse(bytes(code, "utf8"))
    root = tree.root_node
    
    # Advanced Query: Capture names, parameters, and docstrings
    query = language.query("""
        (function_definition 
            name: (identifier) @name
            parameters: (parameters) @params
            body: (block (expression_statement (string) @docstring)?)?
        ) @func
        (class_definition 
            name: (identifier) @class_name
            body: (block (expression_statement (string) @class_docstring)?)?
        ) @class
        (import_from_statement (dotted_name) @from_mod)
        (import_statement name: (dotted_name) @imp_mod)
    """)

    context = {"symbols": [], "imports": []}
    captures = query.captures(root)
    seen_classes = set()  # Track to avoid duplicates from optional pattern matching
    
    # Process captures into a structured format
    for node, tag in captures:
        if tag == "name":
            params = node.next_sibling.text.decode('utf8')
            context["symbols"].append(f"Function: {node.text.decode('utf8')}{params}")
        elif tag == "docstring":
            context["symbols"].append(f"  └─ Description: {node.text.decode('utf8').strip()}")
        elif tag == "class_name":
            class_text = node.text.decode('utf8')
            if class_text not in seen_classes:
                seen_classes.add(class_text)
                context["symbols"].append(f"Class: {class_text}")
        elif tag == "class_docstring":
            context["symbols"].append(f"  └─ Class Logic: {node.text.decode('utf8').strip()}")
        elif tag in ["from_mod", "imp_mod"]:
            context["imports"].append(node.text.decode('utf8'))
            
    return context

def main():
    target_dir = "./my_project"
    full_repo_xml = "<repository_context>\n"

    for root_dir, _, files in os.walk(target_dir):
        for file in files:
            if file.endswith(".py"):
                path = os.path.join(root_dir, file)
                rel_path = os.path.relpath(path, target_dir)
                ctx = extract_detailed_context(path)
                
                # Wrap each file in XML for better LLM parsing
                full_repo_xml += f"  <file path='{rel_path}'>\n"
                full_repo_xml += "    <imports>" + ", ".join(ctx["imports"]) + "</imports>\n"
                full_repo_xml += "    <interface>\n      " + "\n      ".join(ctx["symbols"]) + "\n    </interface>\n"
                full_repo_xml += "  </file>\n"

    full_repo_xml += "</repository_context>"

    print("--- Generated XML Context ---\n", full_repo_xml)

    # Ask the AI to explain the "Mental Model" it formed
    response = client.chat.completions.create(
        model="arcee-ai/trinity-large-preview:free",
        messages=[
            {"role": "system", "content": "You are a lead architect. Analyze the provided repository XML. Explain the system's core logic, how the files collaborate, and identify any architectural risks."},
            {"role": "user", "content": f"Analyze this structure:\n{full_repo_xml}"}
        ]
    )

    print("\n--- AI ARCHITECTURAL ANALYSIS ---")
    print(response.choices[0].message.content)

if __name__ == "__main__":
    main()