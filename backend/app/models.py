from datetime import datetime
from .extensions import db

class Client(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False, index=True)
    company = db.Column(db.String(160), nullable=False, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    def to_dict(self): return {'id':self.id,'name':self.name,'email':self.email,'company':self.company}

class Email(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender = db.Column(db.String(180), nullable=False, index=True)
    subject = db.Column(db.String(250), nullable=False)
    body = db.Column(db.Text, nullable=False)
    received_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(30), nullable=False, default='pending', index=True)
    client_id = db.Column(db.Integer, db.ForeignKey('client.id'), nullable=True)
    client = db.relationship('Client')
    suggestion = db.relationship('Suggestion', backref='email', uselist=False, cascade='all, delete-orphan')
    def to_dict(self):
        return {'id':self.id,'sender':self.sender,'subject':self.subject,'body':self.body,'received_at':self.received_at.isoformat(),'status':self.status,'client':self.client.to_dict() if self.client else None,'suggestion':self.suggestion.to_dict() if self.suggestion else None}

class Ticket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('client.id'), nullable=False)
    title = db.Column(db.String(250), nullable=False)
    request_type = db.Column(db.String(80), nullable=False)
    urgency = db.Column(db.String(20), nullable=False, default='Medium')
    due_date = db.Column(db.Date, nullable=True)
    summary = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(30), nullable=False, default='Open')
    source_email_id = db.Column(db.Integer, db.ForeignKey('email.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    client = db.relationship('Client')
    def to_dict(self):
        return {'id':self.id,'client':self.client.to_dict() if self.client else None,'title':self.title,'request_type':self.request_type,'urgency':self.urgency,'due_date':self.due_date.isoformat() if self.due_date else None,'summary':self.summary,'status':self.status,'source_email_id':self.source_email_id,'created_at':self.created_at.isoformat()}

class Suggestion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email_id = db.Column(db.Integer, db.ForeignKey('email.id'), unique=True, nullable=False)
    classification = db.Column(db.String(30), nullable=False) # ticket, follow_up, no_action, unknown_client
    client_id = db.Column(db.Integer, db.ForeignKey('client.id'), nullable=True)
    request_type = db.Column(db.String(80), nullable=True)
    urgency = db.Column(db.String(20), nullable=True)
    due_date = db.Column(db.Date, nullable=True)
    summary = db.Column(db.Text, nullable=True)
    reason = db.Column(db.Text, nullable=True)
    related_ticket_id = db.Column(db.Integer, db.ForeignKey('ticket.id'), nullable=True)
    client = db.relationship('Client')
    related_ticket = db.relationship('Ticket')
    def to_dict(self):
        return {'id':self.id,'classification':self.classification,'client':self.client.to_dict() if self.client else None,'request_type':self.request_type,'urgency':self.urgency,'due_date':self.due_date.isoformat() if self.due_date else None,'summary':self.summary,'reason':self.reason,'related_ticket':self.related_ticket.to_dict() if self.related_ticket else None}
