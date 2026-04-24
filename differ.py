import os
from llama_index.core import StorageContext, load_index_from_storage
from llama_index.llms.anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()


def semantic_diff(regulation: str, version_a: str, version_b: str) -> str:
    llm = Anthropic(model="claude-sonnet-4-6", api_key=os.environ["ANTHROPIC_API_KEY"])

    def get_full_text(version: str) -> str:
        ctx = StorageContext.from_defaults(persist_dir=f"./storage/{regulation}/{version}")
        idx = load_index_from_storage(ctx)
        retriever = idx.as_retriever(similarity_top_k=50)
        nodes = retriever.retrieve("all obligations requirements duties")
        return "\n\n".join([n.text for n in nodes])

    text_a = get_full_text(version_a)
    text_b = get_full_text(version_b)

    prompt = (
        f"Compare these two versions of {regulation} and identify:\n"
        f"1. New obligations added in version {version_b}\n"
        f"2. Obligations removed or relaxed\n"
        f"3. Obligations that changed scope or wording\n\n"
        f"--- VERSION {version_a} ---\n{text_a[:4000]}\n\n"
        f"--- VERSION {version_b} ---\n{text_b[:4000]}\n\n"
        f"List only material changes, not formatting differences."
    )

    response = llm.complete(prompt)
    return str(response)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--regulation", required=True)
    parser.add_argument("--from-version", required=True)
    parser.add_argument("--to-version", required=True)
    args = parser.parse_args()

    diff = semantic_diff(args.regulation, args.from_version, args.to_version)
    print(diff)
