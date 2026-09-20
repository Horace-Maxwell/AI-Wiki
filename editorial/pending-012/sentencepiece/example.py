"""Train real SentencePiece 0.2.1 models on an explicitly synthetic corpus."""
import io
import json
import sentencepiece as spm

CORPUS = ["AI lab", "AI labs", "a small lab", "a small model", "models learn",
          "AI 学习", "模型学习", "学习模型", "ＡI  lab", "AI   lab", "lab AI", "模型 lab"]


def train(model_type="unigram", preserve=False):
    if model_type not in {"unigram", "bpe"}:
        raise ValueError("Choose unigram or bpe")
    model = io.BytesIO()
    spm.SentencePieceTrainer.train(
        sentence_iterator=iter(CORPUS * 4), model_writer=model,
        model_type=model_type, vocab_size=48, character_coverage=1.0,
        normalization_rule_name="identity" if preserve else "nmt_nfkc",
        remove_extra_whitespaces=not preserve, add_dummy_prefix=True,
        shuffle_input_sentence=False, input_sentence_size=0, num_threads=1,
        hard_vocab_limit=False, byte_fallback=False, minloglevel=2)
    return spm.SentencePieceProcessor(model_proto=model.getvalue()), model.getvalue()


def inspect(processor, text):
    ids = processor.encode(text, out_type=int)
    return dict(text=text, normalized=processor.normalize(text),
                pieces=processor.encode(text, out_type=str), ids=ids,
                decoded=processor.decode(ids),
                unknowns=sum(i == processor.unk_id() for i in ids))


def demo():
    if spm.__version__ != "0.2.1":
        raise RuntimeError("This example was verified with sentencepiece==0.2.1")
    rows = {}
    for name, kind, preserve in [("unigram", "unigram", False),
                                 ("identity", "unigram", True),
                                 ("bpe", "bpe", False)]:
        processor, model = train(kind, preserve)
        restored = spm.SentencePieceProcessor(model_proto=model)
        row = inspect(processor, "ＡI  lab")
        row.update(vocabulary=processor.get_piece_size(),
                   reloaded_ids_equal=restored.encode("ＡI  lab") == row["ids"])
        rows[name] = row
    processor, _ = train()
    return dict(version=spm.__version__, training_sentences=len(CORPUS) * 4,
                models=rows, unseen=inspect(processor, "AI 雪"),
                character_baseline=list("ＡI  lab"))


if __name__ == "__main__":
    print(json.dumps(demo(), ensure_ascii=False, indent=2))
