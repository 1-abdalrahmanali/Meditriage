import os

import main as main_module


def test_full_console_session(feed_input, capsys):
    feed_input([
        "1", "Mona", "1,2", "130", "39", "86", "85", "50",
        "1", "Hany", "0", "75", "36.8", "98", "120", "80",
        "2", "3", "7", "4",
    ])
    main_module.main()
    out = capsys.readouterr().out
    assert "Patient added successfully!" in out
    assert out.index("Name: Mona") < out.index("Name: Hany")
    assert "Total Patients: 2" in out
    assert "Invalid choice" in out
    assert "Thank you for using MediTriage!" in out


def test_does_not_retrain_when_run_from_other_folder(feed_input, capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    feed_input(["4"])
    main_module.main()
    assert "No trained model found" not in capsys.readouterr().out


def test_ctrl_c_exits_cleanly(monkeypatch, capsys):
    def boom(prompt=""):
        raise KeyboardInterrupt
    monkeypatch.setattr("builtins.input", boom)
    main_module.run()  # must not raise


def test_end_of_input_exits_cleanly(monkeypatch):
    def eof(prompt=""):
        raise EOFError
    monkeypatch.setattr("builtins.input", eof)
    main_module.run()  # must not raise
