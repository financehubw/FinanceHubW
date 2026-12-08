"""Translate a long-form script's narration into subtitle files (longform/<name>/subs_<lang>.json), one entry per scene.

Indian languages use IndicTrans2 (AI4Bharat, MIT licence); other languages use M2M-100 (Meta, MIT licence).
Both run free on a CPU. Hindi is translated by hand and is never overwritten.
    python longform/tools/translate_subs.py cboi
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

import torch

INDIC = {"hi": "hin_Deva", "bn": "ben_Beng", "gu": "guj_Gujr", "kn": "kan_Knda", "ml": "mal_Mlym", "mr": "mar_Deva",
         "pa": "pan_Guru", "ta": "tam_Taml", "te": "tel_Telu", "ur": "urd_Arab", "or": "ory_Orya"}
GLOBAL = ["es", "ar", "fr", "pt", "id", "de", "ru", "ja"]


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]


def indic(texts_by_scene, tgt):
    from IndicTransToolkit.processor import IndicProcessor
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    name = "ai4bharat/indictrans2-en-indic-dist-200M"
    if not hasattr(indic, "m"):
        import time
        for _try in range(5):   # the Hub sometimes answers 401/429 to anonymous runners; wait and retry
            try:
                AutoTokenizer.from_pretrained(name, trust_remote_code=True); break
            except Exception as e:
                print("hub retry", _try, e, flush=True); time.sleep(30 * (_try + 1))
        indic.tok = AutoTokenizer.from_pretrained(name, trust_remote_code=True)
        indic.m = AutoModelForSeq2SeqLM.from_pretrained(name, trust_remote_code=True).eval()
        indic.ip = IndicProcessor(inference=True)
    out = []
    for text in texts_by_scene:
        ss = sentences(text)
        b = indic.ip.preprocess_batch(ss, src_lang="eng_Latn", tgt_lang=tgt)
        enc = indic.tok(b, truncation=True, padding="longest", return_tensors="pt")
        with torch.no_grad():
            g = indic.m.generate(**enc, max_length=min(256, int(enc['input_ids'].shape[1] * 2.5) + 16), num_beams=4,
                                 no_repeat_ngram_size=4, repetition_penalty=1.15)  # stops the looping seen in gu/kn
        dec = indic.tok.batch_decode(g, skip_special_tokens=True, clean_up_tokenization_spaces=True)
        out.append(" ".join(indic.ip.postprocess_batch(dec, lang=tgt)))
    return out


def m2m(texts_by_scene, tgt):
    from transformers import M2M100ForConditionalGeneration, M2M100Tokenizer
    if not hasattr(m2m, "m"):
        m2m.tok = M2M100Tokenizer.from_pretrained("facebook/m2m100_418M"); m2m.tok.src_lang = "en"
        m2m.m = M2M100ForConditionalGeneration.from_pretrained("facebook/m2m100_418M").eval()
    out = []
    for text in texts_by_scene:
        ss = sentences(text)
        enc = m2m.tok(ss, return_tensors="pt", padding=True, truncation=True)
        with torch.no_grad():
            g = m2m.m.generate(**enc, forced_bos_token_id=m2m.tok.get_lang_id(tgt), num_beams=4, max_length=min(256, int(enc['input_ids'].shape[1] * 2.5) + 16),
                               no_repeat_ngram_size=4, repetition_penalty=1.15)
        out.append(" ".join(m2m.tok.batch_decode(g, skip_special_tokens=True)))
    return out


def main(name, langs):
    root = Path(__file__).resolve().parents[1] / name
    spec = importlib.util.spec_from_file_location("s", root / "script.py"); mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    texts = [say for _, say in mod.SCENES]
    for lang in langs:
        try:
            tr = indic(texts, INDIC[lang]) if lang in INDIC else m2m(texts, lang)
        except Exception as e:
            if lang not in INDIC:
                raise
            print("IndicTrans2 failed, using M2M-100:", lang, e); tr = m2m(texts, lang)
        (root / f"subs_{lang}.json").write_text(json.dumps(tr, ensure_ascii=False, indent=0), encoding="utf-8")
        print("done", lang, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2].split(",") if len(sys.argv) > 2 else list(INDIC) + GLOBAL)
