from roboto_hello.hello_node import make_greeting


def test_greeting_includes_count():
    assert make_greeting(3) == 'Hello from Roboto-chan #3'
