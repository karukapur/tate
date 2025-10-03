from tate.rules import infer_command

def test_conda_list():
    r = infer_command("anaconda environment list please")
    assert r and "env list" in r["command"]


def test_find_pdfs():
    r = infer_command("find all pdf files in home directory")
    assert r and "find ~" in r["command"] and "-iname '*.pdf'" in r["command"]


def test_disk_usage():
    r = infer_command("check disk space usage")
    assert r and r["command"].startswith("df -h")