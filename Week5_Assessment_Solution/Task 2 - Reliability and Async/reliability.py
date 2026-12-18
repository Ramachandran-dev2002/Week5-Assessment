import asyncio, logging, time
from openai import AsyncOpenAI
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exponential, before_sleep_log
logging.basicConfig(level=logging.INFO); logger=logging.getLogger('llm_retry')
def should_retry(exc):
    code=getattr(exc,'status_code',None)
    return code==429 or (isinstance(code,int) and 500<=code<=599)
def with_retries(fn):
    return retry(retry=retry_if_exception(should_retry),wait=wait_exponential(multiplier=1,min=1,max=8),
                 stop=stop_after_attempt(5),before_sleep=before_sleep_log(logger,logging.WARNING),reraise=True)(fn)
@with_retries
def call_provider(call): return call()
async def ask(client,prompt):
    result=await client.chat.completions.create(model='gpt-4o-mini',messages=[{'role':'user','content':prompt}])
    return result.choices[0].message.content or ''
async def sequential(prompts,client):
    start=time.perf_counter(); out=[]
    for prompt in prompts:
        try: out.append(await ask(client,prompt))
        except Exception as exc: out.append({'error':str(exc)})
    return out,time.perf_counter()-start
async def parallel(prompts,client,limit=3):
    sem=asyncio.Semaphore(limit)
    async def one(prompt):
        async with sem:
            try: return await ask(client,prompt)
            except Exception as exc: return {'error':str(exc)}
    start=time.perf_counter(); out=await asyncio.gather(*(one(p) for p in prompts))
    return out,time.perf_counter()-start
async def main():
    client=AsyncOpenAI(); prompts=[f'Give one fact about topic {i}.' for i in range(10)]
    try:
        _,a=await sequential(prompts,client); _,b=await parallel(prompts,client,3)
        print(f'Sequential: {a:.2f}s | Parallel (limit 3): {b:.2f}s')
    finally: await client.close()
if __name__=='__main__': asyncio.run(main())
