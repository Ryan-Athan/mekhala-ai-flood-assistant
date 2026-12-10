from __future__ import annotations
import json, math, re
from functools import lru_cache
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODELS_DIR = PROJECT_ROOT / "models"
DOCUMENT_FILES = [MODELS_DIR/"flood_rag_documents.json", MODELS_DIR/"flood_safety_knowledge_base.json", MODELS_DIR/"disaster_answer_kb.json"]

def _flatten_strings(value: Any, prefix: str="") -> list[dict[str,str]]:
    docs=[]
    if isinstance(value,str):
        t=value.strip()
        if len(t)>=25: docs.append({"source":prefix or "knowledge","text":t})
    elif isinstance(value,list):
        for i,item in enumerate(value): docs.extend(_flatten_strings(item,f"{prefix}[{i}]" if prefix else str(i)))
    elif isinstance(value,dict):
        fields=[str(value[k]).strip() for k in ("answer","content","text","response","guidance","description") if isinstance(value.get(k),str)]
        if fields:
            joined=" ".join(x for x in fields if x)
            if len(joined)>=25: docs.append({"source":str(value.get("title") or value.get("intent") or value.get("topic") or prefix or "knowledge"),"text":joined})
        for k,item in value.items():
            if k not in {"answer","content","text","response","guidance","description"}:
                docs.extend(_flatten_strings(item,f"{prefix}.{k}" if prefix else str(k)))
    return docs

@lru_cache(maxsize=1)
def load_documents():
    docs=[]; seen=set()
    for path in DOCUMENT_FILES:
        if not path.exists(): continue
        try:
            payload=json.loads(path.read_text(encoding="utf-8"))
            for item in _flatten_strings(payload,path.name):
                t=" ".join(item["text"].split()); key=t.casefold()
                if t and key not in seen:
                    seen.add(key); docs.append({"source":item["source"],"text":t})
        except Exception:
            pass
    return docs

def _tokens(text):
    return {x for x in re.findall(r"[A-Za-z0-9\u1000-\u109F]+",(text or "").lower()) if len(x)>2}

def _overlap(query, doc):
    q=_tokens(query); d=_tokens(doc)
    if not q or not d: return 0.0
    return len(q & d)/math.sqrt(len(q)*len(d))

def retrieve_flood_knowledge(query: str, top_k: int=3):
    docs=load_documents()
    if not docs: return []
    top_k=max(1,min(5,int(top_k)))
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity
        texts=[d["text"] for d in docs]
        matrix=TfidfVectorizer(stop_words="english",ngram_range=(1,2)).fit_transform(texts+[query])
        scores=cosine_similarity(matrix[-1],matrix[:-1])[0]
        order=scores.argsort()[::-1][:top_k]
        return [{"source":docs[int(i)]["source"],"text":docs[int(i)]["text"],"score":round(float(scores[int(i)]),4)} for i in order if float(scores[int(i)])>0.02]
    except Exception:
        scored=[{"source":d["source"],"text":d["text"],"score":_overlap(query,d["text"])} for d in docs]
        scored.sort(key=lambda x:x["score"],reverse=True)
        return [x for x in scored[:top_k] if x["score"]>0]
