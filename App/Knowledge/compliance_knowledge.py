"""
Klar Compliance Platform - Compliance Knowledge Engine
Extends the base KnowledgeEngine with compliance-specific capabilities.
"""
from typing import List, Dict, Optional
from pathlib import Path
from datetime import datetime
import json


class DocumentMetadata:
    """Metadata for each knowledge document."""
    
    def __init__(self, doc_id: str, titulo: str, categoria: str, 
                 fecha: str = "", pais: str = "", industria: str = "",
                 tema: str = "", version: str = "1.0", fuente: str = "",
                 keywords: List[str] = None, archivo: str = ""):
        self.doc_id = doc_id
        self.titulo = titulo
        self.categoria = categoria
        self.fecha = fecha or datetime.now().isoformat()
        self.pais = pais
        self.industria = industria
        self.tema = tema
        self.version = version
        self.fuente = fuente
        self.keywords = keywords or []
        self.archivo = archivo
    
    def to_dict(self) -> dict:
        return {
            "doc_id": self.doc_id,
            "titulo": self.titulo,
            "categoria": self.categoria,
            "fecha": self.fecha,
            "pais": self.pais,
            "industria": self.industria,
            "tema": self.tema,
            "version": self.version,
            "fuente": self.fuente,
            "keywords": self.keywords,
            "archivo": self.archivo,
        }


class ComplianceKnowledgeEngine:
    """
    Knowledge Engine specialized for compliance.
    Auto-indexes all compliance documents with metadata.
    """
    
    CATEGORIES = [
        "normativa", "framework", "politica", "procedimiento",
        "riesgo", "capacitacion", "jurisprudencia", "buenas_practicas",
        "iso", "coso", "ocde", "regulacion", "playbook"
    ]
    
    def __init__(self, base_path: str = ""):
        self.base_path = Path(base_path) if base_path else Path(__file__).parent
        self.documents: Dict[str, DocumentMetadata] = {}
        self.content: Dict[str, str] = {}
        self._indexes: Dict[str, List[str]] = {
            cat: [] for cat in self.CATEGORIES
        }
        self._keyword_index: Dict[str, List[str]] = {}
    
    def index_document(self, doc_id: str, titulo: str, categoria: str,
                       contenido: str, metadata: Optional[DocumentMetadata] = None,
                       **kwargs):
        """Index a single document."""
        if not metadata:
            metadata = DocumentMetadata(
                doc_id=doc_id, titulo=titulo, categoria=categoria, **kwargs
            )
        
        self.documents[doc_id] = metadata
        self.content[doc_id] = contenido
        
        if categoria in self._indexes:
            self._indexes[categoria].append(doc_id)
        
        for keyword in metadata.keywords:
            kw_lower = keyword.lower()
            if kw_lower not in self._keyword_index:
                self._keyword_index[kw_lower] = []
            if doc_id not in self._keyword_index[kw_lower]:
                self._keyword_index[kw_lower].append(doc_id)
    
    def search(self, query: str, top_k: int = 10) -> List[Dict]:
        """Search documents by query."""
        query_lower = query.lower()
        scores: Dict[str, float] = {}
        
        for kw, doc_ids in self._keyword_index.items():
            if kw in query_lower or query_lower in kw:
                for doc_id in doc_ids:
                    scores[doc_id] = scores.get(doc_id, 0) + 1.0
        
        for doc_id, metadata in self.documents.items():
            if query_lower in metadata.titulo.lower():
                scores[doc_id] = scores.get(doc_id, 0) + 2.0
            if query_lower in metadata.tema.lower():
                scores[doc_id] = scores.get(doc_id, 0) + 1.5
        
        sorted_docs = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        
        results = []
        for doc_id, score in sorted_docs:
            results.append({
                "doc_id": doc_id,
                "score": score,
                "metadata": self.documents[doc_id].to_dict(),
                "content_preview": self.content[doc_id][:500] + "..." if len(self.content[doc_id]) > 500 else self.content[doc_id],
            })
        
        return results
    
    def get_by_categoria(self, categoria: str) -> List[Dict]:
        """Get all documents in a category."""
        doc_ids = self._indexes.get(categoria, [])
        return [
            {
                "doc_id": did,
                "metadata": self.documents[did].to_dict(),
                "content": self.content[did],
            }
            for did in doc_ids if did in self.documents
        ]
    
    def get_by_industria(self, industria: str) -> List[Dict]:
        """Get documents relevant to an industry."""
        results = []
        for doc_id, metadata in self.documents.items():
            if metadata.industria in (industria, "General", ""):
                results.append({
                    "doc_id": doc_id,
                    "metadata": metadata.to_dict(),
                    "content": self.content[doc_id],
                })
        return results
    
    def get_by_pais(self, pais: str) -> List[Dict]:
        """Get documents for a specific country."""
        results = []
        for doc_id, metadata in self.documents.items():
            if metadata.pais in (pais, "Internacional", ""):
                results.append({
                    "doc_id": doc_id,
                    "metadata": metadata.to_dict(),
                    "content": self.content[doc_id],
                })
        return results
    
    def build_context_for_agent(self, agent_type: str, industria: str = "",
                                 pais: str = "Argentina", 
                                 max_tokens: int = 8000) -> str:
        """Build context string for a specific agent type."""
        relevant_categories = self._get_agent_categories(agent_type)
        
        context_parts = []
        token_estimate = 0
        
        for cat in relevant_categories:
            doc_ids = self._indexes.get(cat, [])
            for did in doc_ids:
                if did not in self.content:
                    continue
                content = self.content[did]
                est_tokens = len(content) // 4
                if token_estimate + est_tokens > max_tokens:
                    break
                context_parts.append(f"=== {self.documents[did].titulo} ===\n{content}")
                token_estimate += est_tokens
        
        return "\n\n".join(context_parts)
    
    def _get_agent_categories(self, agent_type: str) -> List[str]:
        """Map agent types to relevant knowledge categories."""
        mapping = {
            "compliance_assessment": ["framework", "normativa", "buenas_practicas"],
            "risk_matrix": ["riesgo", "framework", "normativa"],
            "policy_generator": ["politica", "normativa", "framework"],
            "code_of_ethics": ["politica", "buenas_practicas", "framework"],
            "procedure_generator": ["procedimiento", "politica", "buenas_practicas"],
            "training_generator": ["capacitacion", "politica", "procedimiento"],
            "evidence_manager": ["procedimiento", "politica"],
            "monitoring": ["regulacion", "normativa", "jurisprudencia"],
            "regulatory_intelligence": ["regulacion", "normativa", "jurisprudencia"],
        }
        return mapping.get(agent_type, ["normativa", "framework", "buenas_practicas"])
    
    def summary(self) -> Dict:
        """Get summary of indexed knowledge."""
        return {
            "total_documents": len(self.documents),
            "by_category": {cat: len(ids) for cat, ids in self._indexes.items()},
            "total_keywords": len(self._keyword_index),
        }
    
    def export_index(self, filepath: str):
        """Export index to JSON."""
        index_data = {
            "documents": {did: meta.to_dict() for did, meta in self.documents.items()},
            "indexes": self._indexes,
            "summary": self.summary(),
        }
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(index_data, f, indent=2, ensure_ascii=False)
