import arbiter


def test_strip_html_removes_tags():
    assert arbiter._strip_html('<p>Hello <strong>world</strong></p>') == 'Hello world'


def test_strip_html_skips_script_content():
    result = arbiter._strip_html('<p>Text</p><script>var x = 1;</script>')
    assert 'var x' not in result
    assert 'Text' in result


def test_strip_html_skips_style_content():
    result = arbiter._strip_html('<style>body { color: red; }</style><p>Content</p>')
    assert 'color' not in result
    assert 'Content' in result


def test_strip_html_collapses_whitespace():
    assert arbiter._strip_html('<p>  Lots   of   spaces  </p>') == 'Lots of spaces'


def test_doc_corpus_is_nonempty():
    assert len(arbiter._DOC_CORPUS) > 1000


def test_doc_corpus_contains_charter_content():
    assert 'Charter' in arbiter._DOC_CORPUS


def test_doc_corpus_contains_section_headers():
    assert '===' in arbiter._DOC_CORPUS


from unittest.mock import MagicMock, patch


def test_session_chat_returns_response():
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text='The Charter states...')]

    with patch('arbiter._get_client') as mock_get_client:
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        mock_client.messages.create.return_value = mock_response

        session = arbiter.ArbitrSession()
        result = session.chat('Is this allowed?')

    assert result == 'The Charter states...'


def test_session_chat_appends_to_history():
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text='Analysis here')]

    with patch('arbiter._get_client') as mock_get_client:
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        mock_client.messages.create.return_value = mock_response

        session = arbiter.ArbitrSession()
        session.chat('Question one')

    assert session.history == [
        {'role': 'user', 'content': 'Question one'},
        {'role': 'assistant', 'content': 'Analysis here'},
    ]


def test_session_chat_sends_full_history_to_api():
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text='Follow-up answer')]

    with patch('arbiter._get_client') as mock_get_client:
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        mock_client.messages.create.return_value = mock_response

        session = arbiter.ArbitrSession()
        session.history = [
            {'role': 'user', 'content': 'First question'},
            {'role': 'assistant', 'content': 'First answer'},
        ]
        session.chat('Second question')

    messages_sent = mock_client.messages.create.call_args.kwargs['messages']
    assert len(messages_sent) == 3
    assert messages_sent[0]['content'] == 'First question'
    assert messages_sent[2]['content'] == 'Second question'
