"""Read train_args and date from a YOLO checkpoint WITHOUT executing it.

Opens the torch zip archive, finds */data.pkl and unpickles it with a
restricted Unpickler: only a few builtin containers are resolved; every other
global (torch, ultralytics classes, tensor rebuild functions) becomes an inert
stub, and tensor storages are never loaded. Nothing in the file runs.

Usage: .venv/bin/python -I scripts/read_checkpoint_meta.py models/best.pt
"""
import collections
import json
import pickle
import sys
import zipfile

SAFE = {
    ("collections", "OrderedDict"): collections.OrderedDict,
    ("builtins", "set"): set,
    ("builtins", "frozenset"): frozenset,
    ("builtins", "slice"): slice,
}


class Stub(object):
    """Inert placeholder for any non-allowlisted global."""

    def __init__(self, *args, **kwargs):
        pass

    def __call__(self, *args, **kwargs):
        return Stub()

    def __setstate__(self, state):
        pass


class RestrictedUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) in SAFE:
            return SAFE[(module, name)]
        return Stub

    def persistent_load(self, pid):
        return None


def to_plain(obj):
    if isinstance(obj, dict):
        return {str(k): to_plain(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [to_plain(v) for v in obj]
    if isinstance(obj, (str, int, float, bool)) or obj is None:
        return obj
    return repr(type(obj).__name__)


def main(path):
    with zipfile.ZipFile(path) as zf:
        names = [n for n in zf.namelist() if n.endswith("/data.pkl") or n == "data.pkl"]
        if len(names) != 1:
            raise SystemExit("expected one data.pkl, found %r" % names)
        ckpt = RestrictedUnpickler(zf.open(names[0])).load()
    args = ckpt.get("train_args") or {}
    if not isinstance(args, dict):
        args = getattr(args, "__dict__", {})
    out = {
        "date": ckpt.get("date"),
        "version": ckpt.get("version"),
        "top_level_keys": sorted(str(k) for k in ckpt.keys()),
        "train_args": {k: to_plain(args.get(k)) for k in
                       ("optimizer", "data", "epochs", "imgsz", "model", "batch", "seed")},
    }
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
