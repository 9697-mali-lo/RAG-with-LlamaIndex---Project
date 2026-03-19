import os
import asyncio
from dotenv import load_dotenv
from llama_index.llms.cohere import Cohere

load_dotenv()

async def debug_cohere():
    # 1. הגדרת המודל בדיוק כמו בקוד שלך
    llm = Cohere(api_key=os.environ["COHERE_API_KEY"], model="command-r-08-2024")
    
    print("--- תחילת בדיקה ---")
    try:
        # 2. שליחת שאילתה פשוטה
        response = await llm.achat([{"role": "user", "content": "Hello, respond with one word."}])
        
        # 3. בדיקת סוג האובייקט (כאן נדע אם זה dict)
        print(f"1. Response Type: {type(response)}")
        print(f"2. Raw Response: {response}")
        
        # 4. ניסיון גישה לשדה הבעייתי - כאן נראה אם זה קורס
        try:
            print(f"3. Accessing additional_kwargs...")
            kwargs = response.additional_kwargs
            print(f"   Success! kwargs: {kwargs}")
        except AttributeError as e:
            print(f"   ❌ Caught Expected Error: {e}")
            print("   המסקנה: Cohere מחזיר dict ולכן LlamaIndex קורסת כשהיא מחפשת אובייקט.")

        # 5. איך לחלץ טקסט בבטחה
        if isinstance(response, dict):
            text = response.get('content', 'No content')
        else:
            text = response.message.content
        print(f"4. Safe extracted text: {text}")

    except Exception as e:
        print(f"❌ General Error during test: {e}")

if __name__ == "__main__":
    asyncio.run(debug_cohere())
    