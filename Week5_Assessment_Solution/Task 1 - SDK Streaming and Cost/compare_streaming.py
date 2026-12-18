import time
from task1_app.providers import ask_openai, stream_openai
prompt='Explain why streaming improves perceived response time.'
start=time.perf_counter(); result=ask_openai(prompt); nonstream=time.perf_counter()-start
start=time.perf_counter(); first=next(iter(stream_openai(prompt)),None); first_token=time.perf_counter()-start
print(f'Non-streaming response time: {nonstream:.2f}s')
print(f'Streaming time to first token: {first_token:.2f}s')
print('First chunk:',first)
