from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MODELS=ROOT/"models"
checks=[
("Intent classifier",MODELS/"flood_disaster_intent_classifier.pkl"),
("Intent metadata",MODELS/"flood_disaster_intent_metadata.json"),
("Flood safety knowledge base",MODELS/"flood_safety_knowledge_base.json"),
("RAG documents",MODELS/"flood_rag_documents.json"),
("Serialized RAG retriever",MODELS/"flood_rag_retriever.pkl"),
("Supported languages",MODELS/"supported_languages.json"),
]
print("Mekhala Chatbot Backend Check")
print("="*40)
for label,path in checks:
    print(f"{label}: {'OK' if path.exists() else 'not found - fallback available'}")
for pkg in ("sklearn","joblib","deep_translator","langdetect"):
    try:
        __import__(pkg)
        print(f"{pkg}: OK")
    except Exception:
        print(f"{pkg}: not installed")
