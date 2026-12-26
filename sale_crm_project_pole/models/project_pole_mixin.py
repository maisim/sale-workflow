# Copyright 2026 Odoo Community Association (OCA)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class ProjectPoleMixin(models.AbstractModel):
    _name = "project.pole.mixin"
    _description = "Project Pole Mixin"

    project_pole_ids = fields.Many2many(
        comodel_name="project.pole",
        string="Poles",
        check_company=True,
        domain="[('company_id', '=', company_id)]",
    )
    project_pole_required = fields.Boolean(
        string="Poles Required",
        compute="_compute_project_pole_required",
    )

    @api.depends("company_id")
    def _compute_project_pole_required(self):
        for record in self:
            company = record.company_id or record.env.company
            record.project_pole_required = company.project_pole_required

    @api.constrains("project_pole_ids", "company_id")
    def _check_project_pole_values(self):
        for record in self:
            company = record.company_id or record.env.company
            if record.project_pole_ids.filtered(
                lambda pole: pole.company_id != company
            ):
                raise ValidationError(
                    _("Project poles must belong to the record company.")
                )

    def _check_project_pole_required(self):
        for record in self:
            company = record.company_id or record.env.company
            if company.project_pole_required and not record.project_pole_ids:
                raise ValidationError(
                    _(
                        "At least one project pole is required on %(model)s.",
                        model=record._description,
                    )
                )
