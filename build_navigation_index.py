"""Validate the local relationship files and build the dashboard's reverse lookup."""

from check_relationships import scan
from vocabulary_machine.navigation_index import INDEX, write_index
from vocabulary_machine.relationship_pack import DEFAULT_RELATIONSHIP_DIR, dictionary_records


def main():
    records = dictionary_records()
    keys = sorted(records)
    graphs, audit = scan(DEFAULT_RELATIONSHIP_DIR, records, keys, 5, 32)
    if audit["valid"] != len(keys) or audit["unexpected"]:
        raise SystemExit("Index requires a complete, valid local pack.")
    write_index(keys, graphs)
    print(f"Saved {INDEX} ({INDEX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
