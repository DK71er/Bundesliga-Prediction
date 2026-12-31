import main as cli


def test_parser_supports_all_commands() -> None:
    parser = cli.build_parser()
    for command in ("prep", "fixtures", "evaluate", "tune", "predict"):
        assert parser.parse_args([command]).command == command

    args = parser.parse_args(["predict", "--refresh-data", "--matchday", "2", "--season", "2027"])
    assert (args.refresh_data, args.matchday, args.season) == (True, 2, 2027)


def test_no_arguments_means_predict(monkeypatch) -> None:
    calls = []
    monkeypatch.setattr(cli, "run_prediction", lambda matchday: calls.append(matchday))
    cli.main([])
    assert calls == [1]
