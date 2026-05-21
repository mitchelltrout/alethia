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
