# Copyright 2026 Odoo Community Association (OCA)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class ProjectTypeMixin(models.AbstractModel):
    _name = "project.type.mixin"
    _description = "Project Type Mixin"

    project_type_ids = fields.Many2many(
        comodel_name="project.type",
        string="Project Types",
        check_company=True,
        domain="[('company_id', '=', company_id), ('project_ok', '=', True)]",
    )
    project_type_required = fields.Boolean(
        string="Project Types Required",
        compute="_compute_project_type_required",
    )

    @api.depends("company_id")
    def _compute_project_type_required(self):
        for record in self:
            company = record.company_id or record.env.company
            record.project_type_required = company.project_type_required

    @api.constrains("project_type_ids", "company_id")
    def _check_project_type_values(self):
        for record in self:
            company = record.company_id or record.env.company
            if record.project_type_ids.filtered(
                lambda project_type: project_type.company_id != company
                or not project_type.project_ok
            ):
                raise ValidationError(
                    _(
                        "Project types must belong to the record company and be "
                        "usable on projects."
                    )
                )

    def _check_project_type_required(self):
        for record in self:
            company = record.company_id or record.env.company
            if company.project_type_required and not record.project_type_ids:
                raise ValidationError(
                    _(
                        "At least one project type is required on %(model)s.",
                        model=record._description,
                    )
                )
