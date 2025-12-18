# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.


{
    'name': 'EBL Attendance',
    'version': '1.0',
    'category': 'Extra Tools',
    'sequence': 15,
    'summary': 'Check Employee Attendance',
    # 'website': 'https://bikas0.github.io/',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/attendance_views.xml',
    ],
    'demo': [],
    'installable': True,
    'application': True,
    'author': 'Odoo S.A.',
    'license': 'AGPL-3',
}
