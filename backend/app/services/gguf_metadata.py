"""GGUF binary header metadata inspector."""
import struct
from pathlib import Path
from typing import Any, Dict, List, Optional

from gguf.gguf_reader import GGUFReader
from pydantic import BaseModel


class GGUFMetadata(BaseModel):
    architecture: str
    block_count: int
    context_length: int
    embedding_length: int
    vocab_size: int
    file_type: str
    tensor_count: int
    kv_count: int
    chat_template: Optional[str] = None
    mmproj_path: Optional[str] = None
    lora_adapters: List[str] = []


def read_gguf_metadata(file_path: str) -> Dict[str, Any]:
    """
    Read GGUF binary header without loading tensors into memory.
    Returns architecture, block count, context length, embedding dims,
    vocab size, file type, tensor count, KV metadata (chat template).
    """
    reader = GGUFReader(file_path, read_tensors=False)

    metadata: Dict[str, Any] = {}

    # Architecture
    arch_key = "general.architecture"
    arch_val = reader.get_field(arch_key)
    metadata["architecture"] = str(arch_val.parts[-1]) if arch_val else "unknown"

    # Block count (n_layers)
    block_key = f"{metadata['architecture']}.block_count"
    block_val = reader.get_field(block_key)
    metadata["block_count"] = int(block_val.parts[-1]) if block_val else 0

    # Context length
    ctx_key = f"{metadata['architecture']}.context_length"
    ctx_val = reader.get_field(ctx_key)
    metadata["context_length"] = int(ctx_val.parts[-1]) if ctx_val else 0

    # Embedding length
    emb_key = f"{metadata['architecture']}.embedding_length"
    emb_val = reader.get_field(emb_key)
    metadata["embedding_length"] = int(emb_val.parts[-1]) if emb_val else 0

    # Vocab size
    vocab_key = "tokenizer_model.list"
    vocab_val = reader.get_field(vocab_key)
    metadata["vocab_size"] = len(vocab_val.parts) if vocab_val else 0

    # File type (quantization)
    ft_key = "general.file_type"
    ft_val = reader.get_field(ft_key)
    metadata["file_type"] = str(ft_val.parts[-1]) if ft_val else "unknown"

    # Tensor count
    metadata["tensor_count"] = len(reader.tensors)

    # KV metadata count
    metadata["kv_count"] = len(reader.kv_pairs)

    # Chat template
    chat_key = "tokenizer.chat_template"
    chat_val = reader.get_field(chat_key)
    metadata["chat_template"] = str(chat_val.parts[-1]) if chat_val else None

    # RoPE type, pooling, etc.
    rope_key = f"{metadata['architecture']}.rope_type"
    rope_val = reader.get_field(rope_key)
    metadata["rope_type"] = str(rope_val.parts[-1]) if rope_val else None

    return metadata


def detect_mmproj(model_dir: str, model_filename: str) -> Optional[str]:
    """Look for an accompanying mmproj.gguf file in the same directory."""
    base = Path(model_filename).stem
    directory = Path(model_dir)
    candidates = [
        directory / f"{base}.mmproj.gguf",
        directory / "mmproj.gguf",
        directory / f"{base}-mmproj.gguf",
    ]
    for c in candidates:
        if c.exists():
            return str(c)
    return None


def detect_lora_adapters(model_dir: str) -> List[str]:
    """Look for LoRA adapter files (*.gguf with lora in name) in the same directory."""
    directory = Path(model_dir)
    adapters: List[str] = []
    if directory.exists():
        for f in directory.iterdir():
            name = f.name.lower()
            if name.endswith(".gguf") and ("lora" in name or "adapter" in name):
                adapters.append(str(f))
    return adapters