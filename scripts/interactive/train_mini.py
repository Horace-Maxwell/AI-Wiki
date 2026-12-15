"""Train the small GPT-style model behind the Transformer explainer.

Corpus: this site's own English articles (CC BY-SA 4.0), prose only, lower-cased.
Run:    python3 scripts/interactive/train_mini.py [steps]
Writes: public/models/mini/{model.json,weights.bin} and tests/fixtures/mini-reference.json
"""
import collections, json, math, pathlib, re, sys
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

ROOT = pathlib.Path(__file__).resolve().parents[2]
VOCAB, D, HEADS, LAYERS, CTX = 2048, 96, 4, 3, 48
torch.manual_seed(7); np.random.seed(7)

def prose(text):
    text = re.sub(r'\A---.*?\n---\n', '', text, flags=re.S)
    text = re.sub(r'```.*?```|\$\$.*?\$\$', ' ', text, flags=re.S)
    text = re.sub(r'(?m)^(import|export) .*$|^\s*[|#].*$', ' ', text)
    text = re.sub(r'<[^>]+>|\{[^}]*\}', ' ', text)
    text = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', text)
    text = re.sub(r'\[([^\]]+)\]\[[^\]]*\]', r'\1', text)          # reference-style links
    text = text.translate(str.maketrans({'’': "'", '“': '"', '”': '"'}))
    # keep whole sentences that are plain prose (no inline math or code)
    out = [s for s in re.split(r'(?<=[.!?])\s+', text) if not re.search(r'[$`*_\\^=<>]', s)]
    return [re.sub(r'\s+', ' ', s).lower() for s in out if not re.search(r'[\[\]§#|~]|https?:', s)]

WORD = re.compile(r" ?[a-z]+| ?[0-9]| ?[^\sa-z0-9]")

def train_bpe(words):
    vocab = sorted({c for w in words for c in w} | set("abcdefghijklmnopqrstuvwxyz0123456789 .,;:!?'\"()-"))
    ids = {c: i for i, c in enumerate(vocab)}
    seqs = {w: list(w) for w in words}
    merges = []
    while len(vocab) < VOCAB:
        pairs = collections.Counter()
        for w, s in seqs.items():
            for p in zip(s, s[1:]): pairs[p] += words[w]
        (a, b), _ = min(pairs.items(), key=lambda kv: (-kv[1], kv[0]))
        merges.append([a, b]); new = a + b
        if new not in ids: ids[new] = len(vocab); vocab.append(new)
        for w, s in seqs.items():
            if a not in s: continue
            i, r = 0, []
            while i < len(s):
                if i + 1 < len(s) and s[i] == a and s[i + 1] == b: r.append(new); i += 2
                else: r.append(s[i]); i += 1
            seqs[w] = r
    return vocab, ids, merges, seqs

class Block(nn.Module):
    def __init__(s):
        super().__init__()
        s.ln1, s.qkv, s.proj = nn.LayerNorm(D), nn.Linear(D, 3 * D), nn.Linear(D, D)
        s.ln2, s.up, s.down = nn.LayerNorm(D), nn.Linear(D, 4 * D), nn.Linear(4 * D, D)
        s.drop = nn.Dropout(0.1)
    def forward(s, x, keep=None):
        B, T, _ = x.shape
        q, k, v = s.qkv(s.ln1(x)).split(D, 2)
        q, k, v = (t.view(B, T, HEADS, D // HEADS).transpose(1, 2) for t in (q, k, v))
        a = q @ k.transpose(-1, -2) / math.sqrt(D // HEADS)
        a = a.masked_fill(torch.triu(torch.ones(T, T, dtype=torch.bool, device=x.device), 1), -torch.inf).softmax(-1)
        if keep is not None: keep.append(a[0].tolist())
        x = x + s.drop(s.proj((a @ v).transpose(1, 2).reshape(B, T, D)))
        return x + s.drop(s.down(F.relu(s.up(s.ln2(x)))))

class Mini(nn.Module):
    def __init__(s):
        super().__init__()
        s.tok, s.pos = nn.Embedding(VOCAB, D), nn.Embedding(CTX, D)
        s.blocks, s.ln = nn.ModuleList(Block() for _ in range(LAYERS)), nn.LayerNorm(D)
        for p in s.parameters():
            if p.dim() > 1: nn.init.normal_(p, 0, 0.02)
    def forward(s, i, keep=None):
        x = s.tok(i) + s.pos.weight[: i.shape[1]]
        for b in s.blocks: x = b(x, keep)
        return s.ln(x) @ s.tok.weight.T

def main(steps):
    docs = [prose(p.read_text()) for p in sorted((ROOT / 'src/content/articles/en').glob('*.mdx'))]
    seen = collections.Counter(s for d in docs for s in set(d))        # drop sentences repeated across articles
    docs = [' '.join(s for s in d if seen[s] < 3) for d in docs]
    held = docs[::20]; kept = [d for i, d in enumerate(docs) if i % 20]
    words = collections.Counter(w for d in docs for w in WORD.findall(d))
    vocab, ids, merges, seqs = train_bpe(words)
    enc = lambda ds: torch.tensor([ids[t] for d in ds for w in WORD.findall(d) for t in seqs[w]])
    tr, va = enc(kept), enc(held)
    dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
    net = Mini().to(dev); n = sum(p.numel() for p in net.parameters())
    print('tokens', len(tr), len(va), 'params', n, flush=True)
    opt = torch.optim.AdamW(net.parameters(), 2e-3, weight_decay=0.05)
    def batch(d, b=64):
        at = torch.randint(len(d) - CTX - 1, (b,))
        return (torch.stack([d[i:i + CTX] for i in at]).to(dev), torch.stack([d[i + 1:i + CTX + 1] for i in at]).to(dev))
    def val():
        net.eval()
        with torch.no_grad():
            g = torch.Generator().manual_seed(1); tot = 0
            for _ in range(40):
                at = torch.randint(len(va) - CTX - 1, (64,), generator=g)
                x = torch.stack([va[i:i + CTX] for i in at]).to(dev); y = torch.stack([va[i + 1:i + CTX + 1] for i in at]).to(dev)
                tot += F.cross_entropy(net(x).flatten(0, 1), y.flatten()).item() / 40
        net.train(); return tot
    for s in range(steps):
        lr = 2e-3 * min(1, (s + 1) / 200) * (0.05 + 0.95 * 0.5 * (1 + math.cos(math.pi * s / steps)))
        for gp in opt.param_groups: gp['lr'] = lr
        x, y = batch(tr); loss = F.cross_entropy(net(x).flatten(0, 1), y.flatten())
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if s % 1000 == 0: print(s, round(loss.item(), 3), round(val(), 3), flush=True)
    final = val(); print('held-out loss', final)
    net = net.cpu().eval()
    out = ROOT / 'public/models/mini'; tensors, blob, off = {}, b'', 0
    for k, p in net.state_dict().items():
        a = p.numpy().astype('<f2'); tensors[k] = {'shape': list(a.shape), 'offset': off}; blob += a.tobytes(); off += a.size
        p.copy_(torch.from_numpy(a.astype('f4')))      # reference uses exactly what the browser loads
    (out / 'weights.bin').write_bytes(blob)
    (out / 'model.json').write_text(json.dumps({'config': {'vocab': VOCAB, 'd': D, 'heads': HEADS, 'layers': LAYERS, 'context': CTX},
        'params': n, 'trainTokens': len(tr), 'heldOutLoss': round(final, 3), 'steps': steps, 'tokens': vocab, 'merges': merges, 'tensors': tensors}, ensure_ascii=False, separators=(',', ':')))
    ref = []
    for text in ['a neural network learns', 'the gradient of the loss', 'attention lets each token']:
        i = [ids[t] for w in WORD.findall(text) for t in seqs[w]]; att = []
        with torch.no_grad(): lo = net(torch.tensor([i]), att)[0, -1]
        top = lo.softmax(-1).topk(5); print(text, '->', [(vocab[j], round(p, 3)) for p, j in zip(top.values.tolist(), top.indices.tolist())])
        ref.append({'text': text, 'ids': i, 'logits': lo.tolist(), 'attention': att})
    (ROOT / 'tests/fixtures').mkdir(exist_ok=True)
    (ROOT / 'tests/fixtures/mini-reference.json').write_text(json.dumps(ref, separators=(',', ':')))

if __name__ == '__main__': main(int(sys.argv[1]) if len(sys.argv) > 1 else 12000)
