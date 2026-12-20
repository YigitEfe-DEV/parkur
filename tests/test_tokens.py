import asyncio

from tokenizers import Tokenizer, models, pre_tokenizers, trainers

from parkur import tokens


def test_pieces_rebuild_the_text():
    t = Tokenizer(models.BPE())
    t.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    t.train_from_iterator(["merhaba"], trainers.BpeTrainer(vocab_size=300, initial_alphabet=pre_tokenizers.ByteLevel.alphabet()))
    tokens._cache["a/b"] = t
    text = "Çay şöyle 👩\nbitti"
    r = asyncio.run(tokens.split("a/b", text))
    assert "".join(r["pieces"]) == text
    assert r["count"] == len(r["pieces"]) > 10
