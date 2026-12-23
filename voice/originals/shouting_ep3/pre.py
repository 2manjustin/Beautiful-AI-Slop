"""chatterbox (python parts) on VoiceStudio's CUDA torch: missing compiled extras that voice conversion does not use become empty stand-ins; no installation"""
import sys, os, types, importlib.machinery; os.environ["HF_HUB_OFFLINE"] = "1"; from unittest.mock import MagicMock
for n in ("onnx", "onnx.numpy_helper", "pykakasi", "spacy_pkuseg"):
    m = MagicMock(); m.__spec__ = importlib.machinery.ModuleSpec(n, None); sys.modules[n] = m
sys.path.append(os.path.expanduser("~/.cache/brick-sitcom/chatterbox/venv/Lib/site-packages"))
