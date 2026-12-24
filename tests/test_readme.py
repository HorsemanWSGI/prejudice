import pathlib
import re
import textwrap


README = pathlib.Path(__file__).parent.parent / 'README.rst'


def test_examples(capsys):
    blocks = re.findall(
        r'^\.\. code-block:: python\n((?:\n|  .*\n)+)',
        README.read_text(), re.MULTILINE)
    assert len(blocks) == 3

    namespace = {'__name__': 'readme'}
    for block in blocks:
        exec(textwrap.dedent(block), namespace)

    assert capsys.readouterr().out.splitlines() == [
        'Expected text/plain, got application/json.',
        'Expected text/html, got application/json.',
        'Body is empty.',
        'Body is empty.',
    ]
