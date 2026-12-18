import json, threading
from datetime import date, datetime, timezone
from pathlib import Path
import tiktoken
from .config import INPUT_PRICE_PER_1M, OUTPUT_PRICE_PER_1M
LOG=Path(__file__).resolve().parents[1]/'usage.jsonl'
LOCK=threading.Lock()
def count_tokens(messages, model='gpt-4o-mini'):
    try: enc=tiktoken.encoding_for_model(model)
    except KeyError: enc=tiktoken.get_encoding('cl100k_base')
    total=2
    for msg in messages:
        total+=4
        for value in msg.values():
            if isinstance(value,str): total+=len(enc.encode(value))
    return total
def calculate_cost(prompt_tokens, completion_tokens):
    return (prompt_tokens*INPUT_PRICE_PER_1M+completion_tokens*OUTPUT_PRICE_PER_1M)/1_000_000
def record_usage(model,prompt_tokens,completion_tokens):
    row={'timestamp':datetime.now(timezone.utc).isoformat(),'date':date.today().isoformat(),'model':model,
         'prompt_tokens':int(prompt_tokens),'completion_tokens':int(completion_tokens),
         'total_tokens':int(prompt_tokens+completion_tokens),
         'cost':calculate_cost(prompt_tokens,completion_tokens)}
    with LOCK, LOG.open('a',encoding='utf-8') as f: f.write(json.dumps(row)+'\n')
    return row
def today_usage():
    p=c=0; cost=0.0; today=date.today().isoformat()
    if LOG.exists():
        with LOCK, LOG.open(encoding='utf-8') as f:
            for line in f:
                try: row=json.loads(line)
                except json.JSONDecodeError: continue
                if row.get('date')==today:
                    p+=int(row.get('prompt_tokens',0)); c+=int(row.get('completion_tokens',0)); cost+=float(row.get('cost',0))
    return {'date':today,'prompt_tokens':p,'completion_tokens':c,'total_tokens':p+c,'total_cost':round(cost,8)}
