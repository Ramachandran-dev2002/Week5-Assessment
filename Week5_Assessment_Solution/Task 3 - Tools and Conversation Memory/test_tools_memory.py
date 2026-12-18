import asyncio
from tools_memory import execute_tool, execute_round, Conversation

def test_unknown_order(): assert 'error' in execute_tool('get_order_status',{'order_id':'9999'})
def test_invalid_argument(): assert 'error' in execute_tool('calculate_discount',{'amount':10,'percent':150})
def test_unknown_tool(): assert 'error' in execute_tool('no_such_tool',{})
def test_invalid_json(): assert 'error' in execute_tool('get_customer','{bad')
def test_three_parallel_tool_calls_keep_ids():
    calls=[{'id':'a','name':'get_order_status','arguments':'{"order_id":"1001"}'},{'id':'b','name':'get_customer','arguments':'{"customer_id":"C001"}'},{'id':'c','name':'calculate_discount','arguments':'{"amount":100,"percent":10}'}]
    results=asyncio.run(execute_round(calls)); assert {x['tool_call_id'] for x in results}=={'a','b','c'}
def test_conversation_summarises_old_turns():
    c=Conversation('System',history_budget=100)
    c.add('user','My order is 1001 and my name is Asha.')
    for i in range(15): c.add('assistant','Long response. '*30); c.add('user','Follow-up. '*30); c.build_messages()
    assert '1001' in c.summary and 'Asha' in c.summary
