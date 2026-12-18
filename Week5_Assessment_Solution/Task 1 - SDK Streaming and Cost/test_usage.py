from task1_app.usage import count_tokens, calculate_cost
def test_token_count(): assert count_tokens([{'role':'user','content':'hello'}])>0
def test_cost(): assert calculate_cost(1000,1000)>0
