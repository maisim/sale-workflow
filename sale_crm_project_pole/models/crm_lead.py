# Copyright 2026 Odoo Community Association (OCA)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, models


class CrmLead(models.Model):
    _name = "crm.lead"
    _inherit = ["project.pole.mixin", "crm.lead"]

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._check_project_pole_required()
        return records

    def write(self, vals):
        res = super().write(vals)
        if {"project_pole_ids", "company_id"} & set(vals):
            self._check_project_pole_required()
        return res

    def _prepare_opportunity_quotation_context(self):
        ctx = super()._prepare_opportunity_quotation_context()
        ctx["default_project_pole_ids"] = [(6, 0, self.project_pole_ids.ids)]
        return ctx
