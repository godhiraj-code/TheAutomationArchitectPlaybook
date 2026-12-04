"""Chapter 12: completion, partial output, cancellation and a failed stream,
each in its own test, so a failure says which part broke."""

from labkit.business import ChatPage

FULL = "The capital of France is Paris."


def test_completed_stream(driver, base_url):
    page = ChatPage(driver, base_url).open(chunk_ms=50)
    page.ask()
    assert page.wait_until_finished() == "done"
    assert page.reply() == FULL


def test_partial_output_is_not_the_answer(driver, base_url):
    page = ChatPage(driver, base_url).open(chunk_ms=400)
    page.ask()
    partial = page.wait_for_words(2)
    assert FULL.startswith(partial) and partial != FULL
    assert page.wait_until_finished() == "done"


def test_cancelled_stream_keeps_partial_text(driver, base_url):
    page = ChatPage(driver, base_url).open(chunk_ms=400)
    page.ask()
    page.wait_for_words(2)
    page.stop()
    assert page.wait_until_finished() == "stopped"
    assert FULL.startswith(page.reply()) and page.reply() != FULL


def test_failed_stream_is_reported_as_an_error(driver, base_url):
    page = ChatPage(driver, base_url).open(chunk_ms=50, fail_after=3)
    page.ask()
    assert page.wait_until_finished() == "error"
    assert page.reply() == "The capital of"
