"""Validate the local relationship files and build the Explore Graph reverse lookup."""

from check_relationships import load_validated_relationship_graphs
from vocabulary_machine.navigation_index import INDEX, write_index


def main():
    _, keys, graphs, _ = load_validated_relationship_graphs(workers=32)
    write_index(keys, graphs)
    print(f"Saved {INDEX} ({INDEX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
