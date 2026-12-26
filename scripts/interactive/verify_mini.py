"""Read-only audit of the existing English checkpoint, not a retraining run.

Run with python3 scripts/interactive/verify_mini.py from a clone containing
the article snapshot that matches the model. Only Git blobs and the repository's numeric
FP16 weight file are read. No pickle, remote model or code from Git history.
"""
import argparse
import collections
import hashlib
import io
import json
import math
import platform
import subprocess
import tarfile
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

import train_mini as training

COMMIT = "08fc9a28066fa8ee1d1023c1b1f963b83f633738"
ARTICLES = "src/content/articles/en"
CHECKPOINT = training.ROOT / "public/models/mini"


def check(test, msg):
    if not test:
        raise ValueError(msg)


def snapshot(source_root):
    if source_root:
        files = sorted((source_root / ARTICLES).glob("*.mdx"))
        return [(p.name, p.read_bytes()) for p in files]
    parts = subprocess.run(
        ["git", "archive", COMMIT, ARTICLES],
        cwd=training.ROOT, check=True, stdout=subprocess.PIPE,
    )
    with tarfile.open(fileobj=io.BytesIO(parts.stdout), mode="r:") as archive:
        return sorted(
            (Path(p.name).name, archive.extractfile(p).read())
            for p in archive
            if p.isfile() and Path(p.name).suffix == ".mdx" and str(Path(p.name).parent) == ARTICLES
        )


def corpus(files, manifest, refit):
    docs = [training.prose(content.decode("utf-8")) for _, content in files]
    seen = collections.Counter(s for d in docs for s in set(d))
    texts = [" ".join(s for s in d if seen[s] < 3) for d in docs]
    ids = {s: i for i, s in enumerate(manifest["tokens"])}
    # Replay BPE rules from the saved tokenizer on the exact same vocabulary.
    all_words = collections.Counter(w for d in texts for w in training.WORD.findall(d))
    if refit:
        vocab, _, merges, seqs = training.train_bpe(all_words)
        check(vocab == manifest["tokens"], "Vocabulary differs from the checkpoint")
        check(merges == manifest["merges"], "Merge order differs from the checkpoint")
    else:
        seqs = {w: list(w) for w in all_words}
        for left, right in manifest["merges"]:
            for word, parts in seqs.items():
                if left not in parts:
                    continue
                merged = []
                j = 0
                while j < len(parts):
                    if parts[j:j + 2] == [left, right]:
                        merged.append(left + right)
                        j += 2
                    else:
                        merged.append(parts[j])
                        j += 1
                seqs[word] = merged

    def encode(subset):
        return torch.tensor([ids[p] for d in subset for w in training.WORD.findall(d) for p in seqs[w]])
    train = encode(d for i, d in enumerate(texts) if i % 20)
    valid = encode(texts[::20])
    check(len(train) == manifest["trainTokens"], "Training token count differs")
    return train, valid


@torch.inference_mode()
def read_weights(blob, model, manifest):
    values = np.frombuffer(blob, dtype="<f2")
    check(np.isfinite(values).all(), "Non-finite weight")
    offset = 0
    for name, param in model.state_dict().items():
        rec = manifest["tensors"][name]
        check(list(param.shape) == rec["shape"] and rec["offset"] == offset, name)
        stop = offset + param.numel()
        param.copy_(torch.from_numpy(values[offset:stop].astype("float32")).view(param.shape))
        offset = stop
    check(len(model.state_dict()) == len(manifest["tensors"]), "Unexpected tensors")
    check(offset == len(values) == manifest["params"], "Parameter count differs")


@torch.inference_mode()
def evaluate(net, valid):
    # Match val() in train_mini.py, including its fixed starts with replacement.
    net.eval()
    g = torch.Generator().manual_seed(1)
    at = torch.randint(len(valid) - training.CTX - 1, (40, 64), generator=g)
    windows = valid.unfold(0, training.CTX + 1, 1)
    correct = 0
    losses = []
    for indices in at:
        xy = windows[indices]
        scores = net(xy[:, :-1]).flatten(0, 1)
        y = xy[:, 1:].flatten()
        correct += (scores.argmax(-1) == y).sum().item()
        losses.append(F.cross_entropy(scores, y).item())
    n = at.numel() * training.CTX
    mean = sum(losses) / len(losses)
    return dict(positions=n, windows=at.numel(), unique_starts=at.unique().numel(),
                nats=mean, perplexity=math.exp(mean), geometric_p=math.exp(-mean),
                top1_count=correct, top1_rate=correct / n)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, help="Unpacked original checkout, e.g. for a shallow clone")
    parser.add_argument("--refit-tokenizer", action="store_true", help="Also learn all merges again")
    args = parser.parse_args()
    torch.set_num_threads(2)
    torch.manual_seed(7)
    meta = (CHECKPOINT / "model.json").read_bytes()
    manifest = json.loads(meta)
    blob = (CHECKPOINT / "weights.bin").read_bytes()
    files = snapshot(args.source_root)
    check(len(files) == 1000, "Expected the source snapshot of 1,000 English articles")
    train, valid = corpus(files, manifest, args.refit_tokenizer)
    net = training.Mini()
    read_weights(blob, net, manifest)
    result = evaluate(net, valid)
    report = dict(
        snapshot=COMMIT if not args.source_root else "supplied",
        articles=len(files), held_out_articles=len(files[::20]),
        source_digest=hashlib.sha256(b"".join(name.encode()+b"\0"+hashlib.sha256(body).digest()
                                              for name, body in files)).hexdigest(),
        training_script_sha256=hashlib.sha256(Path(training.__file__).read_bytes()).hexdigest(),
        manifest_sha256=hashlib.sha256(meta).hexdigest(), weights_sha256=hashlib.sha256(blob).hexdigest(),
        python=platform.python_version(), torch=str(torch.__version__), numpy=np.__version__,
        device="CPU", precision="FP16 export read as float32",
        tokenizer_refit=args.refit_tokenizer, train_tokens=len(train), validation_tokens=len(valid),
        tokenizer_fit_on="all documents", parameters=sum(p.numel() for p in net.parameters()),
        training_steps=manifest["steps"], original_rounded_nats=manifest["heldOutLoss"],
        remeasured=result,
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    # The recorded value preceded FP16 rounding. Allow for the published
    # precision and the fact that CPU accumulation can vary by library.
    check(abs(result["nats"] - manifest["heldOutLoss"]) < 0.002, "Review loss discrepancy")


if __name__ == "__main__":
    main()
