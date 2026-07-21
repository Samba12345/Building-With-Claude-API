import os
from dotenv import load_dotenv
load_dotenv()
S=os.getenv("S")

import os
from anthropic import Anthropic

client = Anthropic(auth_token=S)

def add_user_message(messages, text):
    user_message = {"role": "user", "content": text}
    messages.append(user_message)

def add_assistant_message(messages, text):
    assistant_message = {"role": "assistant", "content": text}
    messages.append(assistant_message)

try:
    def chat(messages, system=None, stop_sequences=[]): #, temperature=1.0):
        params = {
                "model":"claude-haiku-4-5",
                "max_tokens":1000,
                "thinking":{"type": "disabled"},
                "system":[
                    {"type": "text", "text": "You are Claude Code, Anthropic's official CLI for Claude."}#,
                    #{"type": "text", "text": "You are a patient math tutor. Do not directly answer a student's questions. Guide them to a solution step by step."}
                    ],
                "stop_sequences":stop_sequences,
                "messages":messages #,

                #"temperature":temperature
                #temperature not supported in sonnet-5
                }

        if system:
            system_message = {"type": "text", "text": system}
            params["system"].append(system_message);

        message = client.messages.create(**params)
        return message.content[0].text

    #############################
    ## actual code starts here ##
    #############################

    import json
    def generate_dataset():
        prompt = """
        Generate a evaluation dataset for a prompt evaluation. The dataset will be used to evaluate prompts
        that generate Python, JSON, or Regex specifically for AWS-related tasks. Generate an array of JSON objects,
        each representing task that requires Python, JSON, or a Regex to complete.

        Example output:
            ```json
            [
                {
                    "task": "Description of task",
                    "format": "json" or "python" or "regex",
                    "solution_criteria": "Key criteria for evaluating the solution"
                },
                ...additional
            ]
            ```

            * Focus on tasks that can be solved by writing a single Python function, a single JSON object, or a regular expression.
            * Focus on tasks that do not require writing much code

            Please generate 3 objects.
            """

        messages = []

        add_user_message(messages, prompt)
        add_assistant_message(messages, "```json")

        text = chat(messages, stop_sequences=["```"])
        return json.loads(text)

    #dataset = generate_dataset()
    #with open("dataset.json", "w") as f:
     #   json.dump(dataset, f, indent=2)

    def run_prompt(test_case):
        """Merges the prompt and test case input, then returns the results"""

        prompt = f"""
        Please solve the following task:

        {test_case["task"]}

        * Respond only with Python, JSON, or a plain Regex
        * Do not add any comments or commentary or explanation
        """
        messages = []
        add_user_message(messages, prompt)

        ########
        # This assistant message prefilling is not supported since Claude Opus 4.6, and Claude Sonnet 4.6
        add_assistant_message(messages, "```code")
        ########

        output = chat(messages, stop_sequences=["```"])
        return output

    def grade_by_model(test_case, output):
        eval_prompt = f"""
            You are an expert AWS code reviewer. Your task is to evaluate the following AI-generated solution.

            Original Task:
                <task>
                {test_case["task"]}
                </task>

            Solution to Evaluate:
                <solution>
                {output}
                </solution>

            Criteria you should use to evaluate the solution:
                <criteria>
                {test_case["solution_criteria"]}
                </criteria>

            Output Format
                Provide your evaluation as a structured JSON object with the following fields, in this specific order:
                    - "strengths": An array of 1-3 key strengths
                    - "weaknesses": An array of 1-3 key areas for improvement
                    - "reasoning": A concise explanation of your overall assessment
                    - "score": A number between 1-10

                Respond with JSON. Keep your response concise and direct.
                Example response shape:
                    {{
                        "strengths": string[],
                        "weaknesses": string[],
                        "reasoning": string,
                        "score": number
                    }}
            """
        messages = []
        add_user_message(messages, eval_prompt)
        add_assistant_message(messages, "```json")
        eval_text = chat(messages, stop_sequences=["```"])
        return json.loads(eval_text)

    import re
    import ast

    def validate_json(text):
        try:
            json.loads(text.strip())
            return 10
        except json.JSONDecodeError:
            return 0


    def validate_python(text):
        try:
            ast.parse(text.strip())
            return 10
        except SyntaxError:
            return 0

    def validate_regex(text):
        try:
            re.compile(text.strip())
            return 10
        except re.error:
            return 0

    def grade_syntax(response, test_case):
        format = test_case["format"]
        if format == "json":
            return validate_json(response)
        elif format == "python":
            return validate_python(response)
        else:
            return validate_regex(response)

    def run_test_case(test_case):
        """Calls run_prompt, then grades the result"""
        output = run_prompt(test_case)

        model_grade = grade_by_model(test_case, output)
        model_score = model_grade["score"]
        reasoning = model_grade["reasoning"]

        syntax_score = grade_syntax(output, test_case)

        score = (model_score + syntax_score) / 2

        return {
                "output": output,
                "test_case": test_case,
                "score": score,
                "reasoning": reasoning
                }

    from statistics import mean

    def run_eval(dataset):
        """Loads the dataset and calls run_test_case with each case"""
        results = []
        for test_case in dataset:
            result = run_test_case(test_case)
            results.append(result)

        #print(results)
        average_score = mean([result["score"] for result in results])
        print(f"Average score: {average_score}")

        return results

    with open("dataset.json", "r") as f:
        dataset = json.load(f)

    results = run_eval(dataset)
    print(json.dumps(results, indent=2))

except Exception as e:
    print(f"Execution Error: {e}")
