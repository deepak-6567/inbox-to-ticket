import re
from datetime import date, timedelta
from dateutil import parser
from ..models import Client, Ticket

NO_ACTION = [('thank you','Acknowledgement only; no work was requested.'),('thanks','Acknowledgement only; no work was requested.'),('newsletter','Newsletter or general information; no client work was requested.'),('out of office','Automatic out-of-office message; no work was requested.'),('just checking in','No specific action or deliverable was requested.')]
TYPE_RULES = {
 'Account statement':['statement','account balance','account summary'], 'Invoice':['invoice','billing','bill'],
 'Document request':['send me','please send','copy of','certificate','contract','document'],
 'Payment':['payment','paid','remittance','refund'], 'Account update':['update my','change my','correct my','address change','contact details'],
 'Technical support':['error','not working','unable to','login','access issue','bug'], 'Meeting / consultation':['meeting','schedule a call','appointment','discuss'],
 'General request':['please','could you','can you','need you to','kindly']}

def classify(email):
    sender=email.sender.lower().strip(); client=Client.query.filter(db_lower(Client.email)==sender).first()
    text=f'{email.subject} {email.body}'.lower()
    if not client:
        return dict(classification='unknown_client', client=None, reason='Sender email is not present in the registered client list.')
    for phrase, reason in NO_ACTION:
        if phrase in text and (phrase == 'newsletter' or 'no response needed' in text or not re.search(r'\b(please|need|send|prepare|update|fix|provide|request|investigate|arrange|change|create)\b', text)):
            return dict(classification='no_action',client=client,reason=reason)
    request_type=next((kind for kind,words in TYPE_RULES.items() if any(w in text for w in words)),'General request')
    urgency='High' if any(w in text for w in ['urgent','asap','immediately','today','critical']) else 'Low' if any(w in text for w in ['when convenient','no rush','next month']) else 'Medium'
    due_date=None
    m=re.search(r'\b(\d{4}-\d{2}-\d{2})\b',text)
    if m:
        try: due_date=parser.parse(m.group(1)).date()
        except ValueError: pass
    if not due_date:
        for phrase,days in [('tomorrow',1),('today',0),('by friday',5),('by monday',3),('next week',7),('by end of week',5)]:
            if phrase in text: due_date=date.today()+timedelta(days=days); break
    summary=re.sub(r'\s+',' ',email.body).strip()
    summary=summary[:155].rsplit(' ',1)[0]+'…' if len(summary)>155 else summary
    # Match an open ticket from the same client using meaningful subject/body terms.
    words={w for w in re.findall(r'[a-z]{4,}',email.subject.lower()) if w not in {'please','could','your','from','with','this','that'}}
    candidates=Ticket.query.filter_by(client_id=client.id).filter(Ticket.status.in_(['Open','In progress'])).all()
    best=None; best_score=0
    for ticket in candidates:
        tw=set(re.findall(r'[a-z]{4,}',(ticket.title+' '+ticket.summary).lower()))
        score=len(words & tw)/max(1,len(words | tw))
        if score>best_score: best,best_score=ticket,score
    if best and best_score>=0.22:
        return dict(classification='follow_up',client=client,request_type=request_type,urgency=urgency,due_date=due_date,summary=summary,reason='This email appears related to an existing open request.',related_ticket=best)
    return dict(classification='ticket',client=client,request_type=request_type,urgency=urgency,due_date=due_date,summary=summary,reason='Actionable request identified.')

# SQL expression helper avoids case-sensitive email matching differences across databases.
from sqlalchemy import func
def db_lower(column): return func.lower(column)
