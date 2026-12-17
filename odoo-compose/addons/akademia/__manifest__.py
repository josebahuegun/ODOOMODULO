{
    'name': "Akademia",
    'summary': "Ikastaroak eta saioak kudeatzeko modulua",
    'description': """
Akademia moduluak ikastaroak, saioak eta asistentzia kudeatzeko balio du.
    """,
    'author': "Akademia",
    'website': "https://www.odoo.com",
    'category': 'Education',
    'version': '19.0.1.0.0',
    'license': 'LGPL-3',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/akademia_ikastaroa_views.xml',
        'views/akademia_saioa_views.xml',
        'views/res_partner_views.xml',
        'data/akademia_ikastaroa_data.xml',
        'data/res_partner_category_data.xml',
    ],
    'application': True,
    'installable': True,
}
