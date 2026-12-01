import tempfile, unittest
from pathlib import Path
from aura_ai.AURA_MEMORY import AuraMemory
from aura_ai.AURA_DATASET import AuraDataset
from aura_ai.AURA_EVOLUTION import AuraEvolution
from aura_ai.AURA_EVALUATION import AuraEvaluation
from aura_ai.AURA_KNOWLEDGE_GRAPH import AuraKnowledgeGraph

class LearningTests(unittest.TestCase):
    def test_memory_search_and_domain(self):
        with tempfile.TemporaryDirectory() as d:
            m=AuraMemory(Path(d)/"m.sqlite")
            m.add("Transformers and neural networks","test","ai")
            self.assertEqual(m.search("neural",domain="ai")[0]["source"],"test")
            self.assertEqual(m.search("neural",domain="history"),[])
    def test_dataset_validation_and_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            ds=AuraDataset(d); ds.add("examples",[{"prompt":"hi","completion":"hello"},{"text":"second"}])
            self.assertEqual(len(ds.read("examples")),2)
            self.assertEqual(ds.read("examples")[0]["completion"],"hello")
            with self.assertRaises(ValueError): ds.add("../bad",[{"text":"x"}])
    def test_evolution_proposal_is_not_executed(self):
        with tempfile.TemporaryDirectory() as d:
            e=AuraEvolution(); e.root=Path(d)
            p=e.propose("feature","proposal",files=[{"path":"extensions/x.py","content":"def f(): return 1"}])
            self.assertEqual(p["status"],"proposed")
            self.assertFalse((Path(d)/"extensions"/"x.py").exists())
    def test_evaluation_metrics(self):
        with tempfile.TemporaryDirectory() as d:
            e=AuraEvaluation(); e.root=Path(d)
            self.assertEqual(e.record("baseline",{"accuracy":0.9})["metrics"]["accuracy"],0.9)
            with self.assertRaises(ValueError): e.record("bad",{"accuracy":2})
    def test_knowledge_graph_relation_and_search(self):
        with tempfile.TemporaryDirectory() as d:
            g=AuraKnowledgeGraph(Path(d)/"graph.sqlite")
            g.add_node("transformer","Transformer model","model")
            g.add_node("lora","Low-rank adaptation","method")
            g.add_edge("transformer","supports","lora","test-source")
            self.assertEqual(g.search("Transformer")[0]["id"],"transformer")
            self.assertEqual(g.neighborhood("transformer")["edges"][0]["target"],"lora")
if __name__=="__main__": unittest.main()
