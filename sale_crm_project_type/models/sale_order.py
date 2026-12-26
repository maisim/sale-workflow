# Copyright 2026 Odoo Community Association (OCA)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, models


class SaleOrder(models.Model):
    _name = "sale.order"
    _inherit = ["project.type.mixin", "sale.order"]

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            opportunity_id = vals.get("opportunity_id") or self.env.context.get(
                "default_opportunity_id"
            )
            if not opportunity_id:
                continue
            lead = self.env["crm.lead"].browse(opportunity_id)
            if "project_type_ids" not in vals and lead.project_type_ids:
                vals["project_type_ids"] = [(6, 0, lead.project_type_ids.ids)]
        orders = super().create(vals_list)
        orders._check_project_type_required()
        return orders

    def write(self, vals):
        res = super().write(vals)
        if {"project_type_ids", "company_id"} & set(vals):
            self._check_project_type_required()
        return res
