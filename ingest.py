import os
import hashlib
import argparse
from pathlib import Path
from llama_parse import LlamaParse
from llama_index.core import VectorStoreIndex
from llama_index.core.node_parser import MarkdownNodeParser
from dotenv import load_dotenv

load_dotenv()


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ingest(file_path: Path, name: str, version: str) -> None:
    parser = LlamaParse(
        api_key=os.environ["LLAMA_CLOUD_API_KEY"],
        result_type="markdown",
        parsing_instruction=(
            "Parse this regulatory document. Preserve all article numbers, section numbers, "
            "and subsection identifiers exactly. Each obligation should be on its own line."
        ),
    )

    docs = parser.load_data(str(file_path))
    for doc in docs:
        doc.metadata.update({"regulation": name, "version": version, "hash": file_hash(file_path)})

    node_parser = MarkdownNodeParser()
    nodes = node_parser.get_nodes_from_documents(docs)

    index = VectorStoreIndex(nodes)
    index.storage_context.persist(f"./storage/{name}/{version}")

    print(f"Ingested {name} v{version} — {len(nodes)} sections")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True)
    parser.add_argument("--name", required=True, help="Regulation name e.g. GDPR")
    parser.add_argument("--version", required=True, help="Version label e.g. 2025-Q1")
    args = parser.parse_args()
    ingest(Path(args.file), args.name, args.version)
