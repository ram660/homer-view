
try:
    from services.product_comparison_service import product_comparison_service
    print("✅ Import successful")
except SyntaxError as e:
    print(f"❌ SyntaxError: {e}")
    print(f"File: {e.filename}, Line: {e.lineno}, Offset: {e.offset}")
    print(f"Text: {e.text}")
except Exception as e:
    print(f"❌ Other Error: {e}")
