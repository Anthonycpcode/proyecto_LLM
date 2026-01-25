from ollama import chat


def main():
    print("Iniciando chat con DeepSeek-R1...")
    try:
        response = chat(
            model="deepseek-r1:7b", messages=[{"role": "user", "content": "Hello!"}]
        )
        print("\nRespuesta del modelo:")
        print(response["message"]["content"])
    except Exception as e:
        print(f"Ocurrió un error: {e}")


if __name__ == "__main__":
    main()
