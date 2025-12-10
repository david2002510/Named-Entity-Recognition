from gliner2 import GLiNER2
from huggingface_hub import snapshot_download
import os


class GLINER:

    def __init__(self,model_str = "fastino/gliner2-base-v1",model_path = "ner/models/gliner2-base-v1"):
        self.model_path = model_path
        self.model_str = model_str
    
    def load(self):
        if not os.path.exists(os.path.join(self.model_path, "config.json")):
            snapshot_download(
                repo_id=self.model_str,
                local_dir=self.model_path
            )
        extractor = GLiNER2.from_pretrained(self.model_path)
        return extractor




    