import pytest

from lib_utils.gmail import GmailConfigError, client, notify_me, send, send_mail


@pytest.fixture
def sent(monkeypatch):
    """Remplace le serveur SMTP : aucun mail ne part."""
    messages = []

    class FakeServer:
        def __enter__(self): return self
        def __exit__(self, *_args): pass
        def send_message(self, msg): messages.append(msg)

    monkeypatch.setenv("GMAIL_ADDRESS", "me@example.com")
    monkeypatch.setenv("GMAIL_APP_PASSWORD", "secret")
    monkeypatch.delenv("GMAIL_NOTIFY_TO", raising=False)
    monkeypatch.setattr(send, "get_smtp_connection", FakeServer)
    return messages


def test_send_mail_html_with_attachment(sent, tmp_path):
    file = tmp_path / "rapport.pdf"
    file.write_bytes(b"pdf")
    send_mail(["a@x.com", "b@x.com"], "Été", "<b>ok</b>", html=True, attachments=[file])
    assert sent[0]["To"] == "a@x.com, b@x.com"
    assert sent[0]["Subject"] == "Été"
    assert "<b>ok</b>" in sent[0].get_body(("html",)).get_content()
    assert [a.get_filename() for a in sent[0].iter_attachments()] == ["rapport.pdf"]


def test_notify_me_defaults_to_own_address(sent):
    notify_me("Salut", "ok")
    assert sent[0]["To"] == "me@example.com"


def test_missing_attachment(sent):
    with pytest.raises(FileNotFoundError):
        send_mail("a@x.com", "x", "y", attachments=["absent.pdf"])
    assert sent == []


def test_missing_credentials(monkeypatch):
    monkeypatch.delenv("GMAIL_ADDRESS", raising=False)
    with pytest.raises(GmailConfigError):
        client.get_credentials()
