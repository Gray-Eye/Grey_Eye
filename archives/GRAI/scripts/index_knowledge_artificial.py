"""Index data for GE's knowledge_artificial channel.

Reads structured JSON files from the knowledge_artificial directory,
embeds them via RAGSync, and rebuilds the FAISS index.

Usage:
    python scripts/index_knowledge_artificial.py              # Index all bridge data
    python scripts/index_knowledge_artificial.py --status      # Check channel stats
"""

import argparse
import glob
import json
import os
import sys

PARENT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PONYTAIL_DIR = os.path.join(PARENT, "Repos", "GE_light")

sys.path.insert(0, PONYTAIL_DIR)

try:
    from ge_core.rag_sync import RAGSync
    RAG_AVAILABLE = True
except ImportError:
    RAG_AVAILABLE = False

MODEL_PATH = os.path.join(PONYTAIL_DIR, "models", "all-MiniLM-L6-v2")
KNOWLEDGE_ARTIFICIAL_DIR = os.path.join(PONYTAIL_DIR, "data", "knowledge_artificial")


def get_bridge_files():
    pattern = os.path.join(KNOWLEDGE_ARTIFICIAL_DIR, "opencode_bridge_*.json")
    return sorted(glob.glob(pattern))


def load_bridge_data(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def index_data(rag, entries, source_file):
    if not rag or not RAG_AVAILABLE:
        return 0

    count = 0
    for entry in entries:
        content = entry.get("content", "")
        if not content.strip():
            continue
        messages = [
            {
                "role": "user",
                "content": f"Session: {entry.get('session_id', 'unknown')} | Project: {entry.get('project', 'workspace')}",
                "timestamp": entry.get("timestamp", 0),
            },
            {
                "role": "assistant",
                "content": content,
                "timestamp": entry.get("timestamp", 0) + 1,
            },
        ]
        rag.add_conversations(messages)
        count += 1

    return count


def show_channel_status():
    if not RAG_AVAILABLE:
        print("RAG dependencies not available (sentence-transformers/faiss not installed)")
        return

    rag = RAGSync(data_dir=KNOWLEDGE_ARTIFICIAL_DIR, model_path=MODEL_PATH)
    if rag and rag.is_ready():
        print(f"Channel: knowledge_artificial")
        print(f"  Ready:  Yes")
        print(f"  Size:   {rag.index.ntotal} vectors")
    else:
        print(f"Channel: knowledge_artificial")
        print(f"  Ready:  No (empty or model not loaded)")
        bridge_files = get_bridge_files()
        if bridge_files:
            print(f"  Bridge files waiting: {len(bridge_files)}")
            for bf in bridge_files:
                entries = load_bridge_data(bf)
                print(f"    {os.path.basename(bf)} - {len(entries)} entries")
        else:
            print(f"  No bridge files found.")


def main():
    parser = argparse.ArgumentParser(description="Index data for knowledge_artificial channel")
    parser.add_argument("--status", action="store_true", help="Show channel status only")
    args = parser.parse_args()

    if args.status:
        show_channel_status()
        return

    if not RAG_AVAILABLE:
        print("RAG dependencies not available.", file=sys.stderr)
        print("Install: pip install sentence-transformers faiss-cpu", file=sys.stderr)
        sys.exit(1)

    bridge_files = get_bridge_files()

    if not bridge_files:
        print("No bridge files found in knowledge_artificial directory.")
        print(f"  Looked in: {KNOWLEDGE_ARTIFICIAL_DIR}")
        print("Run `python scripts/opencode_bridge.py` first to generate bridge data.")
        sys.exit(0)

    rag = RAGSync(data_dir=KNOWLEDGE_ARTIFICIAL_DIR, model_path=MODEL_PATH)

    total = 0
    for bf in bridge_files:
        try:
            entries = load_bridge_data(bf)
            count = index_data(rag, entries, bf)
            total += count
            print(f"  [OK] {os.path.basename(bf)} - {count} entries indexed")
        except Exception as e:
            print(f"  [ERR] {os.path.basename(bf)}: {e}")

    rag.save()
    print(f"\nTotal: {total} entries indexed to knowledge_artificial FAISS index")
    if rag and rag.index:
        print(f"Index size: {rag.index.ntotal} vectors")


if __name__ == "__main__":
    main()
