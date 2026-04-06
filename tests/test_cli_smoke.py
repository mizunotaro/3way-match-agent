from three_way_match_agent.cli import main



def test_cli_runs_sample() -> None:
    exit_code = main(["run-sample", "--input-dir", "tests/fixtures"])
    assert exit_code == 0
