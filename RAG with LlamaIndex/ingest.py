from operator import index
import os
import ssl
import certifi
from networkx import nodes
from dotenv import load_dotenv
from pinecone import Pinecone
from llama_index.core import SimpleDirectoryReader, StorageContext, VectorStoreIndex
from llama_index.core.node_parser import MarkdownNodeParser
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.vector_stores.pinecone import PineconeVectorStore

# --- 1. הגדרות אבטחה קשיחות עבור נטפרי ---
cert_path = r"C:\ProgramData\NetFree\CA\netfree-ca-bundle-curl.crt"
# הגדרת משתני סביבה (כבר עשית, נוודא שוב)
os.environ["SSL_CERT_FILE"] = cert_path
os.environ["REQUESTS_CA_BUNDLE"] = cert_path

# הוספת התעודה למאגר של certifi (זה מה ש-Pinecone ו-Cohere מחפשים)
try:
    with open(cert_path, "r") as f:
        cert_data = f.read()
    with open(certifi.where(), "a") as f:
        f.write("\n" + cert_data)
    print("🛡️ NetFree Certificate added to certifi store.")
except Exception as e:
    print(f"⚠️ Could not append to certifi (might need admin): {e}")

# ביטול אימות SSL גלובלי (רק אם הצעד הקודם לא עוזר - פתרון חירום)
# ssl._create_default_https_context = ssl._create_unverified_context



load_dotenv()

def start_ingestion():
    print("🚀 Starting the RAG ingestion process...")

    # הגדרת נתיבים מלאים לקבצים הספציפיים
    base_path = os.getcwd()
    file_paths = [
        os.path.join(base_path, ".cursor", "spec.md"),
        os.path.join(base_path, ".windsurf", "plan.md")
    ]
    
    # סינון קבצים שקיימים באמת
    existing_files = [f for f in file_paths if os.path.exists(f)]
    
    if not existing_files:
        print("❌ Could not find spec.md or plan.md!")
        print(f"Checked in: {file_paths}")
        return

    print(f"📖 Reading files: {[os.path.basename(f) for f in existing_files]}")

    # טעינה ישירה של הקבצים
    try:
        reader = SimpleDirectoryReader(input_files=existing_files)
        documents = reader.load_data()
        print(f"✅ Successfully loaded {len(documents)} documents.")

        # --- 2. חיתוך הטקסט ---
        parser = MarkdownNodeParser()
        nodes = parser.get_nodes_from_documents(documents)
        print(f"✅ Created {len(nodes)} information nodes.")

        # ג. התממשקות ל-Cohere (Embedding)
        embed_model = CohereEmbedding(
        api_key=os.environ["COHERE_API_KEY"],
        model_name="embed-multilingual-v3.0"
        )
# PINCOME
        # ד. חיבור ל-Pinecone
        pc = Pinecone(api_key=os.environ["PINECONE_API_KEY"])
        pinecone_index = pc.Index("helpdesk-index") 

        vector_store = PineconeVectorStore(pinecone_index=pinecone_index)
        storage_context = StorageContext.from_defaults(vector_store=vector_store)

        # ה. העלאה סופית
        print("🧠 Embedding and uploading to Pinecone...")
        index = VectorStoreIndex(nodes, storage_context=storage_context, embed_model=embed_model)
    # LOCAL
        # # ד. יצירת אינדקס ושמירה מקומית (עוקף את חסימת Pinecone בנטפרי)
        # print("💾 Saving vectors to local storage folder...")
        # # יצירת האינדקס בזיכרון המחשב
        # index = VectorStoreIndex(nodes, embed_model=embed_model)

        # # שמירה פיזית של האינדקס לתיקייה בפרויקט
        # index.storage_context.persist(persist_dir="./storage")
        # print("✨ SUCCESS! Information is now in the cloud.")
        
        if nodes:
            print("\n--- Content Preview ---")
            print(nodes[0].get_content()[:200] + "...")
        
        return nodes

    except Exception as e:
        print(f"❌ An error occurred: {e}")
        return None

if __name__ == "__main__":
    start_ingestion()