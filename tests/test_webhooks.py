from typing import Any

from sendrelay import verify_webhook_signature


def test_an_unset_secret_is_never_valid() -> None:
    unset: Any = None  # what os.environ.get returns
    result = verify_webhook_signature("{}", "t=1761696000,v1=00", unset)
    assert not result.valid
    assert result.error == "Missing webhook secret"
