import os
import re
import tempfile
import gradio as gr
from openai import OpenAI

# Custom CSS for glassmorphism, glowing styling, custom typography
CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* Main layouts and font settings */
body, .gradio-container {
    font-family: 'Outfit', sans-serif !important;
    background-color: #0b0f19 !important;
    color: #e2e8f0 !important;
}

.monospace, code, pre, textarea, .code-editor {
    font-family: 'JetBrains Mono', monospace !important;
}

/* Glassmorphism containers */
.glass-container {
    background: rgba(17, 24, 39, 0.55) !important;
    backdrop-filter: blur(12px) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 16px !important;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.4) !important;
    padding: 24px !important;
    margin-bottom: 24px !important;
    transition: all 0.3s ease;
}

.glass-container:hover {
    border-color: rgba(99, 102, 241, 0.2) !important;
    box-shadow: 0 8px 32px 0 rgba(99, 102, 241, 0.1) !important;
}

/* Glowing titles */
.hero-title h1 {
    background: linear-gradient(135deg, #a78bfa 0%, #6366f1 50%, #3b82f6 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 800 !important;
    font-size: 2.8rem !important;
    text-align: center;
    margin-bottom: 0.2rem !important;
    letter-spacing: -0.025em;
    filter: drop-shadow(0px 2px 10px rgba(99, 102, 241, 0.35));
}

.hero-subtitle {
    text-align: center;
    color: #94a3b8 !important;
    font-size: 1.1rem !important;
    margin-bottom: 2rem !important;
}

/* Styling custom elements like buttons */
.neon-btn {
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    letter-spacing: 0.025em;
    box-shadow: 0 4px 15px rgba(99, 102, 241, 0.4) !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
}

.neon-btn:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 22px rgba(99, 102, 241, 0.65) !important;
    filter: brightness(1.1);
}

.secondary-btn {
    background: rgba(30, 41, 59, 0.6) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    color: #e2e8f0 !important;
    border-radius: 10px !important;
    font-weight: 500 !important;
    transition: all 0.3s ease !important;
}

.secondary-btn:hover {
    background: rgba(30, 41, 59, 0.9) !important;
    border-color: rgba(99, 102, 241, 0.5) !important;
    color: #ffffff !important;
}

/* Custom visual styling for step-by-step trace block */
.trace-block {
    background: rgba(99, 102, 241, 0.07) !important;
    border-left: 4px solid #818cf8 !important;
    padding: 20px !important;
    border-radius: 6px 12px 12px 6px !important;
    margin-bottom: 15px !important;
    box-shadow: inset 0 0 10px rgba(99, 102, 241, 0.05) !important;
}

.trace-block h3 {
    color: #a78bfa !important;
    margin-top: 0 !important;
    margin-bottom: 0.5rem !important;
    font-size: 1.3rem !important;
}

/* Accordions and borders */
.gr-form {
    border-color: rgba(255, 255, 255, 0.08) !important;
}

.tabitem {
    background: transparent !important;
    border: none !important;
}

.tabs {
    border-bottom: 1px solid rgba(255, 255, 255, 0.1) !important;
}

/* Make outputs scrollable and sleek */
.output-markdown {
    max-height: 600px;
    overflow-y: auto;
}

/* Markdown prose overrides for premium visibility & high contrast */
.prose, .output-markdown, .trace-block {
    color: #e2e8f0 !important;
}

.prose p, .output-markdown p, .trace-block p {
    color: #f1f5f9 !important;
    line-height: 1.8 !important;
    font-size: 1.05rem !important;
    margin-bottom: 1rem !important;
}

.prose ul, .output-markdown ul, .trace-block ul {
    list-style-type: disc !important;
    margin-left: 1.5rem !important;
    margin-bottom: 1rem !important;
}

.prose ol, .output-markdown ol, .trace-block ol {
    list-style-type: decimal !important;
    margin-left: 1.5rem !important;
    margin-bottom: 1rem !important;
}

.prose li, .output-markdown li, .trace-block li {
    color: #f1f5f9 !important;
    line-height: 1.7 !important;
    margin-bottom: 0.5rem !important;
}

.prose h1, .output-markdown h1 {
    color: #c084fc !important;
    font-size: 2.1rem !important;
    font-weight: 700 !important;
    margin-top: 1.8rem !important;
    margin-bottom: 1.1rem !important;
}

.prose h2, .output-markdown h2 {
    color: #a78bfa !important;
    font-size: 1.65rem !important;
    font-weight: 600 !important;
    margin-top: 1.6rem !important;
    margin-bottom: 0.9rem !important;
}

.prose h3, .output-markdown h3 {
    color: #818cf8 !important;
    font-size: 1.38rem !important;
    font-weight: 600 !important;
    margin-top: 1.3rem !important;
    margin-bottom: 0.7rem !important;
}

.prose strong, .output-markdown strong, .trace-block strong {
    color: #f472b6 !important; /* Vibrant pink highlight for keywords */
    font-weight: 600 !important;
}

.prose code, .output-markdown code, .trace-block code {
    background-color: rgba(99, 102, 241, 0.18) !important;
    color: #a5b4fc !important;
    padding: 0.2rem 0.45rem !important;
    border-radius: 4px !important;
    font-size: 0.95rem !important;
    border: 1px solid rgba(99, 102, 241, 0.3) !important;
    font-family: 'JetBrains Mono', monospace !important;
}

.prose pre, .output-markdown pre {
    background-color: #030712 !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 8px !important;
    padding: 16px !important;
    overflow-x: auto !important;
    margin: 1.2rem 0 !important;
}

.prose pre code, .output-markdown pre code {
    background-color: transparent !important;
    border: none !important;
    padding: 0 !important;
    color: #f1f5f9 !important;
}

/* Premium table styling inside markdown outputs */
.prose table, .output-markdown table {
    width: 100% !important;
    border-collapse: collapse !important;
    margin: 1.5rem 0 !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 8px !important;
    overflow: hidden !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2) !important;
}

.prose th, .output-markdown th {
    background-color: rgba(99, 102, 241, 0.2) !important;
    color: #c084fc !important;
    font-weight: 600 !important;
    padding: 12px 16px !important;
    text-align: left !important;
    border-bottom: 2px solid rgba(99, 102, 241, 0.3) !important;
}

.prose td, .output-markdown td {
    padding: 12px 16px !important;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05) !important;
    color: #e2e8f0 !important;
    vertical-align: middle !important;
}

.prose tr:nth-child(even), .output-markdown tr:nth-child(even) {
    background-color: rgba(255, 255, 255, 0.02) !important;
}

.prose tr:hover, .output-markdown tr:hover {
    background-color: rgba(99, 102, 241, 0.07) !important;
}
"""

SAMPLE_CODES = {
    "Python: Fibonacci": (
        "python",
        """def fibonacci(n):
    a, b = 0, 1
    for i in range(n):
        print(f"Iteration {i}: a = {a}")
        a, b = b, a + b
    return a

fibonacci(5)"""
    ),
    "JavaScript: Bubble Sort": (
        "javascript",
        """function bubbleSort(arr) {
    let n = arr.length;
    for (let i = 0; i < n; i++) {
        for (let j = 0; j < n - i - 1; j++) {
            if (arr[j] > arr[j + 1]) {
                let temp = arr[j];
                arr[j] = arr[j + 1];
                arr[j + 1] = temp;
            }
        }
    }
    return arr;
}

bubbleSort([3, 1, 4]);"""
    ),
    "C++: Pointer Swap": (
        "cpp",
        """#include <iostream>
using namespace std;

void swap(int* x, int* y) {
    int temp = *x;
    *x = *y;
    *y = temp;
}

int main() {
    int a = 5, b = 10;
    swap(&a, &b);
    cout << "a: " << a << ", b: " << b << endl;
    return 0;
}"""
    )
}

LANGUAGE_MAPPING = {
    "python": "python",
    "javascript": "javascript",
    "c++": "cpp",
    "cpp": "cpp",
    "c": "c",
    "java": "markdown",
    "go": "markdown",
    "rust": "markdown",
    "html": "html",
    "css": "css",
    "html/css": "html"
}

LANG_LABEL_MAP = {
    "python": "Python",
    "javascript": "JavaScript",
    "cpp": "C++",
    "c": "C",
    "java": "Java",
    "go": "Go",
    "rust": "Rust",
    "html": "HTML/CSS"
}

def detect_language(code):
    if not code or not code.strip():
        return "python"
    
    code_lower = code.lower()
    
    # Heuristics for language detection (ordered from most specific to generic)
    if "public class " in code or "System.out." in code or ("class " in code and "main(" in code and "String[]" in code):
        return "java"
    if "#include" in code:
        if "std::" in code or "cout" in code or "cin" in code or "vector<" in code or "iostream" in code or "using namespace" in code:
            return "cpp"
        return "c"
    if "package main" in code or "fmt.Print" in code:
        return "go"
    if "fn main()" in code or "println!" in code:
        return "rust"
    if "function " in code or "const " in code or "let " in code or "console.log" in code or "document.get" in code:
        return "javascript"
    if "body {" in code_lower or "div {" in code_lower or "margin:" in code_lower or "padding:" in code_lower or "@media" in code_lower or "color:" in code_lower:
        return "css"
    if "<html" in code_lower or "<div" in code_lower or "<body" in code_lower or "<p" in code_lower or "href=" in code_lower:
        return "html"
    if "def " in code or "import " in code or "print(" in code or "elif " in code or "lambda " in code:
        return "python"
        
    return "python"


def parse_llm_response(raw_text):
    """
    Parses the structured text from Qwen based on custom delimiters:
    ===SECTION_NAME===
    """
    sections = {
        "OVERVIEW": "No overview details generated.",
        "LANGUAGE": "Detected Language",
        "BEGINNER_SUMMARY": "No beginner friendly summary generated.",
        "LINE_BY_LINE": [],
        "EXECUTION_TRACE": [],
        "COMPLEXITY": "No complexity analysis generated.",
        "EXPECTED_OUTPUT": "No expected output generated."
    }
    
    pattern = r"===(OVERVIEW|LANGUAGE|BEGINNER_SUMMARY|LINE_BY_LINE|EXECUTION_TRACE|COMPLEXITY|EXPECTED_OUTPUT)==="
    parts = re.split(pattern, raw_text)
    
    # re.split leaves the original text split into tokens: [text_before, section1, text1, section2, text2, ...]
    for i in range(1, len(parts), 2):
        sec_name = parts[i]
        sec_content = parts[i+1].strip()
        if sec_name in sections:
            sections[sec_name] = sec_content

    # Post-process Line-by-Line
    line_by_line = []
    if isinstance(sections["LINE_BY_LINE"], str) and sections["LINE_BY_LINE"]:
        for line in sections["LINE_BY_LINE"].split("\n"):
            if "||" in line:
                line_parts = line.split("||")
                if len(line_parts) >= 3:
                    line_by_line.append((
                        line_parts[0].strip().replace("Line ", ""),
                        line_parts[1].strip(),
                        line_parts[2].strip()
                    ))
                elif len(line_parts) == 2:
                    line_by_line.append((
                        line_parts[0].strip().replace("Line ", ""),
                        "",
                        line_parts[1].strip()
                    ))
    sections["LINE_BY_LINE"] = line_by_line

    # Post-process Execution Trace
    execution_trace = []
    if isinstance(sections["EXECUTION_TRACE"], str) and sections["EXECUTION_TRACE"]:
        for line in sections["EXECUTION_TRACE"].split("\n"):
            if "||" in line:
                trace_parts = line.split("||")
                if len(trace_parts) >= 4:
                    execution_trace.append({
                        "step": trace_parts[0].strip().replace("Step ", ""),
                        "line": trace_parts[1].strip(),
                        "state": trace_parts[2].strip(),
                        "description": trace_parts[3].strip()
                    })
                elif len(trace_parts) == 3:
                    execution_trace.append({
                        "step": trace_parts[0].strip().replace("Step ", ""),
                        "line": "",
                        "state": trace_parts[1].strip(),
                        "description": trace_parts[2].strip()
                    })
    sections["EXECUTION_TRACE"] = execution_trace
    
    return sections

def render_markdown_report(sections, original_code):
    """Compiles sections back to a clean markdown report for downloading."""
    lbl_table = "| Line | Code | Explanation |\n|---|---|---|\n"
    for num, code, explanation in sections["LINE_BY_LINE"]:
        lbl_table += f"| {num} | `{code}` | {explanation} |\n"
        
    trace_table = "| Step | Code Line | State | Description |\n|---|---|---|---|\n"
    for step in sections["EXECUTION_TRACE"]:
        trace_table += f"| {step['step']} | `{step['line']}` | `{step['state']}` | {step['description']} |\n"

    report = f"""# AI Code Explanation Report
**Language:** {sections['LANGUAGE']}

## Overview
{sections['OVERVIEW']}

## Beginner Friendly Summary
{sections['BEGINNER_SUMMARY']}

## Line-by-Line Breakdown
{lbl_table}

## Execution Trace
{trace_table}

## Complexity Analysis
{sections['COMPLEXITY']}

## Expected Output
{sections['EXPECTED_OUTPUT']}
"""
    return report

def explain_code(hf_token, code):
    if not hf_token.strip():
        return (
            "### Please enter a Hugging Face API Key.",
            "", "", [], [], 0, gr.update(visible=False), None,
            "", gr.update(maximum=1, value=0)
        )
    if not code.strip():
        return (
            "### Please enter some source code to explain.",
            "", "", [], [], 0, gr.update(visible=False), None,
            "", gr.update(maximum=1, value=0)
        )

    try:
        client = OpenAI(
            base_url="https://router.huggingface.co/v1",
            api_key=hf_token
        )

        prompt = f"""
You are an expert programming tutor.

Analyze the following code.

Provide your response strictly formatted using the specific section delimiters below. Do not add any text before or after these delimiters, as this output is parsed programmatically.

===OVERVIEW===
[Provide a clear high-level description of what the code does and its primary purpose. Use bullet points.]

===LANGUAGE===
[Write the programming language name only, e.g., Python, JavaScript, C++, C, Java, Go, Rust]

===BEGINNER_SUMMARY===
[Provide a friendly, simple, analogy-based explanation of the code for someone who has never coded before.]

===LINE_BY_LINE===
[List EVERY line of code (or small logical line groups) and its explanation.
Use the exact format:
Line NUMBER || CODE_SNIPPET || EXPLANATION
For example:
Line 1 || def fibonacci(n): || Defines a function named fibonacci that takes a number n.
Line 2 ||     a, b = 0, 1 || Initializes variables a to 0 and b to 1.
]

===EXECUTION_TRACE===
[Show the step-by-step execution trace of the code. If the code contains loops or conditionals, trace each step/iteration. Keep it to a maximum of 15 steps if it is a long loop.
Use the exact format:
Step NUMBER || ACTIVE_LINE_CODE || VARIABLE_STATE || STEP_EXPLANATION
For example:
Step 1 || a, b = 0, 1 || a=0, b=1 || Initialized Fibonacci state.
Step 2 || for i in range(n): || i=0, a=0, b=1 || Started loop, loop counter i set to 0.
Step 3 || a, b = b, a + b || i=0, a=1, b=1 || Updated values: a gets b (1), b gets a+b (1).
Step 4 || for i in range(n): || i=1, a=1, b=1 || Next iteration, loop counter i set to 1.
]

===COMPLEXITY===
[Provide the time and space complexity of the code in Big-O notation, with a brief sentence explaining why.]

===EXPECTED_OUTPUT===
[Show the exact expected output of the code when run, or explain what the final return value is.]

Code to analyze:
{code}
"""

        completion = client.chat.completions.create(
            model="Qwen/Qwen2.5-Coder-7B-Instruct:nscale",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2500,
            temperature=0.2
        )

        raw_output = completion.choices[0].message.content
        sections = parse_llm_response(raw_output)
        
        # Build UI views
        overview_md = f"### 🔍 Overview\n{sections['OVERVIEW']}\n\n### 🎓 Beginner-Friendly Analogy\n{sections['BEGINNER_SUMMARY']}"
        
        # Build line by line table
        lbl_md = "### 📋 Line-by-Line Breakdown\n\n| Line | Code Snippet | Explanation |\n| :--- | :--- | :--- |\n"
        for num, line_code, explanation in sections["LINE_BY_LINE"]:
            lbl_md += f"| **Line {num}** | `{line_code}` | {explanation} |\n"
            
        complexity_and_output_md = f"### ⚡ Complexity Analysis\n{sections['COMPLEXITY']}\n\n### 🖥️ Expected Output\n```\n{sections['EXPECTED_OUTPUT']}\n```"

        # Create temporary markdown file for downloading
        report_md = render_markdown_report(sections, code)
        temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.md', encoding='utf-8')
        temp_file.write(report_md)
        temp_file.close()
        
        trace_steps = sections["EXECUTION_TRACE"]
        
        detected = detect_language(code)
        valid_lang = LANGUAGE_MAPPING.get(detected)

        if trace_steps:
            initial_step_md, _, slider_update = update_step_player(trace_steps, 0)
            trace_visible_update = gr.update(visible=True)
        else:
            initial_step_md = "### No interactive execution trace steps generated."
            slider_update = gr.update(maximum=1, value=0)
            trace_visible_update = gr.update(visible=False)

        return (
            overview_md,
            lbl_md,
            complexity_and_output_md,
            trace_steps,
            trace_steps,  # for step_player state representation
            0,            # reset step index
            trace_visible_update,
            temp_file.name,
            initial_step_md,
            slider_update
        )

    except Exception as e:
        error_msg = f"### ❌ Error occurred\n```\n{str(e)}\n```"
        return (
            error_msg,
            "", "", [], [], 0, gr.update(visible=False), None,
            "Error rendering trace.", gr.update(maximum=1, value=0)
        )

def update_step_player(steps, idx):
    if not steps:
        return "### No execution steps recorded.", 0, gr.update(maximum=1, value=0)
    
    # Keep index in bounds
    idx = max(0, min(idx, len(steps) - 1))
    step_data = steps[idx]
    
    step_num = step_data["step"]
    state = step_data["state"]
    desc = step_data["description"]
    
    # Variables table formatting
    var_table = "| Variable | Value |\n| :--- | :--- |\n"
    if state and state.strip() not in ("N/A", "-", "none"):
        # Split variables by comma
        vars_list = state.split(",")
        for var_item in vars_list:
            if "=" in var_item:
                name, val = var_item.split("=", 1)
                var_table += f"| **{name.strip()}** | `{val.strip()}` |\n"
            else:
                var_table += f"| - | `{var_item.strip()}` |\n"
    else:
        var_table += "| *None* | - |\n"

    step_md = f"""### 🔄 Step {step_num} of {len(steps)}

**Action Description:**
{desc}

#### 📊 Variables & Program State
{var_table}
"""
    return step_md, idx, gr.update(maximum=max(1, len(steps)-1), value=idx)

def next_step_fn(steps, idx):
    if not steps:
        return "### No execution steps.", 0, gr.update(maximum=1, value=0)
    new_idx = min(idx + 1, len(steps) - 1)
    return update_step_player(steps, new_idx)

def prev_step_fn(steps, idx):
    if not steps:
        return "### No execution steps.", 0, gr.update(maximum=1, value=0)
    new_idx = max(idx - 1, 0)
    return update_step_player(steps, new_idx)

def handle_slider_change(steps, val):
    return update_step_player(steps, int(val))


# Gradio GUI Construction
with gr.Blocks(title="AI Code Explainer") as demo:
    
    # Session States
    stored_trace_steps = gr.State([])
    current_step_index = gr.State(0)
    
    # Title Section
    gr.HTML("<div class='hero-title'><h1>🤖 AI Code Explainer</h1></div>")
    gr.HTML("<div class='hero-subtitle'>Paste code and visually step through execution line by line.</div>")
    
    with gr.Row():
        # Input column
        with gr.Column(scale=4, elem_classes=["glass-container"]):
            gr.Markdown("### 📝 Input Code & Parameters")
            
            hf_token_input = gr.Textbox(
                label="Hugging Face API Key",
                placeholder="Enter HF API Token (hf_...)",
                type="password",
                container=True
            )
            
            # Interactive Code Editor
            code_input_box = gr.Code(
                label="Source Code",
                lines=18,
                language="python"
            )

            # Preset examples buttons
            with gr.Row():
                gr.Markdown("**Quick Examples:**")
                for label, details in SAMPLE_CODES.items():
                    btn = gr.Button(label, variant="secondary", elem_classes=["secondary-btn"])
                    # Use a trick to pass parameters to the click event
                    btn.click(
                        fn=lambda d=details: gr.update(value=d[1]),
                        outputs=[code_input_box]
                    )
            
            with gr.Row():
                generate_btn = gr.Button("Generate Explanation ✨", variant="primary", elem_classes=["neon-btn"])
                clear_btn = gr.ClearButton([code_input_box], variant="stop")
                
        # Output column
        with gr.Column(scale=5):
            with gr.Column(elem_classes=["glass-container"]):
                gr.Markdown("### 📊 Analysis Outputs")
                
                with gr.Tabs() as tabs:
                    with gr.Tab("🔍 Overview & Analogy"):
                        overview_output = gr.Markdown(value="Enter code and click 'Generate Explanation' to begin.", elem_classes=["output-markdown"])
                        
                    with gr.Tab("📋 Line-by-Line Breakdown"):
                        lbl_output = gr.Markdown(value="Breakdown will appear here.", elem_classes=["output-markdown"])
                        
                    with gr.Tab("⚡ Complexity & Output"):
                        complexity_output = gr.Markdown(value="Complexity analysis will appear here.", elem_classes=["output-markdown"])
                
                # Bottom tools inside results box
                with gr.Row():
                    download_btn = gr.DownloadButton("Download Markdown Report 📂", variant="secondary", elem_classes=["secondary-btn"])
            
            # Execution Trace Player Box (Initially hidden)
            with gr.Column(visible=False, elem_classes=["glass-container"]) as trace_player_box:
                gr.Markdown("### 🔄 Interactive Execution Trace Player")
                gr.Markdown("Step through the execution of your code dynamically. The variable state updates per-step.")
                
                # Step display
                trace_step_details = gr.Markdown(value="", elem_classes=["trace-block"])
                
                # Trace player controls
                with gr.Row():
                    prev_step_btn = gr.Button("⏮️ Prev Step", variant="secondary", elem_classes=["secondary-btn"])
                    step_slider = gr.Slider(minimum=0, maximum=100, step=1, value=0, label="Step Slider", interactive=True)
                    next_step_btn = gr.Button("Next Step ⏭️", variant="secondary", elem_classes=["secondary-btn"])
                    
    # Dynamic Editor Highlighting logic when changing code input
    def on_code_change(code):
        detected = detect_language(code)
        mapped_lang = LANGUAGE_MAPPING.get(detected)
        return gr.update(language=mapped_lang)
    
    code_input_box.change(
        fn=on_code_change,
        inputs=[code_input_box],
        outputs=[code_input_box]
    )

    # Core Explainer Action
    generate_btn.click(
        fn=explain_code,
        inputs=[hf_token_input, code_input_box],
        outputs=[
            overview_output,
            lbl_output,
            complexity_output,
            stored_trace_steps,
            stored_trace_steps, # duplicate reference for index mapping
            current_step_index,
            trace_player_box,
            download_btn,
            trace_step_details,
            step_slider
        ]
    )
    
    # Trace Player Interactivity
    next_step_btn.click(
        fn=next_step_fn,
        inputs=[stored_trace_steps, current_step_index],
        outputs=[trace_step_details, current_step_index, step_slider]
    )
    
    prev_step_btn.click(
        fn=prev_step_fn,
        inputs=[stored_trace_steps, current_step_index],
        outputs=[trace_step_details, current_step_index, step_slider]
    )
    
    step_slider.change(
        fn=handle_slider_change,
        inputs=[stored_trace_steps, step_slider],
        outputs=[trace_step_details, current_step_index, step_slider]
    )

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", css=CUSTOM_CSS)
