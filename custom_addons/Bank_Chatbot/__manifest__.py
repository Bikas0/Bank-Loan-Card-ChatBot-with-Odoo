# -*- coding: utf-8 -*-
{
    'name': 'Bank_Chatbot',
    'version': '1.0',
    'category': 'Banking',
    'sequence': 14,
    'summary': 'Bank Loan Management with Chatbot',
    'description': """
        Bank Chatbot Module for managing loan applications
        - Bank Loan Management
        - Loan Application Processing
        - Credit Score Analysis
    """,
    'author': 'Your Company',
    'website': '',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/bank_loan_views.xml',
        'views/bank_card_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
