"""Compact incoming references for a validated OEWN pack. No page coordinates."""

from array import array
import json
from zipfile import BadZipFile, ZipFile

from .relationship_pack import (
    DEFAULT_RELATIONSHIP_DIR, EMBEDDING_METHOD_ID, NEIGHBOR_COUNT, OEWN_SHA256,
    REVISION, ROOT, candidate_set_id,
)

INDEX = ROOT / "build/canvas/navigation-incoming.zip"


def identity(keys):
    return [1, OEWN_SHA256, REVISION, EMBEDDING_METHOD_ID, candidate_set_id(keys),
            NEIGHBOR_COUNT, DEFAULT_RELATIONSHIP_DIR.stat().st_mtime_ns]


def write_index(keys, graphs):
    INDEX.parent.mkdir(exist_ok=True, parents=True)
    temporary = INDEX.with_suffix(".tmp")
    with ZipFile(temporary, "w") as archive:
        archive.writestr("pack", json.dumps(identity(keys)))
        for method, graph in graphs.items():
            print(f"Indexing incoming {method} links", flush=True)
            rows = [array("I") for _ in keys]
            # Reverse references retain the rank from the original source.
            for i, targets in enumerate(graph):
                for rank, target in enumerate(targets):
                    rows[target].append(i * NEIGHBOR_COUNT + rank)
            offsets = array("I", [0])
            entries = array("I")
            for row in rows:
                entries.extend(sorted(row, key=lambda item: item % NEIGHBOR_COUNT))
                offsets.append(len(entries))
            archive.writestr(method, offsets.tobytes() + entries.tobytes())
    temporary.replace(INDEX)


class Incoming:
    def __init__(self, keys, method):
        self.keys = keys
        self.ids = {key: i for i, key in enumerate(keys)}
        with ZipFile(INDEX) as archive:
            if json.loads(archive.read("pack")) != identity(keys):
                raise ValueError("Index belongs to a different pack")
            data = memoryview(archive.read(method)).cast("I")
        self.offsets = data[:len(keys)+1]
        self.entries = data[len(keys)+1:]
        if len(self.entries) != len(keys) * NEIGHBOR_COUNT:
            raise ValueError("Incomplete incoming index")

    def references(self, sense):
        i = self.ids[sense]
        for entry in self.entries[self.offsets[i]:self.offsets[i+1]]:
            source, rank = divmod(entry, NEIGHBOR_COUNT)
            yield self.keys[source], rank + 1


def load_index(source, records):
    if source.directory.resolve() != DEFAULT_RELATIONSHIP_DIR.resolve() or source.shuffle:
        return None
    try:
        return Incoming(sorted(records), source.method)
    except (BadZipFile, KeyError, OSError, ValueError, TypeError):
        return None
