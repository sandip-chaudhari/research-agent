from status import check_status

DOCS = {"tool": "search_docs", "args": {"query": "domain randomization"},
        "result": '[1] dan25a.pdf, pages 4-5, section "3 Approach"\nWe randomize friction across 12 settings.'}
VIDEO = {"tool": "search_videos", "args": {"query": "joint state reader"},
         "result": "Video: Take Control of your Robot in Isaac Sim - Real2Sim Tutorial\n"
                   "[01:04](https://youtu.be/VChG0cn05_0?t=64) 2 joint state reader and then connect it"}
WEB = {"tool": "search_web", "args": {"query": "isaac lab release"},
       "result": "Isaac Lab 2.3\nhttps://example.com/isaac-lab\nReleased in 2026."}
EMPTY = {"tool": "search_videos", "args": {"query": "gripper"}, "result": "No video moments found."}
ERRORED = {"tool": "search_web", "args": {"query": "x"}, "result": "Search error: Timeout"}


def test_done_when_every_citation_quote_and_number_is_in_a_step_result():
    answer = ('X-SIM randomizes friction across 12 settings (dan25a.pdf, page 5). In the Real2Sim tutorial the '
              'speaker says "2 joint state reader and then connect it" ([01:04](https://youtu.be/VChG0cn05_0?t=64)).')

    status, _ = check_status(answer, [DOCS, VIDEO])

    assert status == "done"


def test_partial_when_one_citation_is_not_in_any_step_result():
    answer = "Isaac Lab 2.3 shipped (https://example.com/isaac-lab), see also https://example.com/made-up."

    status, reason = check_status(answer, [WEB])

    assert status == "partial"
    assert "https://example.com/made-up" in reason


def test_partial_when_a_page_is_cited_outside_the_pages_the_passage_spans():
    answer = "Friction is randomized (dan25a.pdf, page 5; dan25a.pdf, page 9)."

    assert check_status(answer, [DOCS])[0] == "partial"


def test_partial_when_a_quote_is_not_word_for_word():
    answer = ('The speaker says "a joint state reader then connects it" '
              "([01:04](https://youtu.be/VChG0cn05_0?t=64)).")

    status, reason = check_status(answer, [VIDEO])

    assert status == "partial"
    assert "a joint state reader then connects it" in reason


def test_partial_when_a_number_is_not_in_any_step_result():
    answer = "Friction is randomized across 15 settings (dan25a.pdf, page 4)."

    assert check_status(answer, [DOCS])[0] == "partial"


def test_partial_when_a_step_came_back_empty():
    answer = "Friction is randomized across 12 settings (dan25a.pdf, page 4)."

    assert check_status(answer, [DOCS, EMPTY])[0] == "partial"


def test_partial_when_a_step_errored():
    answer = "Friction is randomized across 12 settings (dan25a.pdf, page 4)."

    assert check_status(answer, [DOCS, ERRORED])[0] == "partial"


def test_failed_when_no_tool_was_called():
    assert check_status("Domain randomization helps (dan25a.pdf, page 4).", [])[0] == "failed"


def test_failed_when_no_citation_checks_out():
    answer = "Friction is randomized (made_up.pdf, page 2), see https://example.com/nowhere."

    assert check_status(answer, [DOCS])[0] == "failed"


def test_failed_when_the_answer_cites_nothing():
    assert check_status("Domain randomization helps a lot.", [DOCS])[0] == "failed"


def test_failed_when_the_assistant_says_it_could_not_find_the_answer():
    answer = "I could not find anything about gripper torque limits in your documents or videos."

    assert check_status(answer, [DOCS, EMPTY])[0] == "failed"


def test_a_moment_link_with_the_wrong_second_does_not_check_out():
    answer = 'The speaker says "2 joint state reader and then connect it" (https://youtu.be/VChG0cn05_0?t=6).'

    status, reason = check_status(answer, [VIDEO])

    assert status == "failed"
    assert "https://youtu.be/VChG0cn05_0?t=6" in reason


def test_a_page_range_counts_only_if_it_lies_within_a_returned_passage():
    answer = "Friction is randomized across 12 settings (dan25a.pdf, pages 4-9)."

    assert check_status(answer, [DOCS])[0] == "failed"


def test_numbers_and_quotes_are_checked_across_the_lines_of_a_result():
    passage = {"tool": "search_docs", "args": {"query": "gap"},
               "result": "[1] a.pdf, page 3\nThe arm's reach is fixed.\n0.5 m separates the camera and the arm."}
    answer = 'The camera sits 0.5 m away (a.pdf, page 3): "The arm\'s reach is fixed."'

    assert check_status(answer, [passage])[0] == "done"
