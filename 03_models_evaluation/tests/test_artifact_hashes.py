"""Git line-ending conversion must not invalidate reproducible text artifacts."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from artifact_hashes import canonical_text_sha256, text_sha256, selected_parameters_sha256


def test_lf_and_crlf_have_same_text_fingerprint():
    assert canonical_text_sha256(b"a,b\n1,2\n")==canonical_text_sha256(b"a,b\r\n1,2\r\n")


def test_numeric_content_change_invalidates_fingerprint():
    assert canonical_text_sha256(b"a,b\n1,2\n")!=canonical_text_sha256(b"a,b\n1,3\n")


def test_file_fingerprint_survives_git_style_checkout(tmp_path):
    p=tmp_path/"sample.csv"
    p.write_bytes(b"x\n1\n")
    before=text_sha256(p)
    p.write_bytes(b"x\r\n1\r\n")
    assert text_sha256(p)==before


def test_frozen_model_decisions_exclude_cache_metadata_only():
    config={"selected":{"y_t15":{"history":24}},"candidates":[],"max_epochs":70,"threshold_objective":"both"}
    before=selected_parameters_sha256(config)
    config["search_code_sha256"]="new serialization signature"
    assert selected_parameters_sha256(config)==before
    config["selected"]["y_t15"]["history"]=8
    assert selected_parameters_sha256(config)!=before
