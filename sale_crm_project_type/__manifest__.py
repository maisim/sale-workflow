# Copyright 2026 Odoo Community Association (OCA)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

{
    "name": "Sale CRM Project Type",
    "summary": "Add company-specific project types to opportunities and quotations",
    "version": "16.0.1.0.0",
    "category": "Sales",
    "website": "https://github.com/OCA/sale-workflow",
    "author": "Odoo Community Association (OCA)",
    "license": "AGPL-3",
    "application": False,
    "installable": True,
    "depends": [
        "sale_crm",
        "project_type_multicompany",
    ],
    "data": [
        "views/res_config_settings_views.xml",
        "views/crm_lead_views.xml",
        "views/sale_order_views.xml",
    ],
}
