# -*- coding: utf-8 -*-
{
    'name': "CRM Extended",
    'version': '18.0.1.0',
    'author': "Jhuliana Delgado",
    'maintainer': 'Jhuliana Delgado',
    'website': "",
    'category': 'Extra Tools',
    'summary': """
        CRM Extended for 3D printing
        Lead management with stage thermometer, print process (design to delivery), cost/revenue control, and WhatsApp follow-up.
    """,
    'depends': ['base', 'web', 'crm', 'sale_crm', 'product', 'base_geolocalize', 'maintenance'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/crm_extended_data.xml',
        'views/crm_extended_view.xml',
        'views/crm_3d_cost_view.xml',
        'views/crm_print_finance_view.xml',
        'views/print_cost_config_view.xml'
    ],
    
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}