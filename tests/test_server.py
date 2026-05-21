from unittest.mock import patch


def test_arbiter_page_returns_200(client):
    response = client.get('/arbiter')
    assert response.status_code == 200


def test_arbiter_chat_returns_400_for_empty_message(client):
    response = client.post('/arbiter/chat', json={'message': ''})
    assert response.status_code == 400


def test_arbiter_chat_returns_400_for_missing_message(client):
    response = client.post('/arbiter/chat', json={})
    assert response.status_code == 400


def test_arbiter_chat_returns_response(client):
    with patch('arbiter.session_chat') as mock_chat:
        mock_chat.return_value = ('test-session-id', 'The Charter says...')
        response = client.post(
            '/arbiter/chat',
            json={'message': 'What does the Charter say?'},
        )

    assert response.status_code == 200
    data = response.get_json()
    assert data['session_id'] == 'test-session-id'
    assert data['response'] == 'The Charter says...'


def test_arbiter_chat_passes_session_id(client):
    with patch('arbiter.session_chat') as mock_chat:
        mock_chat.return_value = ('existing-id', 'Response')
        client.post(
            '/arbiter/chat',
            json={'message': 'Question', 'session_id': 'existing-id'},
        )

    mock_chat.assert_called_once_with('existing-id', 'Question')


def test_arbiter_chat_returns_500_on_error(client):
    with patch('arbiter.session_chat') as mock_chat:
        mock_chat.side_effect = Exception('API error')
        response = client.post('/arbiter/chat', json={'message': 'Question'})

    assert response.status_code == 500
    data = response.get_json()
    assert 'error' in data
