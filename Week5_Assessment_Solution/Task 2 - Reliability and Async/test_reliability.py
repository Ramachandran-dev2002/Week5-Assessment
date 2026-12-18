import pytest
from tenacity import Retrying, retry_if_exception, stop_after_attempt, wait_none
from reliability import should_retry
class ProviderError(Exception):
    def __init__(self,status_code): self.status_code=status_code
def test_retries_twice_then_succeeds():
    calls={'n':0}
    def request():
        calls['n']+=1
        if calls['n']<3: raise ProviderError(429)
        return 'ok'
    runner=Retrying(retry=retry_if_exception(should_retry),stop=stop_after_attempt(5),wait=wait_none(),reraise=True)
    assert runner(request)=='ok' and calls['n']==3
def test_401_is_not_retried():
    calls={'n':0}
    def request(): calls['n']+=1; raise ProviderError(401)
    runner=Retrying(retry=retry_if_exception(should_retry),stop=stop_after_attempt(5),wait=wait_none(),reraise=True)
    with pytest.raises(ProviderError): runner(request)
    assert calls['n']==1
def test_only_429_and_5xx_retry():
    assert should_retry(ProviderError(429)); assert should_retry(ProviderError(503))
    assert not should_retry(ProviderError(401)); assert not should_retry(ProviderError(400))
