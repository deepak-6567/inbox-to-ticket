from flask import Blueprint, jsonify, request
from datetime import date
from sqlalchemy import or_
from ..extensions import db
from ..models import Client, Email, Suggestion, Ticket
from ..services.classifier import classify
api=Blueprint('api',__name__)

def error(message,code=400): return jsonify({'error':message}),code

@api.get('/dashboard')
def dashboard():
    return jsonify({'emails':Email.query.count(),'pending':Email.query.filter_by(status='pending').count(),'approved':Email.query.filter_by(status='approved').count(),'rejected':Email.query.filter_by(status='rejected').count(),'no_action':Suggestion.query.filter_by(classification='no_action').count(),'unknown':Suggestion.query.filter_by(classification='unknown_client').count(),'tickets':Ticket.query.count(),'high_priority':Ticket.query.filter_by(urgency='High').count()})

@api.get('/emails')
def emails():
    q=Email.query
    status=request.args.get('status'); kind=request.args.get('classification'); search=request.args.get('search','').strip()
    if status: q=q.filter(Email.status==status)
    if search: q=q.filter(or_(Email.subject.ilike(f'%{search}%'),Email.sender.ilike(f'%{search}%'),Email.body.ilike(f'%{search}%')))
    items=q.order_by(Email.received_at.desc()).all()
    if kind: items=[e for e in items if e.suggestion and e.suggestion.classification==kind]
    return jsonify([e.to_dict() for e in items])

@api.get('/emails/<int:email_id>')
def email_detail(email_id):
    e=Email.query.get_or_404(email_id); return jsonify(e.to_dict())

@api.post('/emails')
def create_email():
    data=request.get_json(silent=True) or {}
    for field in ['sender','subject','body']:
        if not isinstance(data.get(field),str) or not data[field].strip(): return error(f'{field} is required')
    e=Email(sender=data['sender'].strip().lower(),subject=data['subject'].strip(),body=data['body'].strip()); db.session.add(e); db.session.flush()
    r=classify(e); s=Suggestion(email_id=e.id,classification=r['classification'],client_id=r.get('client').id if r.get('client') else None,request_type=r.get('request_type'),urgency=r.get('urgency'),due_date=r.get('due_date'),summary=r.get('summary'),reason=r.get('reason'),related_ticket_id=r.get('related_ticket').id if r.get('related_ticket') else None)
    e.client=r.get('client'); e.status='no_action' if r['classification']=='no_action' else 'pending'; db.session.add(s); db.session.commit(); return jsonify(e.to_dict()),201

@api.put('/suggestions/<int:suggestion_id>')
def update_suggestion(suggestion_id):
    s=Suggestion.query.get_or_404(suggestion_id); data=request.get_json(silent=True) or {}
    for key in ['request_type','urgency','summary','reason']:
        if key in data: setattr(s,key,data[key])
    if 'client_id' in data:
        c=Client.query.get(data['client_id'])
        if not c: return error('Selected client does not exist')
        s.client=c; s.email.client=c
        if s.classification=='unknown_client': s.classification='ticket'
    if 'due_date' in data:
        try: s.due_date=date.fromisoformat(data['due_date']) if data['due_date'] else None
        except ValueError: return error('due_date must use YYYY-MM-DD')
    if s.urgency and s.urgency not in ['Low','Medium','High']: return error('urgency must be Low, Medium or High')
    db.session.commit(); return jsonify(s.email.to_dict())

@api.post('/emails/<int:email_id>/approve')
def approve_email(email_id):
    e=Email.query.get_or_404(email_id); s=e.suggestion
    if not s: return error('No suggestion exists for this email')
    if e.status!='pending': return error('Only pending emails can be approved')
    if s.classification=='unknown_client': return error('Assign a registered client before approval')
    if s.classification=='no_action': return error('No-action emails cannot become tickets')
    if not s.client_id or not s.request_type or not s.summary: return error('Client, request type and summary are required')
    if s.classification=='follow_up' and s.related_ticket_id:
        e.status='approved'; db.session.commit(); return jsonify({'message':'Email added to the existing ticket.','ticket':Ticket.query.get(s.related_ticket_id).to_dict(),'email':e.to_dict()})
    t=Ticket(client_id=s.client_id,title=e.subject,request_type=s.request_type,urgency=s.urgency or 'Medium',due_date=s.due_date,summary=s.summary,source_email_id=e.id)
    db.session.add(t); e.status='approved'; db.session.commit(); return jsonify({'message':'Ticket approved and created.','ticket':t.to_dict(),'email':e.to_dict()}),201

@api.post('/emails/<int:email_id>/reject')
def reject_email(email_id):
    e=Email.query.get_or_404(email_id)
    if e.status!='pending': return error('Only pending emails can be rejected')
    e.status='rejected'; db.session.commit(); return jsonify(e.to_dict())

@api.get('/tickets')
def tickets():
    q=Ticket.query
    status=request.args.get('status'); urgency=request.args.get('urgency'); search=request.args.get('search','').strip()
    if status: q=q.filter_by(status=status)
    if urgency: q=q.filter_by(urgency=urgency)
    if search: q=q.join(Client).filter(or_(Ticket.title.ilike(f'%{search}%'),Ticket.summary.ilike(f'%{search}%'),Client.name.ilike(f'%{search}%')))
    return jsonify([t.to_dict() for t in q.order_by(Ticket.created_at.desc()).all()])

@api.put('/tickets/<int:ticket_id>')
def update_ticket(ticket_id):
    t=Ticket.query.get_or_404(ticket_id); d=request.get_json(silent=True) or {}
    for k in ['title','request_type','urgency','summary','status']:
        if k in d: setattr(t,k,d[k])
    if 'due_date' in d:
        try: t.due_date=date.fromisoformat(d['due_date']) if d['due_date'] else None
        except ValueError: return error('due_date must use YYYY-MM-DD')
    if t.urgency not in ['Low','Medium','High']: return error('Invalid urgency')
    if t.status not in ['Open','In progress','Completed','On hold']: return error('Invalid ticket status')
    db.session.commit(); return jsonify(t.to_dict())

@api.delete('/tickets/<int:ticket_id>')
def delete_ticket(ticket_id):
    t=Ticket.query.get_or_404(ticket_id); db.session.delete(t); db.session.commit(); return jsonify({'message':'Ticket deleted'})

@api.get('/clients')
def clients(): return jsonify([c.to_dict() for c in Client.query.order_by(Client.name).all()])

@api.post('/clients')
def create_client():
    d=request.get_json(silent=True) or {}
    if not d.get('name') or not d.get('email'): return error('Name and email are required')
    email=d['email'].strip().lower()
    if Client.query.filter_by(email=email).first(): return error('A client with this email already exists',409)
    c=Client(name=d['name'].strip(),email=email,company=(d.get('company') or '').strip()); db.session.add(c); db.session.commit(); return jsonify(c.to_dict()),201

@api.put('/clients/<int:client_id>')
def update_client(client_id):
    c=Client.query.get_or_404(client_id); d=request.get_json(silent=True) or {}
    if 'name' in d: c.name=d['name'].strip()
    if 'company' in d: c.company=d['company'].strip()
    if 'email' in d:
        email=d['email'].strip().lower()
        if Client.query.filter(Client.email==email,Client.id!=c.id).first(): return error('Email already belongs to another client',409)
        c.email=email
    db.session.commit(); return jsonify(c.to_dict())

@api.delete('/clients/<int:client_id>')
def delete_client(client_id):
    c=Client.query.get_or_404(client_id)
    if Ticket.query.filter_by(client_id=c.id).first(): return error('Cannot delete a client with tickets; reassign or remove their tickets first',409)
    db.session.delete(c); db.session.commit(); return jsonify({'message':'Client deleted'})
