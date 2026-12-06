

def test_extract_file_works(run_cli, assert_output, tmp_path):
    expected = "00:00:0c:00:00:01"
    source = tmp_path / "capture.txt"
    source.write_text(f"Device: {expected}\n", encoding="utf-8")

    result = run_cli("extract", "-f", str(source))
    assert_output(result, expected)
