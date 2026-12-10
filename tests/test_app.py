from castmate.app import MainWindow


def test_main_window(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    assert window.windowTitle() == "CastMate"
    assert window.width() == 1000
    assert window.height() == 700