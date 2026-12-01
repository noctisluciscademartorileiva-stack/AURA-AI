"""Unified continuous-learning orchestrator for AURA."""
from .AURA_MEMORY import MEMORY
from .AURA_DATASET import DATASETS
from .AURA_RESEARCH import ingest_text, ingest_file, fetch_url, research_query
from .AURA_TRAIN import capabilities as training_capabilities
from .AURA_MODEL_MANAGER import MODELS
from .AURA_MULTIMODAL import MULTIMODAL
from .AURA_EVALUATION import EVALUATION
from .AURA_EVOLUTION import EVOLUTION
from .AURA_KNOWLEDGE_GRAPH import GRAPH

SPECIALTIES=("science","mathematics","physics","medicine","biology","engineering","electronics",
 "programming","defensive_cybersecurity","history","geography","literature","design","art",
 "economics","business","robotics","automation","game_development","artificial_intelligence")
class AuraLearning:
    def status(self):
        return {"system":"AURA_LEARN","continuous_learning":True,"memory_items":MEMORY.count(),
          "datasets":DATASETS.list(),"models":MODELS.list(),"training":training_capabilities(),
          "multimodal":MULTIMODAL.capabilities(),"specialties":list(SPECIALTIES),
          "policy":"Collect only authorized data; preserve provenance and licenses; evaluate before adopting model or code changes."}
    def learn_text(self,text,source="user-provided",domain="general"):
        result=ingest_text(text,source,domain)
        result["retrieval"]="AURA_MEMORY"
        return result
    def semantic_search(self,query,model_path,limit=8):
        return MEMORY.semantic_search(query,model_path,limit)
    def search_knowledge(self,query,limit=8,domain=None):
        return {"memories": MEMORY.search(query,limit,domain), "graph_nodes": GRAPH.search(query,limit)}
    def ingest_file(self,path,domain="general"): return ingest_file(path,domain)
    def research_url(self,url,domain="general"): return fetch_url(url,domain)
    def research_query(self,query,pages=1,per_page=10,domain="general"): return research_query(query,pages,per_page,domain)
    def add_dataset(self,name,records): return DATASETS.add(name,records)
    def evaluate(self,name,metrics,notes="",baseline=None): return EVALUATION.record(name,metrics,notes,baseline)
    def add_graph_node(self,node_id,label,kind="concept",source="user"):
        return GRAPH.add_node(node_id,label,kind,source)
    def add_graph_edge(self,source_id,relation,target_id,source_ref="user"):
        return GRAPH.add_edge(source_id,relation,target_id,source_ref)
    def graph_context(self,node_id,depth=1,limit=100):
        return GRAPH.neighborhood(node_id,depth,limit)
    def summary(self):
        return {"memory_items":MEMORY.count(),"datasets":len(DATASETS.list()),"models":len(MODELS.list()),
                "evaluation_runs":len(EVALUATION.list()),"evolution_proposals":len(EVOLUTION.list())}
AURA_LEARN=AuraLearning()
