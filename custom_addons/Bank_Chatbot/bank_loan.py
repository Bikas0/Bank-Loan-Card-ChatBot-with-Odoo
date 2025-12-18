# -*- coding: utf-8 -*-

from odoo import models, fields, api



# ================= Bank Loan Model =================
class BankLoan(models.Model):
    _name = "bank.loan"
    _description = "Bank Loan Application"
    _rec_name = "id"

    # Personal Information
    person_education = fields.Char(string='Education Level')
    person_age = fields.Integer(string='Age')
    loan_intent = fields.Char(string='Loan Intent')
    person_income = fields.Float(string='Annual Income')

    # Loan Information
    loan_amnt = fields.Float(string='Loan Amount')
    loan_int_rate = fields.Float(string='Interest Rate (%)')

    # Required Documents
    required_documents = fields.Text(string='Required Documents')


# ================= Bank Card Model =================
class BankCard(models.Model):
    _name = "bank.card"
    _description = "Bank Card Information"

    card_type = fields.Char(string="Card Type")
    card_name = fields.Char(string="Card Name")
    bank_name = fields.Char(string="Bank Name")
    network = fields.Char(string="Network")
    features = fields.Text(string="Features")
    fees = fields.Text(string="Fees")
    limits = fields.Text(string="Limits")
    eligibility = fields.Text(string="Eligibility")
    required_documents = fields.Text(string="Required Documents")
    activation_method = fields.Text(string="Activation Method")
    security_features = fields.Text(string="Security Features")
    blocked_countries = fields.Text(string="Blocked Countries")
    notes = fields.Text(string="Notes")
