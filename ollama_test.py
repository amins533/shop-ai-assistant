import ollama

response = ollama.chat(
    model="llama3.2:3b",
    messages=[
        {
            "role": "user",
            "content": "Was ist eine REST API? Erkläre es kurz."
        }
    ]
)

print(response["message"]["content"])