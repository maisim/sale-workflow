# Copyright 2026 Odoo Community Association (OCA)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    project_type_required = fields.Boolean(
        string="Require Project Types",
        help="Require at least one project type on new opportunities, quotations "
        "and invoices.",
    )
