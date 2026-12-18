import asyncio, json
from dataclasses import dataclass, field
import tiktoken
ORDERS={'1001':{'status':'shipped','eta':'2026-12-20'},'1002':{'status':'processing','eta':'2026-12-22'}}
CUSTOMERS={'C001':{'name':'Asha','tier':'gold'},'C002':{'name':'Ravi','tier':'standard'}}
def get_order_status(order_id:str):
    if not isinstance(order_id,str) or not order_id.strip(): raise ValueError('order_id must be a non-empty string')
    if order_id not in ORDERS: raise LookupError(f'Order {order_id} not found')
    return {'order_id':order_id,**ORDERS[order_id]}
def get_customer(customer_id:str):
    if not isinstance(customer_id,str) or not customer_id.strip(): raise ValueError('customer_id must be a non-empty string')
    if customer_id not in CUSTOMERS: raise LookupError(f'Customer {customer_id} not found')
    return {'customer_id':customer_id,**CUSTOMERS[customer_id]}
def calculate_discount(amount:float,percent:float):
    if isinstance(amount,bool) or not isinstance(amount,(int,float)) or amount<0: raise ValueError('amount must be non-negative')
    if isinstance(percent,bool) or not isinstance(percent,(int,float)) or not 0<=percent<=100: raise ValueError('percent must be between 0 and 100')
    discount=round(amount*percent/100,2)
    return {'original_amount':round(amount,2),'discount_percent':percent,'discount':discount,'final_amount':round(amount-discount,2)}
SCHEMAS=[
 {'type':'function','function':{'name':'get_order_status','description':'Get the shipping status and estimated delivery date for an order.','parameters':{'type':'object','properties':{'order_id':{'type':'string','description':'Order reference, for example 1001.'}},'required':['order_id'],'additionalProperties':False}}},
 {'type':'function','function':{'name':'get_customer','description':'Get customer name and membership tier from a customer ID.','parameters':{'type':'object','properties':{'customer_id':{'type':'string','description':'Customer reference, for example C001.'}},'required':['customer_id'],'additionalProperties':False}}},
 {'type':'function','function':{'name':'calculate_discount','description':'Calculate discount value and final amount for a percentage discount.','parameters':{'type':'object','properties':{'amount':{'type':'number','minimum':0},'percent':{'type':'number','minimum':0,'maximum':100}},'required':['amount','percent'],'additionalProperties':False}}}
]
FUNCTIONS={'get_order_status':get_order_status,'get_customer':get_customer,'calculate_discount':calculate_discount}
def execute_tool(name,arguments):
    try:
        args=json.loads(arguments) if isinstance(arguments,str) else arguments
        if not isinstance(args,dict): raise ValueError('Arguments must be an object')
        fn=FUNCTIONS.get(name)
        if fn is None: return {'error':f'Unknown tool: {name}'}
        return fn(**args)
    except (TypeError,ValueError,LookupError,json.JSONDecodeError) as exc: return {'error':str(exc)}
async def execute_round(calls):
    async def run(call):
        result=await asyncio.to_thread(execute_tool,call['name'],call.get('arguments','{}'))
        return {'tool_call_id':call['id'],'role':'tool','name':call['name'],'content':json.dumps(result)}
    return await asyncio.gather(*(run(c) for c in calls))
async def tool_loop(messages,model_request,max_rounds=5):
    history=list(messages)
    for _ in range(max_rounds):
        response=await model_request(history,SCHEMAS); msg=response.choices[0].message
        calls=getattr(msg,'tool_calls',None)
        if not calls: return {'answer':msg.content or '', 'messages':history}
        history.append(msg.model_dump(exclude_none=True))
        round_calls=[{'id':c.id,'name':c.function.name,'arguments':c.function.arguments} for c in calls]
        history.extend(await execute_round(round_calls))
    return {'answer':'Tool round limit reached.','messages':history}
def tokens(text):
    try: enc=tiktoken.encoding_for_model('gpt-4o-mini')
    except KeyError: enc=tiktoken.get_encoding('cl100k_base')
    return len(enc.encode(text))
@dataclass
class Conversation:
    system_prompt:str
    messages:list=field(default_factory=list)
    summary:str=''
    system_budget:int=500
    history_budget:int=3000
    output_budget:int=1000
    def add(self,role,content):
        if role not in ('user','assistant'): raise ValueError('Unsupported role')
        self.messages.append({'role':role,'content':content})
    def build_messages(self):
        history=list(self.messages)
        while history and sum(tokens(m['content']) for m in history)>self.history_budget:
            old=history.pop(0)
            if old['role']=='user': self.summary=(self.summary+' '+old['content']).strip()
        system=self.system_prompt+'\nConversation summary: '+self.summary if self.summary else self.system_prompt
        while tokens(system)>self.system_budget and self.summary:
            self.summary=self.summary[:max(0,len(self.summary)-80)]
            system=self.system_prompt+'\nConversation summary: '+self.summary
        while history and sum(tokens(m['content']) for m in history)>self.history_budget: history.pop(0)
        return [{'role':'system','content':system}]+history
    def token_budget(self): return {'system':self.system_budget,'history':self.history_budget,'output':self.output_budget}
    def send(self,call): return call(self.build_messages(),max_tokens=self.output_budget)
def demo():
    c=Conversation('You are a company support assistant.',history_budget=3000)
    c.add('user','Remember my order reference is 1001 and my preferred name is Asha.')
    for i in range(14):
        c.add('assistant',('Helpful response with details. ')*80)
        c.add('user',f'Follow-up question {i+2}. '+('Additional background. '*80))
        c.build_messages()
    payload=c.build_messages(); combined=json.dumps(payload)+' '+c.summary
    print('Turn 15 history tokens:',sum(tokens(m['content']) for m in payload))
    print('Early order reference survives:', '1001' in combined)
    print('Early customer name survives:', 'Asha' in combined)
if __name__=='__main__': demo()
