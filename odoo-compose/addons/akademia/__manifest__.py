{
    'name': "Akademia",
    'summary': "Ikastaroak eta saioak kudeatzeko modulua",
    'description': """
Akademia moduluak entrenamenduak kudeatzeko balio du:
ikastaroak, saioak eta asistentzia.
    """,
    'author': "Egilearen izena",
    'website': "https://www.adibidea.eus",
    'category': 'Education',
    'version': '19.0.1.0.0',
    'license': 'LGPL-3',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/views.xml',
        'views/templates.xml',
    ],
    'application': True,
}
