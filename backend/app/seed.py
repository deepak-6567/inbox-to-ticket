from datetime import date, timedelta
from .extensions import db
from .models import Client, Email, Suggestion, Ticket
from .services.classifier import classify

CLIENTS=[
('Aarav Mehta','aarav@northstar.example','Northstar Consulting'),('Priya Sharma','priya@bluepeak.example','Bluepeak Finance'),('Rohan Iyer','rohan@greenfield.example','Greenfield Foods'),('Ananya Rao','ananya@vertex.example','Vertex Design'),('Vikram Nair','vikram@silverline.example','Silverline Logistics'),('Kavya Patel','kavya@brightpath.example','Brightpath Education'),('Arjun Menon','arjun@orbit.example','Orbit Technologies'),('Neha Kapoor','neha@willow.example','Willow Healthcare'),('Ishaan Das','ishaan@redwood.example','Redwood Retail'),('Meera Joshi','meera@clearwater.example','Clearwater Services')]
EMAILS=[
('aarav@northstar.example','Annual account statement','Please send me last year’s account statement by Friday. We need it for our audit.'),
('priya@bluepeak.example','Invoice copy needed','Could you share a copy of invoice INV-2048? Please send it by tomorrow.'),
('rohan@greenfield.example','Website login issue','I am unable to log in to the client portal. This is urgent because our team needs access today.'),
('ananya@vertex.example','Update billing address','Please update our billing address to 18 Lake Road, Bengaluru, effective immediately.'),
('vikram@silverline.example','Payment confirmation','We have completed payment for the March invoice. Please confirm receipt and send a receipt.'),
('kavya@brightpath.example','Schedule a review meeting','Can we schedule a meeting next week to discuss the quarterly service review?'),
('arjun@orbit.example','Contract document','Please send me the signed service agreement for our records.'),
('neha@willow.example','Incorrect account balance','The account balance shown in the portal seems incorrect. Please investigate and correct it.'),
('ishaan@redwood.example','Refund request','We were charged twice for order 7812. Please arrange a refund as soon as possible.'),
('meera@clearwater.example','Contact details change','Please change the primary contact email on our account to finance@clearwater.example.'),
('aarav@northstar.example','Re: Annual account statement','One more detail: please include the transaction breakdown with the annual statement.'),
('priya@bluepeak.example','Thank you','Thanks for sending the documents. Much appreciated.'),
('rohan@greenfield.example','Portal error persists','The login error is still happening after the password reset. Please investigate the same portal access issue.'),
('ananya@vertex.example','Project status update','Could you provide the latest project status report by 2026-12-28?'),
('vikram@silverline.example','No rush on the report','Please prepare the monthly delivery report when convenient; no rush.'),
('kavya@brightpath.example','Out of office','I am out of office until Monday and will respond when I return.'),
('arjun@orbit.example','Urgent certificate request','Please provide our compliance certificate immediately for a client review.'),
('neha@willow.example','Newsletter December','Sharing our December newsletter for your information. No response needed.'),
('unknown.sender@example.com','Request for account access','Please create an account and provide access to the customer portal today.'),
('ishaan@redwood.example','Invoice clarification','Could you explain the tax line on invoice INV-331? Please reply by Friday.'),
('meera@clearwater.example','Service request follow-up','Following up on our service request. Please let me know the expected completion date.'),
('aarav@northstar.example','Re: Statement format','The PDF format is perfect. Please keep the original statement request open until the breakdown is ready.')]

def seed_database():
    if Client.query.first(): return
    clients={}
    for name,email,company in CLIENTS:
        c=Client(name=name,email=email,company=company); db.session.add(c); clients[email]=c
    db.session.flush()
    # Add one existing ticket to demonstrate related-email handling.
    existing=Ticket(client_id=clients['rohan@greenfield.example'].id,title='Client portal login issue',request_type='Technical support',urgency='High',summary='Investigate the client portal login failure and restore access.',status='Open')
    db.session.add(existing); db.session.flush()
    for sender,subject,body in EMAILS:
        e=Email(sender=sender,subject=subject,body=body); db.session.add(e); db.session.flush()
        result=classify(e)
        s=Suggestion(email_id=e.id,classification=result['classification'],client_id=result.get('client').id if result.get('client') else None,request_type=result.get('request_type'),urgency=result.get('urgency'),due_date=result.get('due_date'),summary=result.get('summary'),reason=result.get('reason'),related_ticket_id=result.get('related_ticket').id if result.get('related_ticket') else None)
        db.session.add(s)
        e.client=result.get('client')
        e.status='no_action' if result['classification']=='no_action' else 'pending'
    db.session.commit()
