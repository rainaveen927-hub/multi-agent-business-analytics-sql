from core.database import get_schema_context, test_connection

if __name__ == "__main__":
    try:
        print("Connection successful")
        print(test_connection())
        print("\nSchema:\n")
        print(get_schema_context())
    except Exception as exc:
        print("Connection failed")
        print(type(exc).__name__, exc)
