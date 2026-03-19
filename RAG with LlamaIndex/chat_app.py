# import os
# from urllib import response
# import gradio as gr
# import asyncio # חשוב להרצת ה-Workflow האסינכרוני
# import cohere
# import json
# from dotenv import load_dotenv
# from pinecone import Pinecone
# from llama_index.core import VectorStoreIndex, get_response_synthesizer
# from llama_index.vector_stores.pinecone import PineconeVectorStore
# from llama_index.embeddings.cohere import CohereEmbedding
# from llama_index.llms.cohere import Cohere
# # from llama_index.postprocessor.cohere_rerank import CohereRerank
# from llama_index.core.workflow import (
#     Event, Workflow, step, StartEvent, StopEvent, Context
# )
# from typing import List, Optional
# from llama_index.core.schema import NodeWithScore
# from llama_index.core.retrievers import VectorIndexRetriever
# from llama_index.core import PromptTemplate
# from pydantic import BaseModel, Field
# from llama_index.core.program import LLMTextCompletionProgram


# # --- הגדרות נטפרי ---
# cert_path = r"C:\ProgramData\NetFree\CA\netfree-ca-bundle-curl.crt"
# os.environ["SSL_CERT_FILE"] = cert_path
# os.environ["REQUESTS_CA_BUNDLE"] = cert_path

# load_dotenv()

# # --- אתחול לקוח Cohere ישיר (למניעת שגיאת dict) ---
# co = cohere.ClientV2(os.environ["COHERE_API_KEY"])

# # --- שלב ג': הגדרת סכמות הנתונים (Schemas) ---

# class Decision(BaseModel):
#     title: str = Field(description="נושא ההחלטה הטכנית")
#     choice: str = Field(description="הבחירה הטכנית שהתקבלה")
#     reason: str = Field(description="הנימוק לבחירה")
#     observed_at: str = Field(description="תאריך התיעוד (YYYY-MM-DD)")

# class UIRule(BaseModel):
#     feature: str = Field(description="הרכיב או התכונה בממשק (למשל: Buttons, Forms)")
#     rule_desc: str = Field(description="תיאור הכלל או ההנחיה")
#     is_rtl_required: bool = Field(description="האם נדרשת תמיכת RTL (True/False)")

# class ProjectWarning(BaseModel):
#     area: str = Field(description="האזור בפרויקט (למשל: Auth, DB, UI)")
#     message: str = Field(description="תוכן האזהרה או הסיכון")
#     severity: str = Field(description="רמת חומרה: low, medium, high")

# class ProjectKnowledge(BaseModel):
#     """האובייקט הראשי שמכיל את כל המידע המובנה של הפרויקט"""
#     decisions: List[Decision]
#     ui_rules: List[UIRule]
#     warnings: List[ProjectWarning]

# class ValidationEvent(Event):
#     query: str

# class RetrievalEvent(Event):
#     nodes: List[NodeWithScore]
#     query: str

# class RetryRetrievalEvent(Event):
#     query: str
  
# # 1. טעינת האינדקס והגדרת המודלים
# print("🔄 Loading index and models...")
# embed_model = CohereEmbedding(api_key=os.environ["COHERE_API_KEY"], model_name="embed-multilingual-v3.0")
# # אפשרות מומלצת - המודל העדכני
# # llm = Cohere(api_key=os.environ["COHERE_API_KEY"], model="command-r-08-2024",is_chat_model=True)
# llm = Cohere(api_key=os.environ["COHERE_API_KEY"], model="command-r-08-2024")

# pc = Pinecone(api_key=os.environ["PINECONE_API_KEY"])
# pinecone_index = pc.Index("helpdesk-index") 
# vector_store = PineconeVectorStore(pinecone_index=pinecone_index)

# # טעינת האינדקס ישירות מהענן
# index = VectorStoreIndex.from_vector_store(vector_store, embed_model=embed_model)

# # 2. מימוש לפי שלבי הפרויקט:
# # א. Retriever - מציאת ה-Nodes המתאימים
# retriever = VectorIndexRetriever(index=index, similarity_top_k=5)
# # הגדרת הפרומפט בעברית
# hebrew_prompt_str = (
#     "הקשר מהמסמכים:\n"
#     "---------------------\n"
#     "{context_str}\n"
#     "---------------------\n"
#     "בהתבסס על ההקשר לעיל והיסטוריית השיחה, ענה על השאלה הבאה בעברית בלבד.\n"
#     "אם המידע אינו מופיע במסמכים, ציין שאינך יודע את התשובה - אל תמציא מידע.\n"
#     "שאלה: {query_str}\n"
#     "תשובה בעברית:"
# )
# hebrew_prompt = PromptTemplate(hebrew_prompt_str)
# # ב. Response Synthesizer - ניסוח התשובה על ידי ה-LLM
# response_synthesizer = get_response_synthesizer(llm=llm, response_mode="simple_summarize",text_qa_template=hebrew_prompt) # כאן אנחנו מזריקים את ההוראה לעברית)

# # # הגדרת ה-Postprocessor לפי דרישות הפרויקט
# # reranker = CohereRerank(
# #     api_key=os.environ["COHERE_API_KEY"],
# #     model="rerank-multilingual-v3.0", # מודל ייעודי שתומך מצוין בעברית
# #     top_n=2, # נשמור על ה-2 הכי טובים לדיוק מקסימלי
# #     base_url="https://api.cohere.com/v1/rerank"
# # )
# async def extract_structured_data(llm, file_paths: List[str]):
#     print("🪄 מחלץ נתונים מובנים מהמסמכים (Chat Mode)...")
    
#     all_text = ""
#     for path in file_paths:
#         with open(path, "r", encoding="utf-8") as f:
#             all_text += f.read() + "\n\n"

#     # במקום Program מורכב, נבקש מה-LLM תשובת JSON ישירה
#     prompt = (
#         "אתה מומחה לחילוץ נתונים. חלץ מהטקסט הבא נתונים בפורמט JSON בלבד לפי המבנה הבא:\n"
#         "decisions: [{title, choice, reason, observed_at}]\n"
#         "ui_rules: [{feature, rule_desc, is_rtl_required}]\n"
#         "warnings: [{area, message, severity}]\n\n"
#         f"טקסט:\n{all_text}"
#     )
    
#     # שימוש ב-achat (ה-API החדש) במקום ב-program
#     response = await llm.achat([{"role": "user", "content": prompt}])
    
#     # חילוץ בטוח של ה-JSON
#     if isinstance(response, dict):
#         raw_json = response.get('content', '').strip()
#     elif hasattr(response, 'message'):
#         raw_json = str(response.message.content).strip()
#     else:
#         raw_json = str(response).strip()
    
#     # ניקוי גרשיים של Markdown אם יש
#     if "```json" in raw_json:
#         raw_json = raw_json.split("```json")[1].split("```")[0].strip()

#     with open("project_knowledge.json", "w", encoding="utf-8") as f:
#         f.write(raw_json)
    
#     print("✅ חילוץ הושלם!")

# class RouteEvent(Event):
#     direction: str  # "structured" או "semantic"
#     query: str

# class RAGWorkflow(Workflow):
    
#     @step
#     async def validate_input(self, ctx: Context, ev: StartEvent) -> ValidationEvent | StopEvent:
#         query = ev.get("query")
#         if not query or len(query.strip()) < 3:
#             return StopEvent(result="השאלה קצרה מדי, אנא פרט יותר.")
            
#         try:
#             history = await ctx.store.get("history")
#         except Exception:
#             await ctx.store.set("history", [])
            
#         return ValidationEvent(query=query)

#     @step
#     async def router(self, ev: ValidationEvent) -> RouteEvent:
#         prompt = (
#             f"נתח את השאלה: '{ev.query}'\n"
#             "אם השאלה דורשת רשימה של החלטות, חוקי UI, אזהרות או נתונים מובנים מהמסמכים, ענה 'structured'.\n"
#             "אם השאלה היא שאלה כללית שדורשת חיפוש בטקסט, ענה 'semantic'.\n"
#             "תשובה במילה אחת בלבד (structured/semantic):"
#         )
        
#         # קבלת התשובה הגולמית
#         response = await llm.achat([{"role": "user", "content": prompt}])
        
#         # חילוץ בטוח ללא שימוש ב-str() על האובייקט כולו
#         if isinstance(response, dict):
#             direction = response.get('content', '').strip().lower()
#         elif hasattr(response, 'message'):
#             direction = str(response.message.content).strip().lower()
#         else:
#             # חילוץ ידני במקרה שזה אובייקט מסוג אחר
#             try:
#                 direction = response.content.strip().lower()
#             except:
#                 direction = "semantic" # ברירת מחדל בטוחה
        
#         # ניקוי שאריות של המודל (לפעמים הוא מוסיף נקודה בסוף)
#         if "structured" in direction:
#             direction = "structured"
#         else:
#             direction = "semantic"
            
#         print(f"🛣️ Routing decision: {direction}")
#         return RouteEvent(direction=direction, query=ev.query)

#     @step
#     async def structured_retrieval(self, ctx: Context, ev: RouteEvent) -> RetrievalEvent | StopEvent:
#         # אם הנתב בחר סמנטי - שלב זה פשוט מעביר את האירוע הלאה ל-retrieve
#         if ev.direction == "semantic":
#             return RetrievalEvent(nodes=[], query=ev.query) # רשימה ריקה תאותת ל-retrieve לעבוד

#         try:
#             with open("project_knowledge.json", "r", encoding="utf-8") as f:
#                 data = json.load(f)
            
#             context_json = json.dumps(data, ensure_ascii=False, indent=2)
#             prompt = (
#                 f"השתמש בנתונים המובנים הבאים כדי לענות על השאלה בעברית.\n"
#                 f"נתונים:\n{context_json}\n\nשאלה: {ev.query}"
#             )
#             response = await llm.achat([{"role": "user", "content": prompt}])
#             if isinstance(response, dict):
#                 answer = response.get('content', '')
#             elif hasattr(response, 'message'):
#                 answer = str(response.message.content)
#             else:
#                 answer = str(response)
#             return StopEvent(result=f"\u200f{answer}")
            
#         except FileNotFoundError:
#             print("⚠️ project_knowledge.json missing - falling back to semantic")
#             return RetrievalEvent(nodes=[], query=ev.query)

#     @step
#     async def retrieve(self, ev: RetrievalEvent) -> RetrievalEvent | StopEvent:
#         # אם השלב הקודם (structured) כבר מצא תשובה, הוא החזיר StopEvent והגענו לכאן רק אם Nodes ריקים
#         if ev.nodes: # אם כבר יש נתונים (לא אמור לקרות במבנה הזה, אבל לביטחון)
#             return ev

#         nodes = retriever.retrieve(ev.query)
#         if not nodes:
#             return StopEvent(result="לא נמצא מידע רלוונטי במסמכים.")
#         return RetrievalEvent(nodes=nodes, query=ev.query)

#     @step
#     async def process_and_synthesize(self, ctx: Context, ev: RetrievalEvent) -> StopEvent:
#         print(f"🔍 מעבד {len(ev.nodes)} קטעי מידע...")
#         context_text = "\n\n".join([n.node.get_content() for n in ev.nodes]) if ev.nodes else ""
        
#         try:
#             history = await ctx.store.get("history")
#             if history is None: history = []
#         except:
#             history = []
        
#         history_context = "\n".join([f"משתמש: {h['q']}\nבוט: {h['a']}" for h in history[-2:]])
#         final_chat_prompt = (
#             f"אתה עוזר חכם המבוסס על מסמכי פרויקט. ענה בעברית בלבד.\n"
#             f"הקשר:\n{context_text}\n\nהיסטוריה:\n{history_context}\n\nשאלה: {ev.query}"
#         )

#         try:
#             print("🚀 שולח שאילתה סופית ל-Chat API...")
#             response = await llm.achat([{"role": "user", "content": final_chat_prompt}])
            
#             # חילוץ בטוח למניעת שגיאת dict
#             if isinstance(response, dict):
#                 final_answer = response.get('content', '')
#             elif hasattr(response, 'message'):
#                 final_answer = str(response.message.content)
#             else:
#                 final_answer = str(response)
                
#             # עדכון היסטוריה
#             history.append({"q": ev.query, "a": final_answer})
#             await ctx.store.set("history", history)
            
#             return StopEvent(result=f"\u200f{final_answer}")

#         except Exception as e:
#             print(f"❌ שגיאה סופית ב-API: {e}")
#             return StopEvent(result=f"מצטער, חלה שגיאה: {e}")
        
# async def chat_interface(question, history):
#     try:
#         # יצירת ה-Workflow
#         w = RAGWorkflow(timeout=30)
        
#         # הרצת ה-Workflow - חובה להשתמש ב-await כאן!
#         result = await w.run(query=question)
        
#         # החזרת התוצאה כטקסט
#         return str(result)
        
#     except Exception as e:
#         print(f"Detailed Error: {e}") # זה יעזור לך לראות בטרמינל מה קרה
#         return f"❌ Error: {e}"
# # 3. יצירת ממשק Gradio
# # --- הגדרת עיצוב RTL (יישור לימין) ---
# custom_css = """
# .message-wrap { direction: rtl !important; text-align: right !important; }
# .message-row { flex-direction: row-reverse !important; }
# textarea { direction: rtl !important; text-align: right !important; }
# #component-0 { direction: rtl !important; }
# """

# # 3. יצירת ממשק Gradio עם תמיכה ב-RTL
# # --- הגדרת עיצוב RTL (יישור לימין) ---
# custom_css = """
# /* יישור כללי של מעטפת ההודעות */
# .message-wrap { 
#     direction: rtl !important; 
#     text-align: right !important; 
# }

# /* סידור רשימות (נקודות) שיופיעו בימין */
# .message-wrap ul, .message-wrap ol {
#     direction: rtl !important;
#     text-align: right !important;
#     padding-right: 1.5em !important;
#     padding-left: 0 !important;
#     list-style-position: inside !important;
# }

# /* יישור כל פסקה בנפרד */
# .message-wrap p {
#     direction: rtl !important;
#     text-align: right !important;
# }

# /* יישור תיבת הקלט של המשתמש */
# textarea { 
#     direction: rtl !important; 
#     text-align: right !important; 
# }

# /* סידור כיווניות הבועות בצ'אט */
# .message-row { 
#     flex-direction: row-reverse !important; 
# }
# """

# # 3. יצירת הממשק באמצעות Blocks כדי לתמוך ב-CSS
# with gr.Blocks(css=custom_css) as demo:
#     gr.Markdown("<h1 style='text-align: center;'>AI Helpdesk Chatbot</h1>")
#     gr.Markdown("<p style='text-align: center;'>שאל שאלות על בסיס מסמכי ה-Spec וה-Plan של הפרויקט</p>")
    
#     gr.ChatInterface(
#         fn=chat_interface,
#         textbox=gr.Textbox(
#             placeholder="הקלד את שאלתך כאן...", 
#             container=False, 
#             scale=7
#         ),
#         examples=["מה התוכנית לביצוע?", "אילו כלים טכנולוגיים בשימוש?"],
#     )

# if __name__ == "__main__":
#    # רשימת הקבצים שלך
#     files = [".cursor/spec.md", ".windsurf/plan.md"]
#     if not all(os.path.exists(f) for f in files):
#         print("❌ שגיאה: וודא שקבצי ה-md נמצאים בתיקייה!")
#     else:
#         # 2. חילוץ נתונים (רק אם הקובץ לא קיים)
#         if not os.path.exists("project_knowledge.json"):
#             # יצירת לולאת אירועים חדשה והרצת החילוץ בתוכה
#             loop = asyncio.new_event_loop()
#             asyncio.set_event_loop(loop)
#             loop.run_until_complete(extract_structured_data(llm, files))
        
#         print("✅ הנתונים מוכנים.")
#         print("🚀 Gradio interface starting on http://127.0.0.1:7860")
        
#         # 3. הפעלת הממשק
#         # הערה: בגרסאות חדשות של Gradio, לעיתים עדיף להריץ launch בלי asyncio.run מעליו
#         demo.launch()

import os
import gradio as gr
import asyncio
import json
import cohere
from dotenv import load_dotenv
from pinecone import Pinecone
from llama_index.core import VectorStoreIndex
from llama_index.vector_stores.pinecone import PineconeVectorStore
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.core.workflow import (
    Event, Workflow, step, StartEvent, StopEvent, Context
)
from typing import List
from llama_index.core.schema import NodeWithScore
from llama_index.core.retrievers import VectorIndexRetriever

# --- הגדרות נטפרי ---
cert_path = r"C:\ProgramData\NetFree\CA\netfree-ca-bundle-curl.crt"
os.environ["SSL_CERT_FILE"] = cert_path
os.environ["REQUESTS_CA_BUNDLE"] = cert_path

load_dotenv()

# --- אתחול לקוח Cohere ישיר (למניעת שגיאת dict) ---
co = cohere.ClientV2(os.environ["COHERE_API_KEY"])

# --- הגדרות מודלים ואינדקס ---
print("🔄 Loading index and models...")
embed_model = CohereEmbedding(api_key=os.environ["COHERE_API_KEY"], model_name="embed-multilingual-v3.0")

pc = Pinecone(api_key=os.environ["PINECONE_API_KEY"])
pinecone_index = pc.Index("helpdesk-index") 
vector_store = PineconeVectorStore(pinecone_index=pinecone_index)
index = VectorStoreIndex.from_vector_store(vector_store, embed_model=embed_model)
retriever = VectorIndexRetriever(index=index, similarity_top_k=5)

# --- פונקציות עזר ---
async def safe_cohere_chat(prompt: str) -> str:
    """קריאה ישירה ל-Cohere שעוקפת את הבאג של LlamaIndex"""
    try:
        response = co.chat(
            model="command-r-08-2024",
            messages=[{"role": "user", "content": prompt}]
        )
        return response.message.content[0].text
    except Exception as e:
        print(f"❌ API Error: {e}")
        return "שגיאה בתקשורת עם השרת."

# --- אירועי Workflow ---
class ValidationEvent(Event):
    query: str

class RouteEvent(Event):
    direction: str 
    query: str

class RetrievalEvent(Event):
    nodes: List[NodeWithScore]
    query: str

# --- מימוש ה-Workflow ---
class RAGWorkflow(Workflow):
    
    @step
    async def validate_input(self, ctx: Context, ev: StartEvent) -> ValidationEvent | StopEvent:
        query = ev.get("query")
        if not query or len(query.strip()) < 2:
            return StopEvent(result="השאלה קצרה מדי.")
        
        # תיקון השגיאה: שימוש ב-get עם ברירת מחדל במקום ב-get_all
        history = await ctx.store.get("history", default=[])
        if history is None:
            await ctx.store.set("history", [])
            
        return ValidationEvent(query=query)
    
    @step
    async def router(self, ev: ValidationEvent) -> RouteEvent:
        prompt = (
            f"Analyze query: '{ev.query}'. \n"
            "If it asks for lists, rules, decisions, or structured data, respond ONLY with 'structured'.\n"
            "Otherwise, respond ONLY with 'semantic'."
        )
        res = await safe_cohere_chat(prompt)
        direction = "structured" if "structured" in res.lower() else "semantic"
        print(f"🛣️ Routing: {direction}")
        return RouteEvent(direction=direction, query=ev.query)

    @step
    async def structured_retrieval(self, ctx: Context, ev: RouteEvent) -> RetrievalEvent | StopEvent:
        if ev.direction == "semantic":
            return RetrievalEvent(nodes=[], query=ev.query)

        try:
            with open("project_knowledge.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            prompt = f"ענה בעברית על בסיס ה-JSON:\n{json.dumps(data)}\n\nשאלה: {ev.query}"
            answer = await safe_cohere_chat(prompt)
            return StopEvent(result=f"\u200f{answer}")
        except:
            return RetrievalEvent(nodes=[], query=ev.query)

    @step
    async def retrieve(self, ev: RetrievalEvent) -> RetrievalEvent | StopEvent:
        if ev.nodes: return ev

        # ביצוע השליפה מ-Pinecone
        nodes = retriever.retrieve(ev.query)

        # --- הגנה: בדיקת רלוונטיות ---
        if not nodes:
            return StopEvent(result="מצטער, לא מצאתי מידע רלוונטי במסמכי הפרויקט.")
        
        # בדיקת ה-Score של התוצאה הראשונה (הכי חזקה)
        top_score = nodes[0].score if nodes[0].score else 0
        print(f"📊 Top Similarity Score: {top_score}")

        # אם הציון נמוך מדי, זו שאלה "מחוץ לתחום"
        if top_score < 0.4:  # ניתן לכוונן את המספר הזה (0.3-0.5)
            return StopEvent(result="השאלה שלך אינה קשורה לתוכן הפרויקט. אנא שאל על ה-Spec או ה-Plan.")
        return RetrievalEvent(nodes=nodes, query=ev.query)

    @step
    async def process_and_synthesize(self, ctx: Context, ev: RetrievalEvent) -> StopEvent:
        context_text = "\n\n".join([n.node.get_content() for n in ev.nodes])
      # שליפה בטוחה עם ברירת מחדל
        history = await ctx.store.get("history", default=[])
        history_str = "\n".join([f"Q: {h['q']} A: {h['a']}" for h in history[-2:]])
        
        # פרומפט "סגור" (Strict Prompting)
        prompt = (
            f"אתה עוזר טכני המבוסס אך ורק על מסמכי הפרויקט המצורפים.\n"
            f"הנחיות קשיחות:\n"
            f"1. ענה בעברית בלבד.\n"
            f"2. השתמש אך ורק במידע המופיע תחת 'הקשר מהמסמכים'.\n"
            f"3. אם השאלה אינה קשורה לפרויקט, או שהתשובה לא נמצאת במסמכים, ענה בדיוק כך: 'מצטער, אין לי מידע על כך במסמכי הפרויקט.'\n"
            f"4. אל תשתמש בידע כללי מהעולם (כמו משמעות צבעים, היסטוריה או טבע).\n\n"
            f"הקשר מהמסמכים:\n{context_text}\n\n"
            f"היסטוריה:\n{history_str}\n\n"
            f"שאלה: {ev.query}\n"
            f"תשובה:"
        )
        final_answer = await safe_cohere_chat(prompt)
        
        history.append({"q": ev.query, "a": final_answer})
        await ctx.store.set("history", history)
        return StopEvent(result=f"\u200f{final_answer}")

# --- ממשק Gradio ---
async def chat_interface(question, history):
    try:
        w = RAGWorkflow(timeout=60)
        result = await w.run(query=question)
        return str(result)
    except Exception as e:
        return f"❌ Error: {e}"

custom_css = """
.message-wrap { direction: rtl !important; text-align: right !important; }
.message-row { flex-direction: row-reverse !important; }
textarea { direction: rtl !important; text-align: right !important; }
"""

with gr.Blocks(css=custom_css) as demo:
    gr.Markdown("<h1 style='text-align: center;'>AI Helpdesk Chatbot</h1>")
    gr.ChatInterface(fn=chat_interface)

if __name__ == "__main__":
    print("🚀 Starting Gradio...")
    demo.launch()
