"""The service account token is re-read from its file, not cached for the life of the process."""
import kube


def test_file_token_is_read_on_every_use(tmp_path, monkeypatch):
    (tmp_path / "namespace").write_text("ns\n")
    f = tmp_path / "token"
    f.write_text("first\n")
    monkeypatch.setattr(kube, "SA_DIR", tmp_path)
    c = kube.KubeClient(host="https://k", ca_file=None, insecure=True)
    assert c.token == "first"
    f.write_text("second\n")  # the kubelet rotated the projected token
    assert c.token == "second"


def test_explicit_token_wins(tmp_path, monkeypatch):
    (tmp_path / "namespace").write_text("ns")
    (tmp_path / "token").write_text("from-file")
    monkeypatch.setattr(kube, "SA_DIR", tmp_path)
    assert kube.KubeClient(host="https://k", token="given", insecure=True).token == "given"
