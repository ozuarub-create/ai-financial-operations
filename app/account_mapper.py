RULES=[('paper','6100 Office Supplies'),('printer','6100 Office Supplies'),('software','6200 Software'),('maintenance','6300 Maintenance'),('cleaning','6400 Cleaning Services')]

def suggest_account(description):
    d=(description or '').lower()
    for k,a in RULES:
        if k in d: return {'account':a,'confidence':0.9,'reason':f'keyword:{k}'}
    return {'account':None,'confidence':0.0,'reason':'no supported mapping'}
